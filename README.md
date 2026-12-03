# MLOps-GlobalLocalNews

## Project Goal
MLOps-GlobalLocalNews merupakan proyek MLOps untuk menganalisis perubahan perhatian terhadap suatu isu pada berita global dan berita Indonesia.

Proyek ini bertujuan membantu profesional media/content untuk mengidentifikasi isu yang sedang mengalami peningkatan perhatian secara global dan memperkirakan apakah isu tersebut berpotensi mengalami peningkatan perhatian di media Indonesia.

## Machine Learning Task
Task yang digunakan adalah binary classification:

* `0` = perhatian tidak meningkat
* `1` = perhatian meningkat

Primary evaluation metric:

* F1-score

Supporting metrics:

* Accuracy
* Precision
* Recall

## Data Source
Data proyek berasal dari GDELT, yaitu sumber data berita yang bersifat dinamis.

Data diambil secara berkala untuk menangkap perubahan perhatian terhadap isu dari waktu ke waktu.

Topik yang digunakan dalam pengambilan sample data:
* Artificial Intelligence
* Climate Change
* Energy

## Project Structure
```text
MLOps-GlobalLocalNews/
├── .devcontainer/
│   └── devcontainer.json
├── config/
│   └── .gitkeep
├── data/
│   ├── raw/
│   │   └── *.csv
│   └── processed/
│       └── gdelt_articles_processed.csv
├── models/
│   └── .gitkeep
├── notebooks/
│   └── .gitkeep
├── src/
│   ├── ingest_data.py
│   └── preprocess.py
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

### Directory Description
* `.devcontainer/` untuk konfigurasi lingkungan pengembangan GitHub Codespaces
* `config/` untuk menyimpan file konfigurasi yang digunakan dalam proyek.
* `data/raw/` untuk menyimpan data mentah yang diperoleh dari sumber data.
* `data/processed/` untuk menyimpan data yang telah melalui proses pengolahan.
* `models/` untuk menyimpan model machine learning yang telah dilatih.
* `notebooks/` untuk menyimpan notebook untuk eksplorasi data dan eksperimen.
* `src/` menyimpan source code utama proyek.
* `requirements.txt` berisikan dependency Python yang dibutuhkan proyek.
* `.gitignore` untuk menentukan file atau folder yang tidak perlu dilacak oleh Git.
* `LICENSE` sebagai lisensi penggunaan dan distribusi proyek.
* `README.md` sebagai dokumentasi utama proyek.

## Development Environment
Proyek menggunakan GitHub Codespaces sebagai lingkungan pengembangan agar konfigurasi Python dan tools yang digunakan dapat dijalankan secara konsisten.

Environment menggunakan:

* Python 3.11
* pandas
* NumPy
* scikit-learn
* Matplotlib
* Seaborn
* Requests

Konfigurasi environment disimpan pada:
.devcontainer/devcontainer.json

Dependency proyek dapat dipasang menggunakan:
pip install -r requirements.txt

## Running the Project with GitHub Codespaces
1. Buka repository MLOps-GlobalLocalNews di GitHub.
2. Pilih tombol Code.
3. Buka tab Codespaces.
4. Pilih Create codespace on `main` atau branch yang ingin digunakan.
5. Tunggu hingga GitHub Codespaces selesai membuat dan menyiapkan environment.
6. Setelah Codespaces terbuka, pastikan Python dapat digunakan dengan perintah: python --version
7. Dependency proyek dapat diperiksa atau dipasang menggunakan: pip install -r requirements.txt
8. Setelah environment siap, proyek dapat dikembangkan melalui terminal, editor, dan notebook yang tersedia di GitHub Codespaces.

## GitHub Flow
Pengembangan proyek menggunakan GitHub Flow. Perubahan dikembangkan pada branch terpisah sebelum digabungkan ke branch `main`.

Branch foundation yang digunakan:
feat/initial-eda

Perubahan pada branch tersebut akan divalidasi terlebih dahulu melalui Pull Request sebelum di-merge ke `main`.


## Data Ingestion

Data ingestion diimplementasikan menggunakan script:

`src/ingest_data.py`

Script menggunakan GDELT DOC API untuk mengambil artikel berdasarkan query atau kata kunci tertentu. Query dapat diberikan melalui argument `--query`, sedangkan jumlah maksimum artikel dapat ditentukan melalui `--maxrecords`.

Contoh penggunaan:

```bash
python src/ingest_data.py --query "Artificial Intelligence" --maxrecords 5
```

```bash
python src/ingest_data.py --query "Climate Change" --maxrecords 5
```

```bash
python src/ingest_data.py --query "Energy" --maxrecords 5
```

Hasil ingestion disimpan dalam format CSV pada folder:
`data/raw/`

Nama file menggunakan timestamp waktu ingestion sehingga pengambilan data berikutnya tidak langsung menimpa file sebelumnya. Dengan contoh:
* gdelt_articles_2026-09-28_08-14-14.csv
* gdelt_articles_2026-09-28_08-17-29.csv
* gdelt_articles_2026-09-28_08-18-39.csv

Script dapat dijalankan kembali dengan query dan waktu pengambilan yang berbeda sehingga data hasil ingestion sebelumnya tetap tersimpan.

## Preprocessing
Preprocessing diimplementasikan menggunakan script:
src/preprocess.py

Tahapan preprocessing yang dilakukan:
1. Membaca seluruh file CSV pada data/raw/.
2. Menggabungkan data dari beberapa file raw.
3. Menghapus duplikasi berdasarkan URL artikel.
4. Menghapus baris yang tidak memiliki URL atau judul.
5. Memastikan kolom seendate memiliki format timestamp yang valid.
6. Menyimpan hasil preprocessing ke data/processed/.

Script preprocessing dapat dijalankan menggunakan:
python src/preprocess.py

Hasil preprocessing disimpan pada:
data/processed/gdelt_articles_processed.csv

## Data Versioning with DVC
Dataset pada proyek ini menggunakan DVC (Data Version Control) untuk mengelola perubahan versi dataset dan menjaga reproducibility.

DVC digunakan karena dataset GDELT bersifat dinamis dan dapat berubah ketika proses ingestion dijalankan kembali. Git digunakan untuk menyimpan source code, konfigurasi, dokumentasi, serta file pointer `.dvc`, sedangkan dataset dikelola oleh DVC.

### Inisialisasi DVC
DVC diinisialisasi pada repository dengan:
```bash
dvc init
```

Hasil inisialisasi menghasilkan konfigurasi DVC pada:
```text
.dvc/config
.dvcignore
```

### Menambahkan Dataset ke DVC
Dataset ditambahkan ke DVC menggunakan:
```bash
dvc add data/raw/gdelt_articles_2026-09-28_08-14-14.csv
```

Perintah tersebut menghasilkan file pointer:
```text
data/raw/gdelt_articles_2026-09-28_08-14-14.csv.dvc
```

File `.dvc` disimpan dan di-versioning menggunakan Git, sedangkan isi dataset dikelola oleh DVC.

### Memperbarui Versi Dataset
Ketika isi dataset berubah, dataset dapat ditambahkan kembali menggunakan:
```bash
dvc add data/raw/gdelt_articles_2026-09-28_08-14-14.csv
```

DVC akan menghitung metadata dan hash baru untuk dataset.
Pada demonstrasi versioning, dataset berubah dari 5 artikel pada versi awal menjadi 10 artikel pada versi berikutnya. Hash DVC juga berubah sehingga perubahan dataset dapat dilacak.

Perubahan dapat diperiksa menggunakan:
```bash
dvc status
```

atau:
```bash
dvc diff HEAD
```

Contoh hasil pemeriksaan:
```text
Modified:
    data/raw/gdelt_articles_2026-09-28_08-14-14.csv

