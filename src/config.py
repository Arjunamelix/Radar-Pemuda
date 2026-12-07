"""Konfigurasi indikator dan daftar provinsi RADAR Pemuda."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

# 38 provinsi (penamaan baku yang dipakai di seluruh proyek)
PROVINSI_38 = [
    "Aceh", "Sumatera Utara", "Sumatera Barat", "Riau", "Jambi",
    "Sumatera Selatan", "Bengkulu", "Lampung", "Kepulauan Bangka Belitung",
    "Kepulauan Riau", "DKI Jakarta", "Jawa Barat", "Jawa Tengah",
    "DI Yogyakarta", "Jawa Timur", "Banten", "Bali", "Nusa Tenggara Barat",
    "Nusa Tenggara Timur", "Kalimantan Barat", "Kalimantan Tengah",
    "Kalimantan Selatan", "Kalimantan Timur", "Kalimantan Utara",
    "Sulawesi Utara", "Sulawesi Tengah", "Sulawesi Selatan",
    "Sulawesi Tenggara", "Gorontalo", "Sulawesi Barat", "Maluku",
    "Maluku Utara", "Papua Barat", "Papua Barat Daya", "Papua",
    "Papua Selatan", "Papua Tengah", "Papua Pegunungan",
]
PROVINSI_PEMEKARAN = ["Papua Barat Daya", "Papua Selatan", "Papua Tengah", "Papua Pegunungan"]

# Variasi penulisan nama di tabel BPS -> nama baku
ALIAS_PROVINSI = {
    "ACEH": "Aceh", "NANGGROE ACEH DARUSSALAM": "Aceh",
    "KEP. BANGKA BELITUNG": "Kepulauan Bangka Belitung",
    "BANGKA BELITUNG": "Kepulauan Bangka Belitung",
    "KEP. RIAU": "Kepulauan Riau",
    "DKI JAKARTA": "DKI Jakarta", "D K I JAKARTA": "DKI Jakarta",
    "DI YOGYAKARTA": "DI Yogyakarta", "D I YOGYAKARTA": "DI Yogyakarta",
    "DAERAH ISTIMEWA YOGYAKARTA": "DI Yogyakarta",
}

# File mentah per indikator (format lebar: kolom 1 = provinsi, kolom lain = tahun)
# arah: +1 = makin tinggi makin rentan, -1 = makin tinggi makin baik
INDIKATOR = {
    "neet":        {"file": "neet.csv",           "label": "NEET 15–24 (%)",            "arah": +1, "indeks": True},
    "tpt":         {"file": "tpt.csv",            "label": "TPT (%)",                   "arah": +1, "indeks": True},
    "informal":    {"file": "informal.csv",       "label": "Pekerja informal (%)",      "arah": +1, "indeks": True},
    "miskin":      {"file": "miskin.csv",         "label": "Penduduk miskin (%)",       "arah": +1, "indeks": True},
    "upah":        {"file": "upah.csv",           "label": "Rata-rata upah (Rp)",       "arah": -1, "indeks": False},  # konteks saja: belum disesuaikan harga antarprovinsi
    "pend_15_24":  {"file": "penduduk_15_24.csv", "label": "Penduduk 15–24 (jiwa)",     "arah": 0,  "indeks": False},
    # opsional, isi jika tabel TPT 15–24 per provinsi tersedia
    "tpt_muda":    {"file": "tpt_muda.csv",       "label": "TPT 15–24 (%)",             "arah": +1, "indeks": False},
}

TAHUN_ANALISIS = 2025          # tahun terbaru yang lengkap untuk semua indikator
FITUR_KLASTER = ["neet", "tpt", "informal", "miskin"]
PROVINSI_PATAH_SERI = ["Papua", "Papua Barat"]  # wilayahnya berubah karena pemekaran 2022
