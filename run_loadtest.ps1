# Jalankan dari folder proyek:  .\run_loadtest.ps1
# Opsional: .\run_loadtest.ps1 -Duration 240 -Workers 16
param(
    [int]$Duration = 180,
    [int]$Workers = 12
)

# Cari jaringan Docker tempat replica berjalan
$net = docker inspect global-local-news-lk11-1 --format "{{range `$k,`$v := .NetworkSettings.Networks}}{{`$k}}{{end}}"
Write-Host "Jaringan: $net"

# Pakai image serving yang sudah ada (punya Python), tidak perlu pull apa pun
docker run --rm --network $net `
    -v "${PWD}\loadtest_lk11.py:/loadtest.py:ro" `
    --entrypoint python `
    global-local-news-serving:lk11 /loadtest.py $Duration $Workers