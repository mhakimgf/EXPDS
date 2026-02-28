"""
preprocessing.py
================
Modul preprocessing ImageCollection GEE.
Menyediakan fungsi untuk scaling factor Landsat 8, komposit bulanan,
dan kliping ROI.

Tidak mengimpor modul internal lain (tidak ada circular dependency).
"""

import ee
from datetime import datetime, timedelta


def apply_landsat8_scaling(image: ee.Image) -> ee.Image:
    """
    Menerapkan scaling factor resmi Landsat 8 Collection 2 Level-2
    pada band optik dan termal.

    Band optik (SR_B2-SR_B7) menggunakan formula:
        reflektansi = nilai_piksel * 0.0000275 + (-0.2)

    Band termal (ST_B10) menggunakan formula:
        suhu_kelvin = nilai_piksel * 0.00341802 + 149.0

    Parameter
    ----------
    image : ee.Image
        Satu citra dari koleksi LANDSAT/LC08/C02/T1_L2.

    Returns
    -------
    ee.Image
        Citra dengan band optik dan termal yang sudah di-scale,
        properti metadata asli dipertahankan.

    Asumsi
    ------
    - Band optik tersedia sebagai SR_B2, SR_B3, SR_B4, SR_B5, SR_B6, SR_B7.
    - Band termal tersedia sebagai ST_B10.
    - Fungsi ini dipanggil lewat .map() pada ImageCollection Landsat 8
      yang sudah dimasking dari data_loader.py.
    """
    optical_bands = image.select('SR_B.').multiply(0.0000275).add(-0.2)
    thermal_band = image.select('ST_B10').multiply(0.00341802).add(149.0)
    return (
        image
        .addBands(optical_bands, overwrite=True)
        .addBands(thermal_band, overwrite=True)
    )


def make_monthly_composite(
    collection: ee.ImageCollection,
    start_date: str,
    end_date: str
) -> ee.ImageCollection:
    """
    Membuat komposit median bulanan dari sebuah ImageCollection.

    Menggunakan Python loop (client-side) untuk menghindari masalah
    GEE server-side evaluation dimana ee.List.map() + ee.Algorithms.If
    tetap mengevaluasi .median() pada koleksi kosong, menghasilkan
    image tanpa band.

    Setiap bulan diperiksa jumlah citranya via .getInfo() terlebih dahulu.
    Hanya bulan dengan >= 1 citra yang akan menghasilkan komposit median.

    Parameter
    ----------
    collection : ee.ImageCollection
        Koleksi citra input yang sudah difilter dan dimasking.
    start_date : str
        Tanggal mulai rentang komposit dalam format 'YYYY-MM-DD'.
    end_date : str
        Tanggal akhir rentang komposit dalam format 'YYYY-MM-DD'.

    Returns
    -------
    ee.ImageCollection
        Koleksi berisi satu citra per bulan (median composite).
        Hanya bulan yang memiliki citra sumber yang disertakan.
        Setiap citra memiliki properti 'system:time_start' (epoch ms)
        dan 'month_count' (jumlah citra sumber).

    Asumsi
    ------
    - Fungsi ini melakukan satu panggilan .getInfo() per bulan
      (12 panggilan untuk 1 tahun) untuk pengecekan client-side.
    - Bulan tanpa citra TIDAK menghasilkan image sama sekali.
    """
    start_dt = datetime.strptime(start_date, '%Y-%m-%d')
    end_dt = datetime.strptime(end_date, '%Y-%m-%d')

    composites = []
    current = start_dt

    while current < end_dt:
        # Hitung tanggal awal bulan berikutnya
        next_month = (current.replace(day=1) + timedelta(days=32)).replace(day=1)
        if next_month > end_dt:
            next_month = end_dt

        ms = current.strftime('%Y-%m-%d')
        me = next_month.strftime('%Y-%m-%d')

        monthly_col = collection.filterDate(ms, me)
        count = monthly_col.size().getInfo()  # Client-side check

        if count > 0:
            composite = (
                monthly_col
                .median()
                .set('system:time_start', ee.Date(ms).millis())
                .set('month_count', count)
            )
            composites.append(composite)
            print(f"  {ms[:7]}: {count} citra -> komposit median")
        else:
            print(f"  {ms[:7]}: dilewati (0 citra)")

        current = next_month

    if not composites:
        print("  [WARNING] Tidak ada bulan dengan data!")
        return ee.ImageCollection([])

    return ee.ImageCollection(composites)


def clip_to_roi(
    collection: ee.ImageCollection,
    roi: ee.Geometry
) -> ee.ImageCollection:
    """
    Mengklip setiap citra dalam ImageCollection ke batas ROI.

    Parameter
    ----------
    collection : ee.ImageCollection
        Koleksi citra yang akan di-clip.
    roi : ee.Geometry
        Batas wilayah studi sebagai objek geometri Earth Engine.

    Returns
    -------
    ee.ImageCollection
        Koleksi citra yang sudah di-clip ke batas ROI.

    Asumsi
    ------
    - Kliping dilakukan per-piksel sehingga tidak mengubah resolusi citra.
    - Operasi clip tidak membuang band atau mengubah nilai piksel
      di dalam ROI.
    """
    return collection.map(lambda img: img.clip(roi))