files summary: 1 modified
```

### Reproducibility
Versioning dataset memungkinkan perubahan dataset dikaitkan dengan commit Git yang sesuai. Dengan demikian, versi dataset dapat dilacak berdasarkan riwayat perubahan pada file `.dvc`.

Versi awal dataset disimpan pada commit:
```text
65b993c Track initial dataset with DVC
```

Versi berikutnya disimpan pada commit:
```text
4df6cb8 Update dataset version with DVC
```

Hal ini membantu menjaga reproducibility karena perubahan data memiliki metadata dan riwayat versi yang dapat dilacak.

### Catatan Ingestion
Pada pengujian ulang ingestion untuk memperoleh data terbaru, GDELT beberapa kali mengembalikan HTTP 429 (rate limit) dan tidak menghasilkan artikel. Oleh karena itu, demonstrasi perubahan versi menggunakan hasil ingestion GDELT yang telah berhasil dikumpulkan sebelumnya sebagai data tambahan. Pendekatan ini digunakan untuk menunjukkan mekanisme versioning dan lineage DVC tanpa membuat data sintetis.

## Machine Learning dan MLflow

Tahap LK-06 mengembangkan model Machine Learning sesuai dengan rancangan pada LK-01, yaitu binary classification untuk memprediksi apakah perhatian media Indonesia terhadap suatu isu global akan meningkat.

Dataset training menggunakan data timeline volume berita dari GDELT untuk tiga topik: Artificial Intelligence, Climate Change, dan Energy.

Dataset hasil feature engineering disimpan pada `data/processed/lk06_training_dataset.csv`.

### Fitur dan Target

Fitur yang digunakan adalah `global_growth`, `indonesia_growth`, `global_indonesia_ratio`, dan `topic`. Target klasifikasi adalah `label`. Nilai `1` menunjukkan bahwa volume berita Indonesia pada 24 jam berikutnya meningkat minimal 10% dibandingkan periode 24 jam sebelumnya, sedangkan nilai `0` menunjukkan kondisi lainnya.

### Training Model

Model yang digunakan adalah Logistic Regression dengan preprocessing untuk fitur numerik dan kategorikal. Eksperimen dilakukan dengan beberapa variasi nilai hyperparameter `C`:

```bash
python src/train.py --C 0.1
python src/train.py --C 1
python src/train.py --C 10
```

### Integrasi MLflow

MLflow digunakan sebagai sistem manajemen eksperimen untuk mencatat parameter, metric evaluasi, dan model dari setiap eksperimen.

MLflow server dapat dijalankan menggunakan:

```bash
mlflow server --host 0.0.0.0 --port 5000
```

Nama experiment: `LK-06-Global-vs-Local-News`.

Metric yang dicatat adalah Accuracy, Precision, Recall, dan F1-score. F1-score digunakan sebagai metric utama sesuai rancangan LK-01.

### Hasil Eksperimen

| C | Accuracy | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| 0.1 | 0.6667 | 0.3333 | 0.3333 | 0.3333 |
| 1.0 | 0.7500 | 0.5000 | 0.3333 | 0.4000 |
| 10.0 | 0.6667 | 0.4000 | 0.6667 | 0.5000 |

Eksperimen dengan `C=10.0` memberikan hasil terbaik berdasarkan F1-score, yaitu `0.5000`.

### Model Registry

Model terbaik diregistrasikan pada MLflow Model Registry dengan nama `GlobalLocalNewsClassifier` dan tersedia sebagai **Version 1**. Model tersebut berasal dari eksperimen dengan hyperparameter `C=10.0`.

### Reproduktibilitas

Dependency proyek dicatat pada `requirements.txt`, termasuk `mlflow==3.17.1`. File `mlflow.db` dan folder `mlruns/` digunakan sebagai penyimpanan tracking MLflow lokal dan tidak dimasukkan ke Git repository.

### Catatan LK-06

Dataset training merupakan dataset hasil pengolahan timeline GDELT dan digunakan untuk proof of concept. Ukuran dataset relatif terbatas sehingga hasil evaluasi digunakan sebagai hasil eksperimen awal, bukan sebagai klaim performa produksi.

## LK-07 — Model Registry dan Versioning

Tahap LK-07 melanjutkan eksperimen Machine Learning pada LK-06 dengan menerapkan Model Registry menggunakan MLflow. Tahap ini bertujuan untuk mengelola versi model, mencatat metadata model, mengatur lifecycle stage, dan menguji model yang telah diregistrasikan.

### Model Registry

Model diregistrasikan pada MLflow Model Registry dengan nama:

`GlobalLocalNewsClassifier`

Model terbaik dari eksperimen LK-06 digunakan sebagai Version 1 (V1). Model tersebut berasal dari run `capable-koi-160` dengan hyperparameter Logistic Regression `C=10.0`.

### Model Versioning

Dua versi model yang digunakan dalam tahap ini adalah:

| Informasi | V1 | V2 |
|---|---|---|
| Sumber eksperimen | LK-06 | LK-07 |
| MLflow Registry Version | 1 | 3 |
| Run name | capable-koi-160 | salty-fish-824 |
| Model | Logistic Regression | Logistic Regression |
| Hyperparameter C | 10.0 | 1.0 |
| Accuracy | 0.6667 | 0.7500 |
| Precision | 0.4000 | 0.5000 |
| Recall | 0.6667 | 0.3333 |
| F1-score | 0.5000 | 0.4000 |
| Stage akhir | Production | Staging |

V1 mempertahankan model terbaik dari LK-06 berdasarkan F1-score. V2 dilatih kembali pada LK-07 menggunakan nilai hyperparameter `C=1.0` sebagai variasi model untuk dibandingkan dengan V1.

Nomor Registry Version V2 adalah 3 karena terdapat satu versi duplikat yang sempat dibuat dan kemudian dihapus selama proses registrasi. Nomor versi MLflow yang telah digunakan tidak digunakan kembali.

### Model Lifecycle

Lifecycle model dikelola melalui MLflow Model Registry dengan tahapan berikut:

1. Model V1 diregistrasikan dan awalnya berada pada stage None.
2. Model V1 dipindahkan ke stage Staging.
3. Model V1 kemudian dipromosikan ke stage Production.
4. Model V2 diregistrasikan dan ditempatkan pada stage Staging.

Status akhir Model Registry:

- V1 (Registry Version 1): Production.
- V2 (Registry Version 3): Staging.

Dengan pengaturan tersebut, V1 menjadi model Production, sedangkan V2 tersedia sebagai model Staging untuk evaluasi lebih lanjut.

### Metadata Model dengan DVC

Metadata Model Registry disimpan dalam file:

`config/model_registry.yaml`

File tersebut mencatat informasi registry, versi model, sumber eksperimen, run ID, model ID, parameter, metric evaluasi, stage, dan hasil pengujian inference.

DVC digunakan untuk melacak perubahan metadata tersebut menggunakan perintah:

```bash
dvc add config/model_registry.yaml
```

Perintah menghasilkan file pointer:

config/model_registry.yaml.dvc

File pointer dan konfigurasi .gitignore di dalam folder config/ digunakan bersama Git untuk melacak metadata DVC, sedangkan file YAML dikelola oleh DVC.

Status tracking dapat diperiksa menggunakan dvc status

### Inference Testing
Pengujian inference dilakukan dengan memuat model dari MLflow Model Registry menggunakan MLflow PyFunc. Kedua model berhasil dimuat sebagai PyFuncModel dan diuji menggunakan sampel data dari dataset training. Pada sampel pengujian yang digunakan, V1 dan V2 menghasilkan prediksi kelas 1.

Hasil ini menunjukkan bahwa kedua versi model dapat dimuat dan digunakan untuk inference melalui MLflow Model Registry.

## LK-09 - Containerization dan Deployment Menggunakan Docker Compose

Tahap LK-09 mengimplementasikan containerization dan deployment pada proyek MLOps-GlobalLocalNews menggunakan Docker dan Docker Compose. Tahap ini bertujuan menjalankan layanan Machine Learning secara terintegrasi, menghubungkan layanan melalui jaringan internal Docker, serta mempertahankan data MLflow menggunakan persistent volume.

### Arsitektur Deployment

Deployment menggunakan tiga service yang dikelola melalui Docker Compose:

| Service | Fungsi | Port |
|---|---|---|
| `mlflow-server` | Menjalankan MLflow Tracking Server dan Model Registry | 5000 |
| `model-init` | Melakukan training dan registrasi model ke MLflow Model Registry | - |
| `api` | Menyediakan layanan prediksi menggunakan FastAPI | 8000 |

Dua service utama yang berjalan secara berkelanjutan adalah `mlflow-server` dan `api`. Service `model-init` merupakan service inisialisasi yang dijalankan setelah MLflow siap dan akan berhenti setelah proses registrasi model selesai.

### Dockerfile

Dockerfile menggunakan base image `python:3.11-slim` untuk menyediakan lingkungan Python yang konsisten di dalam container.

Dependency proyek dipasang melalui `requirements.txt`, sedangkan FastAPI dan Uvicorn dipasang sebagai dependency tambahan. Source code pada folder `src/` dan dataset pada `data/processed/` disalin ke dalam image.

Image Docker yang digunakan:

`global-local-news:lk09`

### Docker Compose

Konfigurasi deployment disimpan dalam file `docker-compose.yaml`.

Docker Compose digunakan untuk mengelola tiga service, konfigurasi port, environment variable, dependency antarlayanan, healthcheck, network, dan volume.

Service `api` menggunakan alamat internal:

`http://mlflow-server:5000`

