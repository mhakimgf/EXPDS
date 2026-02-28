# PROMPT: Pengembangan Pipeline Analisis Kesehatan & Pertumbuhan Sawit (Multispectral Time-Series)

## Layer 1: Konteks & Peran (Context & Role)
Bertindaklah sebagai Senior Geospatial Data Scientist dan Python Software Engineer yang ahli dalam Google Earth Engine (GEE) Python API dan pustaka `geemap`. Tugasmu adalah membangun *codebase* modular untuk menganalisis kesehatan dan pertumbuhan kelapa sawit menggunakan data *time-series* multispektral di wilayah Riau, Indonesia. 

Fokus utama proyek ini adalah kebersihan kode, modularitas (pemisahan *concern* yang jelas antar fungsionalitas), dan kemampuan adaptasi konfigurasi untuk memudahkan perpindahan lingkungan kerja atau perubahan lokasi studi. Semua kode harus ditulis murni dalam Python (`import ee`, `import geemap`), bukan JavaScript.

## Layer 2: Spesifikasi Teknis & Arsitektur (Technical Specs & Architecture)
Bangun proyek ini dengan struktur file modular berikut. Pastikan setiap modul dapat dipanggil oleh modul utama tanpa *circular dependency*.

### 1. Modul Konfigurasi (`config.py`)
Modul ini hanya berisi variabel statis untuk *environment*. Gunakan struktur *dictionary* atau kelas *dataclass* agar rapi.
* `my_project_id` = 'ardent-particle-480118-k7'
* `gadm_asset_id` = 'users/mhakimgf/gadm41_IDN'
* `location_filters` = {
        'ADM1': 'Riau',
        'ADM2': 'Rokan Hulu',
        'ADM3': [] # Implementasikan logika: jika list kosong, abaikan. Jika ada isi (list of strings atau single string), filter GADM berdasarkan nama kecamatan.
    }

### 2. Modul Akuisisi Data (`data_loader.py`)
Buat dua fungsi/kelas terpisah di dalam modul ini:
* `get_sentinel2(roi, start_date, end_date)`: Mengambil *ImageCollection* COPERNICUS/S2_SR_HARMONIZED.
* `get_landsat8(roi, start_date, end_date)`: Mengambil *ImageCollection* LANDSAT/LC08/C02/T1_L2.
* **Kewajiban:** Terapkan *pixel-level cloud masking* (QA60/QA_PIXEL) pada kedua fungsi tersebut. Atur filter *scene-level cloud cover* awal pada batas moderat (misal 50%), lalu *masking* piksel awannya agar data *time-series* di daerah tropis (Riau) tetap padat.

### 3. Modul Preprocessing (`preprocessing.py`)
Fungsi-fungsi untuk mempersiapkan *ImageCollection*:
* Penerapan *scaling factors* (khusus Landsat 8 koleksi 2).
* Pembuatan komposit waktu (misal: *monthly median compositing*) untuk menstabilkan data *time-series*.
* Fungsi kliping otomatis berdasarkan Region of Interest (ROI) yang digenerate dari `config.py`.

### 4. Modul Indeks Vegetasi (`indices.py`)
Fungsi yang menerima citra tunggal atau *ImageCollection* dan menambahkan *band* baru:
* Fungsi untuk menghitung NDVI (Normalized Difference Vegetation Index) sebagai indikator dasar hijau daun.
* Fungsi untuk menghitung NDMI (Normalized Difference Moisture Index) atau LSWI untuk mengukur stres air pada tajuk sawit.

### 5. Modul Klasifikasi & Analisis (`classification.py`)
* Fungsi untuk memisahkan area sawit dari tutupan lahan lain (bisa berupa *placeholder* untuk model Random Forest atau *thresholding* indeks yang dikumpulkan dari *time-series*).
* Fungsi untuk mengekstraksi nilai *time-series* indeks (contoh: NDVI rata-rata per poligon atau zona) ke dalam bentuk struktur data tabular (Pandas DataFrame) via `geemap`.

## Layer 3: Instruksi Eksekusi & Format Output (Execution Instructions)
1. Tuliskan struktur direktori pohon (*folder tree*) dari proyek ini.
2. Berikan kode Python lengkap untuk masing-masing modul (`config.py`, `data_loader.py`, `preprocessing.py`, `indices.py`, dan `classification.py`).
3. Buat satu file `main_antigravity.ipynb` (atau blok kode utama yang menyatukan semuanya) yang menunjukkan alur pemanggilan file `config.py` untuk menginisiasi `ee.Initialize(project=config.my_project_id)`, membangun ROI dari GADM, mengambil data Sentinel & Landsat, memprosesnya, dan menampilkannya di peta interaktif menggunakan `geemap.Map()`.
4. Berikan komentar (*docstrings*) pada setiap fungsi untuk menjelaskan asumsi parameter yang digunakan.