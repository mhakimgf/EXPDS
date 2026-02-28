"""
config.py
=========
Modul konfigurasi statis untuk pipeline analisis kelapa sawit.
Berisi semua variabel environment yang diperlukan oleh modul-modul lain.
Tidak mengimpor modul internal lain (tidak ada circular dependency).
"""

from dataclasses import dataclass, field
from typing import Union


@dataclass
class ProjectConfig:
    """
    Konfigurasi utama proyek GEE untuk analisis kelapa sawit di Riau.

    Attributes
    ----------
    my_project_id : str
        Google Cloud Project ID yang terhubung ke Earth Engine.
    gadm_asset_id : str
        Asset ID dari dataset GADM Indonesia di GEE.
    location_filters : dict
        Filter lokasi administratif.
        - 'ADM1': Provinsi (str)
        - 'ADM2': Kabupaten/Kota (str)
        - 'ADM3': Kecamatan (list of str atau str).
          Jika list kosong [], filter ADM3 diabaikan.
          Jika berisi satu string, dikonversi menjadi list satu elemen.
          Jika berisi list of strings, semua kecamatan tersebut disertakan.
    """

    my_project_id: str = 'ardent-particle-480118-k7'
    gadm_asset_id: str = 'users/mhakimgf/gadm41_IDN'
    location_filters: dict = field(default_factory=lambda: {
        'ADM1': 'Riau',
        'ADM2': 'Rokan Hulu',
        'ADM3': []  # Kosong = tidak difilter per kecamatan.
                    # Contoh isi: ['Rambah', 'Ujungbatu'] atau 'Rambah'
    })

    def get_adm3_list(self) -> list:
        """
        Mengembalikan daftar ADM3 yang sudah distandarisasi sebagai list of str.

        Returns
        -------
        list
            List nama kecamatan. Kosong jika tidak ada filter ADM3.
        """
        adm3 = self.location_filters.get('ADM3', [])
        if isinstance(adm3, str):
            return [adm3]
        return list(adm3)

    def has_adm3_filter(self) -> bool:
        """
        Memeriksa apakah filter ADM3 aktif.

        Returns
        -------
        bool
            True jika ada filter ADM3, False jika ADM3 adalah list kosong.
        """
        return len(self.get_adm3_list()) > 0


# Instansiasi tunggal yang siap diimpor oleh modul lain
config = ProjectConfig()