untuk berkomunikasi dengan MLflow Tracking Server.

Service `model-init` dijalankan setelah `mlflow-server` memenuhi kondisi `service_healthy`. Selanjutnya, service `api` menunggu `model-init` menyelesaikan prosesnya dengan status sukses melalui kondisi `service_completed_successfully`.

### Custom Bridge Network

Docker Compose menggunakan custom bridge network dengan nama:

`mlops-network`

Network ini memungkinkan container berkomunikasi menggunakan nama service masing-masing tanpa harus menggunakan alamat IP container secara langsung.

Komunikasi antara API dan MLflow dilakukan melalui jaringan internal Docker Compose.

### Persistent Volume

Persistent storage dikonfigurasi menggunakan named volume:

`mlflow-data`

Volume dipasang pada direktori `/mlflow` di dalam container MLflow Server.

Penyimpanan tersebut mencakup:

- `mlflow.db` untuk menyimpan experiment, run, parameter, metrics, dan informasi Model Registry.
- `artifacts/` untuk menyimpan artefak model dan file terkait MLflow.

Persistent volume memungkinkan data tetap tersedia meskipun container dihentikan dan dibuat kembali.

### Menjalankan Deployment

Pastikan Docker Desktop sudah berjalan dan terminal berada pada direktori repository.

