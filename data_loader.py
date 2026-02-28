"""
data_loader.py
==============
Modul akuisisi data dari Google Earth Engine.
Menyediakan fungsi untuk mengambil ImageCollection Sentinel-2 dan Landsat 8
dengan pixel-level cloud masking yang sudah diterapkan.

Tidak mengimpor modul internal lain (tidak ada circular dependency).
"""

import ee


# ---------------------------------------------------------------------------
# Helper: Cloud Masking
# ---------------------------------------------------------------------------

def _mask_s2_clouds(image: ee.Image) -> ee.Image:
    """
    Menerapkan pixel-level cloud masking pada citra Sentinel-2 SR Harmonized
    menggunakan band QA60.

    Parameter
    ---------
    image : ee.Image
        Satu citra dari koleksi S2_SR_HARMONIZED.

    Returns
    -------
    ee.Image
        Citra dengan piksel awan dan cirrus dimasking (bernilai 0/null).

    Asumsi
    ------
    - Bit 10 pada QA60 = opaque clouds
    - Bit 11 pada QA60 = cirrus clouds
    - Piksel yang termasuk salah satu kategori tersebut akan dimasking.
    """
    qa = image.select('QA60')
    cloud_bit_mask = 1 << 10   # bit 10: opaque clouds
    cirrus_bit_mask = 1 << 11  # bit 11: cirrus

    mask = (
        qa.bitwiseAnd(cloud_bit_mask).eq(0)
        .And(qa.bitwiseAnd(cirrus_bit_mask).eq(0))
    )
    return (
        image.updateMask(mask)
        .divide(10000)
        .copyProperties(image, image.propertyNames())
    )


def _mask_landsat8_clouds(image: ee.Image) -> ee.Image:
    """
    Menerapkan pixel-level cloud masking pada citra Landsat 8 Collection 2
    menggunakan band QA_PIXEL.

    Parameter
    ---------
    image : ee.Image
        Satu citra dari koleksi LANDSAT/LC08/C02/T1_L2.

    Returns
    -------
    ee.Image
        Citra dengan piksel awan dan cloud shadow dimasking.

    Asumsi
    ------
    - Bit 3 pada QA_PIXEL = cloud shadow
    - Bit 4 pada QA_PIXEL = cloud
    - Keduanya dimasking untuk memaksimalkan densitas data time-series.
    """
    qa = image.select('QA_PIXEL')
    cloud_shadow_bit = 1 << 3  # bit 3: cloud shadow
    cloud_bit = 1 << 4         # bit 4: cloud

    mask = (
        qa.bitwiseAnd(cloud_shadow_bit).eq(0)
        .And(qa.bitwiseAnd(cloud_bit).eq(0))
    )
    return image.updateMask(mask)


# ---------------------------------------------------------------------------
# Fungsi Publik
# ---------------------------------------------------------------------------

def get_sentinel2(
    roi: ee.Geometry,
    start_date: str,
    end_date: str,
    cloud_cover_pct: int = 50
) -> ee.ImageCollection:
    """
    Mengambil dan memproses ImageCollection Sentinel-2 SR Harmonized
    untuk sebuah Region of Interest (ROI) dan rentang tanggal tertentu.

    Alur proses:
    1. Filter spasial berdasarkan ROI.
    2. Filter temporal berdasarkan start_date dan end_date.
    3. Scene-level filter: hapus citra dengan cloud cover > cloud_cover_pct.
    4. Pixel-level cloud masking menggunakan QA60.

    Parameter
    ---------
    roi : ee.Geometry
        Region of Interest sebagai objek geometri Earth Engine.
    start_date : str
        Tanggal mulai dalam format 'YYYY-MM-DD'.
    end_date : str
        Tanggal akhir dalam format 'YYYY-MM-DD'.
    cloud_cover_pct : int, optional
        Ambang batas scene-level cloud cover (persen). Default 50.
        Filter awal dengan nilai moderat ini menjaga densitas time-series
        di daerah tropis seperti Riau yang sering berawan.

    Returns
    -------
    ee.ImageCollection
        Koleksi citra Sentinel-2 yang sudah dimasking dan dibagi 10000
        (reflektansi permukaan dalam rentang 0-1).
    """
    collection = (
        ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        .filterBounds(roi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_cover_pct))
        .map(_mask_s2_clouds)
    )
    return collection


def get_landsat8(
    roi: ee.Geometry,
    start_date: str,
    end_date: str,
    cloud_cover_pct: int = 50
) -> ee.ImageCollection:
    """
    Mengambil dan memproses ImageCollection Landsat 8 Collection 2 Tier 1 L2
    untuk sebuah Region of Interest (ROI) dan rentang tanggal tertentu.

    Alur proses:
    1. Filter spasial berdasarkan ROI.
    2. Filter temporal berdasarkan start_date dan end_date.
    3. Scene-level filter: hapus citra dengan cloud cover > cloud_cover_pct.
    4. Pixel-level cloud masking menggunakan QA_PIXEL.

    Parameter
    ---------
    roi : ee.Geometry
        Region of Interest sebagai objek geometri Earth Engine.
    start_date : str
        Tanggal mulai dalam format 'YYYY-MM-DD'.
    end_date : str
        Tanggal akhir dalam format 'YYYY-MM-DD'.
    cloud_cover_pct : int, optional
        Ambang batas scene-level cloud cover (persen). Default 50.
        Filter awal ini mengurangi beban komputasi tanpa terlalu
        mengorbankan densitas time-series.

    Returns
    -------
    ee.ImageCollection
        Koleksi citra Landsat 8 yang sudah dimasking.
        Catatan: Scaling factor Landsat 8 C2 diterapkan di preprocessing.py,
        bukan di sini, agar pemisahan concern tetap bersih.
    """
    collection = (
        ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
        .filterBounds(roi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt('CLOUD_COVER', cloud_cover_pct))
        .map(_mask_landsat8_clouds)
    )
    return collection
