"""
classification.py
=================
Modul klasifikasi tutupan lahan dan ekstraksi time-series ke DataFrame.
Menyediakan fungsi untuk memisahkan area sawit dari tutupan lahan lain
serta mengekstraksi data indeks vegetasi ke format tabel (Pandas DataFrame).

Dependensi eksternal: ee, geemap, pandas.
Tidak mengimpor modul internal lain (tidak ada circular dependency).
"""

import ee
import pandas as pd


def classify_oil_palm(
    image: ee.Image,
    ndvi_threshold: float = 0.4
) -> ee.Image:
    """
    Mengklasifikasikan piksel sebagai area kelapa sawit menggunakan
    thresholding NDVI sederhana.

    Metode ini merupakan pendekatan awal (placeholder) yang dapat digantikan
    dengan model Machine Learning (misal Random Forest via ee.Classifier)
    ketika training data tersedia.

    Logika klasifikasi:
        - Piksel dengan NDVI >= ndvi_threshold diklasifikasikan sebagai
          potensi vegetasi padat (sawit atau hutan).
        - Pada konteks Riau, nilai NDVI >= 0.4 umumnya mencerminkan kanopi
          sawit dewasa, meski diperlukan validasi lapangan untuk akurasi tinggi.

    Parameter
    ----------
    image : ee.Image
        Citra input yang sudah mengandung band 'NDVI'
        (hasil dari modul indices.py).
    ndvi_threshold : float, optional
        Ambang batas NDVI untuk klasifikasi. Default 0.4.
        Nilai ini bersifat konservatif untuk daerah tropis;
        sesuaikan berdasarkan hasil validasi lapangan.

    Returns
    -------
    ee.Image
        Citra klasifikasi biner dengan satu band bernama 'oil_palm_mask':
        - 1 = area terklasifikasi sebagai sawit (NDVI >= threshold)
        - 0 = area non-sawit

    Asumsi
    ------
    - Band 'NDVI' harus sudah ada di citra input.
    - Threshold NDVI ini tidak membedakan antara sawit dan tutupan
      hijau lainnya (hutan, kebun campuran). Untuk akurasi lebih tinggi,
      gunakan classifier seperti ee.Classifier.smileRandomForest().
    """
    ndvi = image.select('NDVI')
    oil_palm_mask = ndvi.gte(ndvi_threshold).rename('oil_palm_mask')
    return image.addBands(oil_palm_mask)


def extract_timeseries_to_df(
    collection: ee.ImageCollection,
    roi: ee.Geometry,
    index_bands: list = None,
    scale: int = 30,
    max_pixels: int = 1e9
) -> pd.DataFrame:
    """
    Mengekstraksi nilai rata-rata satu atau beberapa band indeks vegetasi
    dari sebuah ImageCollection ke dalam Pandas DataFrame.

    Setiap baris DataFrame merepresentasikan satu citra (satu titik waktu),
    dengan kolom berisi tanggal dan nilai rata-rata indeks dalam ROI.

    Menggunakan pendekatan client-side iterasi per-image via .getInfo()
    untuk transparansi dan robustness (menghindari geemap.ee_to_df yang
    bisa silent-fail).

    Parameter
    ----------
    collection : ee.ImageCollection
        Koleksi citra yang sudah mengandung band indeks (NDVI, NDMI, dll.).
    roi : ee.Geometry
        Region of Interest untuk komputasi nilai rata-rata.
    index_bands : list of str, optional
        Daftar nama band yang akan diekstraksi.
        Default: ['NDVI', 'NDMI'].
    scale : int, optional
        Resolusi spasial dalam meter untuk reduceRegion.
        Default 30m (sesuai resolusi Landsat 8; gunakan 10 untuk Sentinel-2).
    max_pixels : int atau float, optional
        Batas maksimum piksel untuk reduceRegion. Default 1e9.
        Naikkan jika ROI sangat besar dan terjadi error komputasi.

    Returns
    -------
    pd.DataFrame
        DataFrame dengan kolom:
        - 'date' : tanggal citra (datetime)
        - Satu kolom per band indeks yang diminta (nilai rata-rata float)
        Baris yang memiliki semua nilai NaN dibuang.
    """
    if index_bands is None:
        index_bands = ['NDVI', 'NDMI']

    # Cek jumlah citra terlebih dahulu
    n_images = collection.size().getInfo()
    print(f"    Jumlah citra di koleksi: {n_images}")

    if n_images == 0:
        print("    [WARNING] Koleksi kosong, mengembalikan DataFrame kosong.")
        return pd.DataFrame(columns=['date'] + index_bands)

    # Buat FeatureCollection dari reduceRegion per citra
    def _reduce_image(image):
        """Mereduksi satu citra menjadi nilai rata-rata per band di dalam ROI."""
        stats = image.select(index_bands).reduceRegion(
            reducer=ee.Reducer.mean(),
            geometry=roi,
            scale=scale,
            maxPixels=max_pixels
        )
        date = ee.Date(image.get('system:time_start')).format('YYYY-MM-dd')
        return ee.Feature(None, stats.set('date', date))

    fc = ee.FeatureCollection(collection.map(_reduce_image))

    # Download via .getInfo() langsung (lebih reliable daripada geemap.ee_to_df)
    fc_info = fc.getInfo()
    features = fc_info.get('features', [])
    print(f"    Features yang didapat: {len(features)}")

    if not features:
        print("    [WARNING] Tidak ada features, mengembalikan DataFrame kosong.")
        return pd.DataFrame(columns=['date'] + index_bands)

    rows = [feat['properties'] for feat in features]
    df = pd.DataFrame(rows)

    print(f"    Kolom DataFrame: {list(df.columns)}")

    # Pastikan kolom 'date' ada dan tipe datetime
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)

    # Buang baris yang semua nilai indeksnya NaN
    existing_bands = [b for b in index_bands if b in df.columns]
    if existing_bands:
        df = df.dropna(subset=existing_bands, how='all')

    return df