Membangun Docker image:

```bash
docker compose build
```

Menjalankan seluruh service:

```bash
docker compose up -d
```

Memeriksa status seluruh container:

```bash
docker compose ps -a
```

Melihat log service:

```bash
docker compose logs mlflow-server
docker compose logs model-init
docker compose logs api
```

Menghentikan container tanpa menghapus persistent volume:

```bash
docker compose down
```

Untuk menjalankan kembali deployment:

```bash
docker compose up -d
```

**Catatan:** Perintah `docker compose down` tidak menggunakan opsi `-v` agar persistent volume tetap dipertahankan.

### MLflow Tracking dan Model Registry

MLflow Tracking Server dapat diakses melalui:

`http://localhost:5000`

Experiment yang digunakan pada tahap registrasi model:

`LK-09-GlobalLocalNews`

Model yang diregistrasikan:

`GlobalLocalNewsModel`

Model diakses oleh API menggunakan MLflow Model Registry alias:

`models:/GlobalLocalNewsModel@champion`

Script `src/register_model.py` menggunakan kembali fungsi `load_data()` dan `build_pipeline()` dari `src/train.py`, sehingga proses training dan preprocessing tetap konsisten dengan implementasi LK-06.

Script tersebut melakukan training Logistic Regression, menghitung metrik evaluasi, mencatat parameter dan metrics ke MLflow, mendaftarkan model, serta menetapkan alias `champion`.

