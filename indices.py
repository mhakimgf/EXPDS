"""
indices.py
==========
Modul perhitungan indeks vegetasi untuk analisis kesehatan kelapa sawit.
Menyediakan fungsi untuk menambahkan NDVI, NDMI/LSWI, False Color Composite,
dan NDRE (Red Edge) sebagai band baru pada citra atau ImageCollection GEE.

Tidak mengimpor modul internal lain (tidak ada circular dependency).
"""

import ee


# ---------------------------------------------------------------------------
# Mapping nama band per sensor
# ---------------------------------------------------------------------------

# Pemetaan band berdasarkan sensor untuk menghindari hardcoded band name
BAND_MAP = {
    'S2': {
        'red':  'B4',
        'green': 'B3',
        'nir':  'B8',
        'swir': 'B11',      # SWIR-1 Sentinel-2 untuk NDMI
        'red_edge': 'B5',   # Red Edge 1 (705 nm) Sentinel-2
    },
    'L8': {
        'red':  'SR_B4',
        'green': 'SR_B3',
        'nir':  'SR_B5',
        'swir': 'SR_B6',    # SWIR-1 Landsat 8 untuk NDMI
        'red_edge': None,   # Landsat 8 tidak memiliki band Red Edge
    }
}


# ---------------------------------------------------------------------------
# Fungsi per-citra (digunakan langsung atau via .map())
# ---------------------------------------------------------------------------

def add_ndvi(
    image: ee.Image,
    nir_band: str,
    red_band: str
) -> ee.Image:
    """
    Menambahkan band NDVI (Normalized Difference Vegetation Index) pada citra.

    Formula: NDVI = (NIR - RED) / (NIR + RED)

    NDVI mengukur kerapatan dan kehijauan vegetasi. Nilai mendekati 1
    menunjukkan vegetasi lebat dan sehat; nilai mendekati 0 atau negatif
    menunjukkan tanah kosong, air, atau permukaan non-vegetasi.

    Parameter
    ----------
    image : ee.Image
        Citra input yang mengandung band NIR dan RED.
    nir_band : str
        Nama band Near-Infrared pada citra (misal 'B8' untuk S2, 'SR_B5' untuk L8).
    red_band : str
        Nama band Red pada citra (misal 'B4' untuk S2, 'SR_B4' untuk L8).

    Returns
    -------
    ee.Image
        Citra asli dengan tambahan band baru bernama 'NDVI'.
        Nilai NDVI berada dalam rentang [-1, 1].
    """
    ndvi = image.normalizedDifference([nir_band, red_band]).rename('NDVI')
    return image.addBands(ndvi)


def add_ndmi(
    image: ee.Image,
    nir_band: str,
    swir_band: str
) -> ee.Image:
    """
    Menambahkan band NDMI (Normalized Difference Moisture Index) pada citra.
    NDMI identik dengan LSWI (Land Surface Water Index).

    Formula: NDMI = (NIR - SWIR) / (NIR + SWIR)

    NDMI digunakan untuk mengukur kandungan kelembaban pada kanopi vegetasi.
    Nilai NDMI yang rendah atau negatif mengindikasikan stres air pada
    tajuk kelapa sawit, berguna untuk deteksi dini potensi kematian tanaman.

    Parameter
    ----------
    image : ee.Image
        Citra input yang mengandung band NIR dan SWIR.
    nir_band : str
        Nama band Near-Infrared (misal 'B8' untuk S2, 'SR_B5' untuk L8).
    swir_band : str
        Nama band Short-Wave Infrared-1 (misal 'B11' untuk S2, 'SR_B6' untuk L8).

    Returns
    -------
    ee.Image
        Citra asli dengan tambahan band baru bernama 'NDMI'.
        Nilai NDMI berada dalam rentang [-1, 1].
    """
    ndmi = image.normalizedDifference([nir_band, swir_band]).rename('NDMI')
    return image.addBands(ndmi)


def add_false_color(
    image: ee.Image,
    nir_band: str,
    red_band: str,
    green_band: str
) -> ee.Image:
    """
    Menambahkan band False Color Composite (FCC) pada citra.

    Komposisi FCC menggunakan NIR-Red-Green yang dipetakan ke channel
    R-G-B untuk visualisasi:
    - Vegetasi tampil berwarna MERAH (reflektansi NIR tinggi)
    - Tanah tampil COKLAT / HIJAU KUSAM
    - Air tampil GELAP (absorpsi kuat di semua band)

    Band yang digunakan:
    - Sentinel-2: B8 (NIR), B4 (Red), B3 (Green)
    - Landsat 8:  SR_B5 (NIR), SR_B4 (Red), SR_B3 (Green)

    Parameter
    ----------
    image : ee.Image
        Citra input yang mengandung band NIR, Red, dan Green.
    nir_band : str
        Nama band Near-Infrared.
    red_band : str
        Nama band Red.
    green_band : str
        Nama band Green.

    Returns
    -------
    ee.Image
        Citra asli dengan tambahan 3 band baru:
        - 'FC_R' : channel Red (dari NIR)
        - 'FC_G' : channel Green (dari Red)
        - 'FC_B' : channel Blue (dari Green)

        Gunakan visParams berikut untuk visualisasi di GEE:
        {'bands': ['FC_R', 'FC_G', 'FC_B'], 'min': 0, 'max': 0.3}
    """
    fc_r = image.select(nir_band).rename('FC_R')
    fc_g = image.select(red_band).rename('FC_G')
    fc_b = image.select(green_band).rename('FC_B')
    return image.addBands(fc_r).addBands(fc_g).addBands(fc_b)


