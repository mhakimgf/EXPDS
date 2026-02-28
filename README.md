# EXPDS — Exploratory Data Science: Analisis Kelapa Sawit dengan Sentinel-2

Pipeline analisis citra satelit Sentinel-2 menggunakan Google Earth Engine (GEE) untuk eksplorasi tutupan lahan kelapa sawit di Provinsi Riau.

## 📁 Struktur Proyek

```
EXPDS/
├── config.py              # Konfigurasi proyek (Project ID, lokasi, dll.)
├── data_loader.py         # Modul untuk memuat data Sentinel-2 dari GEE
├── preprocessing.py       # Preprocessing: normalisasi, cloud masking
├── indices.py             # Perhitungan indeks spektral (NDVI, EVI, NDMI, dll.)
├── classification.py      # Klasifikasi tutupan lahan (K-Means)
├── main_antigravity.ipynb # Notebook utama pipeline
├── visualisasi_rededge_falsecolor.ipynb  # Visualisasi Red Edge & False Color
├── investigasi_drop_ndvi_ndmi.ipynb      # Investigasi penurunan NDVI & NDMI
├── output/                # Folder hasil output (grafik, CSV)
├── requirements.txt       # Daftar dependensi Python
└── .gitignore             # File yang diabaikan oleh Git
```

## 🚀 Cara Menjalankan

### 1. Clone Repository

```bash
git clone <URL_REPOSITORY>
cd EXPDS
```

### 2. Buat Virtual Environment

```bash
python -m venv .venv
```

### 3. Aktifkan Virtual Environment

**Windows (Command Prompt):**

```cmd
.venv\Scripts\activate
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Autentikasi Google Earth Engine

Sebelum menjalankan notebook, kamu perlu login ke Google Earth Engine:

```bash
earthengine authenticate
```

Ikuti instruksi di browser untuk menyelesaikan autentikasi.

### 6. Jalankan Notebook

Kalo bisa ubah dulu interpreternya jadi venv yang baru dia buat diatas, Kalo gabisa coba pip install di main interpreternya 

Buka file `main_antigravity.ipynb` untuk menjalankan pipeline utama.

## ⚙️ Konfigurasi

Edit file `config.py` untuk mengubah parameter proyek:

- **`my_project_id`** — Google Cloud Project ID kamu
- **`gadm_asset_id`** — Asset ID GADM Indonesia di GEE
- **`location_filters`** — Filter lokasi (Provinsi, Kabupaten, Kecamatan)

## 📦 Dependensi Utama

| Package            | Kegunaan                                      |
| ------------------ | --------------------------------------------- |
| `earthengine-api`  | Akses Google Earth Engine API                 |
| `geemap`           | Visualisasi interaktif peta GEE               |
| `pandas`           | Manipulasi data tabular                       |
| `matplotlib`       | Pembuatan grafik dan visualisasi              |
| `numpy`            | Komputasi numerik                             |
| `jupyter`          | Menjalankan Jupyter Notebook                  |

## 📝 Catatan

- Pastikan kamu sudah terdaftar di [Google Earth Engine](https://earthengine.google.com/) dan memiliki akses ke project GEE.
- Folder `output/` tidak di-track oleh Git. Hasil akan di-generate ulang saat notebook dijalankan.