### FastAPI Prediction Service

FastAPI menyediakan tiga endpoint utama:

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/` | Memeriksa layanan API |
| GET | `/health` | Memeriksa kesehatan API dan koneksi MLflow |
| POST | `/predict` | Menghasilkan prediksi model |

API dapat diakses melalui:

`http://localhost:8000`

Dokumentasi interaktif Swagger tersedia pada:

`http://localhost:8000/docs`

Endpoint prediksi menerima input berupa empat fitur:

- `global_growth`
- `indonesia_growth`
- `global_indonesia_ratio`
- `topic`

Contoh request:

```json
{
  "global_growth": 0.5,
  "indonesia_growth": 0.3,
  "global_indonesia_ratio": 1.2,
  "topic": "Climate Change"
}
```

Contoh hasil pengujian:

```json
{
  "prediction": 0,
  "label": "Tidak terjadi peningkatan perhatian media",
  "model": "models:/GlobalLocalNewsModel@champion"
}
```

Nilai prediksi merupakan hasil dari pengujian menggunakan input contoh dan bukan merupakan hasil yang ditetapkan sebelumnya.

### Hasil Pengujian LK-09

Pengujian deployment dilakukan menggunakan Docker Desktop pada Windows melalui PowerShell.

Hasil pengujian yang telah diperoleh:

1. Docker image `global-local-news:lk09` berhasil dibangun.
2. Custom bridge network berhasil dibuat.
3. Named persistent volume `mlops-globallocalnews_mlflow-data` berhasil dibuat.
4. MLflow Tracking Server berhasil berjalan dengan status healthy.
5. Service `model-init` berhasil menyelesaikan proses training dan registrasi model dengan exit code 0.
6. FastAPI berhasil berjalan pada port 8000.
7. Endpoint GET `/` berhasil mengembalikan status running.
8. Endpoint GET `/health` berhasil menunjukkan status healthy dan koneksi MLflow connected.
9. Endpoint POST `/predict` berhasil menghasilkan prediksi menggunakan model dari MLflow Model Registry.
10. Pengujian komunikasi antar-container berhasil memperoleh HTTP Status 200 melalui alamat `http://mlflow-server:5000/health`.
11. Pengujian persistent volume menunjukkan database `mlflow.db` dan direktori `artifacts/` tetap tersedia setelah container dihentikan dan dibuat kembali.
12. Setelah restart, API kembali berhasil memuat model dan menghasilkan prediksi.

### Kesimpulan LK-09

Implementasi LK-09 berhasil mengintegrasikan MLflow Tracking Server, proses registrasi model, dan FastAPI dalam lingkungan Docker Compose.

Penggunaan custom bridge network memungkinkan komunikasi antar-container, sedangkan persistent volume menjaga penyimpanan database dan artefak MLflow agar tetap tersedia setelah container dihentikan dan dijalankan kembali.

Dengan demikian, proyek MLOps-GlobalLocalNews telah memiliki layanan prediksi berbasis model Machine Learning yang dapat dijalankan melalui container dan terintegrasi dengan MLflow Model Registry.

## LK-10 - Model Serving dan Simulasi Scaling Menggunakan MLflow Models & Docker

### Tujuan

LK-10 bertujuan mengimplementasikan model serving menggunakan MLflow Models dan Docker serta melakukan simulasi scaling dengan menjalankan tiga replica model serving secara bersamaan.