def add_ndre(
    image: ee.Image,
    nir_band: str,
    red_edge_band: str
) -> ee.Image:
    """
    Menambahkan band NDRE (Normalized Difference Red Edge Index) pada citra.

    Formula: NDRE = (NIR - Red Edge) / (NIR + Red Edge)

    NDRE memanfaatkan perbedaan reflektansi antara NIR dan Red Edge
    untuk mengukur absorpsi infrared oleh kanopi tanaman. Pada kelapa
    sawit dewasa, absorpsi klorofil pada panjang gelombang Red Edge
    menghasilkan kontras yang khas, sehingga NDRE berguna untuk:
    - Membedakan sawit dari vegetasi lain
    - Mendeteksi tingkat kesehatan kanopi sawit
    - Mengidentifikasi area dengan absorpsi infrared yang kuat

    Parameter
    ----------
    image : ee.Image
        Citra input yang mengandung band NIR dan Red Edge.
    nir_band : str
        Nama band Near-Infrared (misal 'B8' untuk S2).
    red_edge_band : str
        Nama band Red Edge (misal 'B5' untuk S2 - 705 nm).

    Returns
    -------
    ee.Image
        Citra asli dengan tambahan band baru bernama 'NDRE'.
        Nilai NDRE berada dalam rentang [-1, 1].

    Catatan
    -------
    - Hanya tersedia untuk Sentinel-2 (Landsat 8 tidak memiliki
      band Red Edge).
    - Band B5 Sentinel-2 (705 nm) dipilih karena paling sensitif
      terhadap variasi klorofil pada Red Edge region.
    """
    ndre = image.normalizedDifference([nir_band, red_edge_band]).rename('NDRE')
    return image.addBands(ndre)


# ---------------------------------------------------------------------------
# Fungsi koleksi (wrapper dengan sensor-aware band selection)
# ---------------------------------------------------------------------------

def add_indices_to_collection(
    collection: ee.ImageCollection,
    sensor: str = 'S2'
) -> ee.ImageCollection:
    """
    Menambahkan band NDVI, NDMI, False Color Composite, dan NDRE
    ke seluruh ImageCollection secara otomatis berdasarkan jenis sensor.

    Fungsi ini memetakan semua fungsi indeks ke setiap citra dalam
    koleksi, menggunakan nama band yang sesuai dengan sensor yang dipilih.

    Band yang ditambahkan:
    - NDVI: Normalized Difference Vegetation Index
    - NDMI: Normalized Difference Moisture Index
    - FC_R, FC_G, FC_B: False Color Composite (NIR-Red-Green)
    - NDRE: Normalized Difference Red Edge Index (hanya Sentinel-2)

    Parameter
    ----------
    collection : ee.ImageCollection
        Koleksi citra input. Harus sudah dimasking dan di-scale.
    sensor : str, optional
        Jenis sensor: 'S2' untuk Sentinel-2 atau 'L8' untuk Landsat 8.
        Default 'S2'.

    Returns
    -------
    ee.ImageCollection
        Koleksi dengan band indeks yang sudah ditambahkan
        ke setiap citra.

    Raises
    ------
    ValueError
        Jika nilai `sensor` bukan 'S2' atau 'L8'.

    Asumsi
    ------
    - Koleksi Sentinel-2 telah dibagi 10000 (reflektansi 0-1) oleh data_loader.
    - Koleksi Landsat 8 telah diterapkan scaling factor oleh preprocessing.
    - Band NDVI, NDMI, dan NDRE berada dalam rentang [-1, 1].
    - NDRE hanya dihitung untuk Sentinel-2 (Landsat 8 tidak memiliki Red Edge).
    """
    if sensor not in BAND_MAP:
        raise ValueError(
            f"Sensor '{sensor}' tidak dikenal. Pilih 'S2' atau 'L8'."
        )

    bands = BAND_MAP[sensor]
    nir_band       = bands['nir']
    red_band       = bands['red']
    green_band     = bands['green']
    swir_band      = bands['swir']
    red_edge_band  = bands['red_edge']  # None untuk Landsat 8

    def _add_all_indices(image: ee.Image) -> ee.Image:
        """Menambahkan semua indeks dan band komposit ke satu citra."""
        image = add_ndvi(image, nir_band, red_band)
        image = add_ndmi(image, nir_band, swir_band)
        image = add_false_color(image, nir_band, red_band, green_band)
        if red_edge_band is not None:
            image = add_ndre(image, nir_band, red_edge_band)
        return image

    return collection.map(_add_all_indices)
