"""Uji beban LK-11: kirim request /invocations ke 3 replica secara bergantian.
Dijalankan DI DALAM jaringan Docker (lihat run_loadtest.ps1), karena replica tidak punya port yang dipublish ke host."""

import json
import random
import sys
import threading
import time
import urllib.request

HOSTS = [f"global-local-news-lk11-{i}" for i in (1, 2, 3)]
DURATION = int(sys.argv[1]) if len(sys.argv) > 1 else 180  # detik
WORKERS = int(sys.argv[2]) if len(sys.argv) > 2 else 12    # thread paralel
TOPICS = ["climate_change"]  # tambah topik lain kalau ada, harus sama dgn data latih

stats = {h: {"ok": 0, "err": 0} for h in HOSTS}
lock = threading.Lock()
stop_at = time.time() + DURATION


def payload():
    return json.dumps({
        "dataframe_split": {
            "columns": ["global_growth", "indonesia_growth",
                        "global_indonesia_ratio", "topic"],
            "data": [[0.28095607904046926 * random.uniform(0.8, 1.2),
                      0.08695652173913038 * random.uniform(0.8, 1.2),
                      32.98888888888889 * random.uniform(0.8, 1.2),
                      random.choice(TOPICS)]],
        }
    }).encode()


def worker(n):
    i = n
    while time.time() < stop_at:
        host = HOSTS[i % len(HOSTS)]
        i += 1
        req = urllib.request.Request(
            f"http://{host}:8080/invocations",
            data=payload(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                r.read()
                key = "ok" if r.status == 200 else "err"
        except Exception:
            key = "err"
        with lock:
            stats[host][key] += 1


threads = [threading.Thread(target=worker, args=(n,)) for n in range(WORKERS)]
start = time.time()
for t in threads:
    t.start()
for t in threads:
    t.join()
elapsed = time.time() - start

total_ok = sum(s["ok"] for s in stats.values())
total_err = sum(s["err"] for s in stats.values())
print(f"Durasi: {elapsed:.0f}s, worker: {WORKERS}")
for h, s in stats.items():
    print(f"{h}: sukses={s['ok']} gagal={s['err']}")
print(f"TOTAL sukses={total_ok} gagal={total_err} "
      f"({total_ok / elapsed:.1f} req/detik)")