Model yang digunakan adalah `GlobalLocalNewsModel` versi 3 dari MLflow Model Registry.

### Generate Dockerfile MLflow

Dockerfile dibuat menggunakan perintah MLflow:

```powershell
$env:MLFLOW_TRACKING_URI = "http://localhost:5000"

.\.venv-lk10\Scripts\mlflow.exe models generate-dockerfile --model-uri "models:/GlobalLocalNewsModel/3" --output-directory "mlflow-dockerfile-lk10" --env-manager local
```

Hasil generate terdiri dari tujuh file:

- Dockerfile
- conda.yaml
- MLmodel
- model.skops
- python_env.yaml
- registered_model_meta
- requirements.txt

Pada Dockerfile ditambahkan konfigurasi `PIP_DEFAULT_TIMEOUT=300` dan `PIP_RETRIES=10` untuk meningkatkan ketahanan proses instalasi dependency.

### Build Docker Image

Docker image dibuat menggunakan perintah:

```powershell
docker build -t global-local-news-serving:lk10 .\mlflow-dockerfile-lk10
```

Proses build berhasil menghasilkan image dengan nama `global-local-news-serving:lk10`.

### Konfigurasi Scaling

Service `mlflow-serving` ditambahkan ke `docker-compose.yaml` dengan konfigurasi tiga replica dan menggunakan image hasil build MLflow.

```yaml
mlflow-serving:
  image: global-local-news-serving:lk10
  deploy:
    replicas: 3
  networks:
    - mlops-network
  restart: unless-stopped
```

Validasi konfigurasi dilakukan menggunakan:

```powershell
docker compose config -q
```

Kemudian tiga replica dijalankan menggunakan:

```powershell
docker compose up -d --scale mlflow-serving=3 mlflow-serving
```

Docker berhasil menjalankan tiga container model serving secara bersamaan.

### Pengujian Model Serving

Pengujian dilakukan pada setiap replica menggunakan dua endpoint:

1. Endpoint `/ping` untuk memeriksa kesiapan layanan model.
2. Endpoint `/invocations` untuk menguji proses inference.

Pengujian inference menggunakan satu sampel dari dataset `data/processed/lk06_training_dataset.csv` dengan format input `dataframe_split`.

Fitur input yang digunakan:

| Fitur | Nilai |
|---|---:|
| global_growth | 0.28095607904046926 |
| indonesia_growth | 0.08695652173913038 |
| global_indonesia_ratio | 32.98888888888889 |
| topic | climate_change |
| Label aktual | 0 |

### Hasil Pengujian

Hasil pengujian ketiga replica menunjukkan:

| Replica | Endpoint /ping | Endpoint /invocations | Prediksi |
|---|---|---|---|
| 1 | HTTP 200 | HTTP 200 | 0 |
| 2 | HTTP 200 | HTTP 200 | 0 |
| 3 | HTTP 200 | HTTP 200 | 0 |

Seluruh replica berhasil merespons permintaan health check dengan HTTP 200.

Pengujian inference juga berhasil pada ketiga replica dengan respons:

```json
{
  "predictions": [0]
}
```

Hasil tersebut menunjukkan bahwa ketiga container dapat memuat model dan melakukan prediksi secara individual dengan output yang konsisten.

Pengujian ini merupakan simulasi scaling dengan tiga replica. Pengujian belum mencakup pengukuran distribusi beban atau load balancing melalui satu endpoint bersama.

### Kesimpulan LK-10

Implementasi LK-10 berhasil melakukan model serving menggunakan MLflow Models dan Docker. Docker image berhasil dibangun dan digunakan untuk menjalankan tiga replica model serving melalui Docker Compose.

Berdasarkan hasil pengujian, seluruh replica berhasil melewati health check dan menjalankan inference dengan HTTP 200 serta menghasilkan prediksi yang konsisten.

Dengan demikian, implementasi model serving dan simulasi scaling menggunakan tiga replica telah berhasil dilakukan.

## LK-11 - Monitoring Model Serving Menggunakan Prometheus, cAdvisor, dan Grafana

### Tujuan

LK-11 bertujuan memantau penggunaan resource (CPU dan Memory) dari tiga replica model serving LK-10 menggunakan Prometheus, cAdvisor, dan Grafana, kemudian membuktikan bahwa monitoring merespons beban melalui uji beban.

### Arsitektur Monitoring

| Komponen | Image | Port Host | Fungsi |
|---|---|---:|---|
| cAdvisor | `ghcr.io/google/cadvisor:v0.61.1` | 8081 | Mengumpulkan metrik resource container |
| Prometheus | `prom/prometheus:v3.2.1` | 9090 | Menyimpan metrik dari cAdvisor |
| Grafana | `grafana/grafana:11.6.0` | 3000 | Visualisasi metrik dalam dashboard |

Tiga replica model yang dipantau menggunakan image `global-local-news-serving:lk11`:

1. `global-local-news-lk11-1`
2. `global-local-news-lk11-2`
3. `global-local-news-lk11-3`

Seluruh service didefinisikan pada file `docker-compose-monitoring.yaml` dan berjalan pada jaringan Docker yang sama (`mlops-globallocalnews_mlops-network`).

### Menjalankan Monitoring

```powershell
docker compose -f docker-compose-monitoring.yaml up -d
```

Setelah berjalan, seluruh target pada Prometheus (`http://localhost:9090/targets`), termasuk cAdvisor, berstatus `UP`.

### Dashboard Grafana

Dashboard `GlobalLocalNews - LK11 Monitoring` memiliki dua panel.

**LK11 Container CPU Usage** (satuan: Percent 0-100, legend `{{name}}`)

```
rate(container_cpu_usage_seconds_total{name=~"global-local-news-lk11-[123]"}[$__rate_interval]) * 100
```

`rate()` digunakan karena `container_cpu_usage_seconds_total` merupakan nilai kumulatif. Tanpa `rate()`, grafik tidak menunjukkan persentase penggunaan CPU.

**LK11 Container Memory** (satuan: bytes (IEC), legend `{{name}}`)

```
container_memory_working_set_bytes{name=~"global-local-news-lk11-[123]"}
```

Filter `[123]` digunakan agar container pengujian `global-local-news-lk11-test` tidak ikut ditampilkan.

### Monitoring Data Drift

Selain resource container, service model serving LK-11 (`app.py`) menghitung data drift dari data inference yang masuk. Perhitungan dilakukan oleh `drift_detector.py`.

**Endpoint service:**

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/ping` | Health check |
| POST | `/invocations` | Inference sekaligus mencatat data masuk untuk analisis drift |
| GET | `/metrics` | Metrik format Prometheus |

**Cara kerja:**

1. Setiap request ke `/invocations` disimpan pada jendela data (`DRIFT_WINDOW_SIZE = 5000` data terakhir).
2. Drift baru dihitung setelah jendela berisi minimal 20 data. Sebelum itu status drift belum dihitung.
3. Data pada jendela dibandingkan dengan data baseline menggunakan dua ukuran:
   - **PSI (Population Stability Index)** untuk setiap fitur numerik dan untuk fitur `topic`.
   - **Perubahan missing rate** untuk setiap fitur.
4. Status PSI ditentukan dengan ambang berikut:

| Nilai PSI | Status |
|---|---|
| kurang dari 0,10 | low |
| 0,10 sampai kurang dari 0,25 | moderate |
| 0,25 atau lebih | high |

5. Status keseluruhan bernilai `high` jika ada fitur dengan status `high` (PSI atau missing rate), `moderate` jika ada yang `moderate`, selain itu `low`.

Ambang untuk perubahan missing rate (selisih terhadap baseline):

| Selisih missing rate | Status |
|---|---|
| kurang dari 0,10 | low |
| 0,10 sampai kurang dari 0,20 | moderate |
| 0,20 atau lebih | high |

**Validasi input:** sebelum inference, endpoint `/invocations` memvalidasi payload dan mengembalikan HTTP 400 jika tidak valid. Pemeriksaan meliputi struktur `dataframe_split`, kolom harus sama persis dengan fitur model tanpa duplikat, data tidak boleh kosong, setiap baris harus sesuai jumlah kolom, fitur numerik harus berupa angka yang valid (bukan boolean, NaN, atau tak hingga; `null` diperbolehkan), dan `topic` harus string atau `null`. Hanya inference yang berhasil yang dimasukkan ke jendela drift.

**Build image:** image `global-local-news-serving:lk11` dibangun dari `mlflow-serving-lk11/Dockerfile`. Image ini menyalin `app.py`, `drift_detector.py`, `baseline.json`, serta model dari LK-10 (`mlflow-dockerfile-lk10/model_dir`), sehingga build dijalankan dari root proyek:

```powershell
docker build -f mlflow-serving-lk11/Dockerfile -t global-local-news-serving:lk11 .
```

**Metrik Prometheus yang diekspos:**

| Metrik | Tipe | Keterangan |
|---|---|---|
| `inference_requests_total` | Counter | Jumlah request inference |
| `inference_errors_total` | Counter | Jumlah request inference yang gagal |
| `inference_latency_seconds` | Histogram | Latensi request inference (detik) |
| `inference_predictions_total` | Counter | Jumlah prediksi |
| `data_drift_psi` | Gauge | Nilai PSI per fitur |
| `data_drift_status` | Gauge | Status drift (0 = low, 1 = moderate, 2 = high) |
| `feature_missing_rate` | Gauge | Missing rate saat ini per fitur |
| `data_drift_samples` | Gauge | Jumlah observasi pada jendela drift |
| `data_drift_evaluated` | Gauge | Status evaluasi drift (0 = belum dievaluasi, 1 = sudah dievaluasi) |

Metrik `data_drift_psi`, `data_drift_status`, dan `feature_missing_rate` memiliki label `feature`. Metrik `data_drift_status` juga memiliki nilai `feature="overall"` untuk status drift keseluruhan.

Metrik drift ditampilkan pada panel dashboard `Data Drift Status` dan `Missing Rate by Feature`.

### Kendala dan Penyelesaian

| Kendala | Penyelesaian |
|---|---|
| Metrik Memory replica bernilai `0` pada cAdvisor `v0.49.1`, padahal nilai Memory tersedia pada cgroup container (sekitar 213 MB per replica) | Image cAdvisor diganti ke `ghcr.io/google/cadvisor:v0.61.1`. Setelah itu metrik Memory ketiga replica terbaca (sekitar 190 MB pada Prometheus). Penyebab pasti pada versi lama tidak dianalisis lebih lanjut. |
| Panel Grafana menampilkan "No data" dan legend berupa ID container | Query dijalankan ulang dengan filter `name` dan legend `{{name}}` |
| Memory tampil dalam satuan TB | Satuan panel diganti dari `megabytes` menjadi `bytes (IEC)` |
| Grafik CPU terpotong pada 1% | Nilai Max pada panel dikosongkan |

### Pengujian Beban

Pengujian dilakukan menggunakan skrip `loadtest_lk11.py` yang dijalankan melalui `run_loadtest.ps1`. Skrip dijalankan dari dalam jaringan Docker karena replica tidak mempublikasikan port ke host.

```powershell
.\run_loadtest.ps1
```

Konfigurasi pengujian:

| Parameter | Nilai |
|---|---|
| Durasi | 180 detik |
| Jumlah worker paralel | 12 |
| Endpoint | `/invocations` (port 8080) |
| Format input | `dataframe_split` |
| Distribusi request | Bergantian ke replica 1, 2, dan 3 |

Input menggunakan satu sampel data dengan variasi nilai acak sebesar 20 persen pada tiga fitur numerik (`global_growth`, `indonesia_growth`, `global_indonesia_ratio`) dan topik `climate_change`.

### Hasil Pengujian

| Replica | Request Sukses | Request Gagal |
|---|---:|---:|
| `global-local-news-lk11-1` | 2820 | 0 |
| `global-local-news-lk11-2` | 2821 | 0 |
| `global-local-news-lk11-3` | 2825 | 0 |
| **Total** | **8466** | **0** |

Throughput rata-rata adalah 47,0 request per detik. Distribusi request antar replica hampir seimbang.

Perubahan metrik pada dashboard Grafana:

| Metrik | Kondisi Idle | Saat Beban |
|---|---|---|
| CPU | sekitar 0,2% | sekitar 65% |
| Memory | sekitar 181 MiB | sekitar 208 MiB |

Nilai pada tabel diambil dari pembacaan grafik sehingga bersifat perkiraan.

Ketiga replica menunjukkan kenaikan CPU dan Memory secara bersamaan, yang menunjukkan bahwa beban terbagi ke seluruh replica.

**Bukti pengujian:**

- Screenshot panel CPU dan Memory saat idle, saat beban, dan setelah beban selesai: `docs/lk11/[nama-file].png`
- Screenshot status target Prometheus: `docs/lk11/[nama-file].png`

### Batasan

- Pengujian beban dikirim langsung ke masing-masing replica secara bergantian oleh skrip, bukan melalui load balancer atau satu endpoint bersama.
- Pengujian hanya menggunakan satu topik dan data sintetis hasil variasi satu sampel, sehingga belum mewakili pola trafik nyata.
- Penggunaan Memory pada model ini relatif kecil, sehingga kenaikannya terlihat lebih kecil dibandingkan CPU.

### Kesimpulan LK-11

Monitoring model serving menggunakan cAdvisor, Prometheus, dan Grafana berhasil diimplementasikan. Metrik CPU dan Memory dari tiga replica terbaca dan ditampilkan pada dashboard Grafana. Uji beban sebanyak 8466 request tanpa kegagalan menunjukkan bahwa dashboard merespons perubahan beban: CPU naik dari sekitar 0,2% menjadi sekitar 65%, dan Memory naik dari sekitar 181 MiB menjadi sekitar 208 MiB pada ketiga replica.