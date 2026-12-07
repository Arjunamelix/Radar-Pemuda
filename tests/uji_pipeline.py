"""UJI KODE SAJA — membuat data ACAK sementara untuk memastikan pipeline jalan.
JANGAN dipakai sebagai data karya (guidebook melarang data fiktif).
Jalankan: python -m tests.uji_pipeline   (file uji dihapus otomatis setelah selesai)
"""
import shutil
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import src.config as cfg

tmp = Path(tempfile.mkdtemp())
cfg.RAW_DIR, cfg.PROCESSED_DIR = tmp / "raw", tmp / "processed"
cfg.RAW_DIR.mkdir(); cfg.PROCESSED_DIR.mkdir()
import src.clean as clean  # noqa: E402
clean.RAW_DIR, clean.PROCESSED_DIR = cfg.RAW_DIR, cfg.PROCESSED_DIR
from src import analysis as an  # noqa: E402

rng = np.random.default_rng(0)
tahun = list(range(2019, 2026))
for kode, meta in cfg.INDIKATOR.items():
    if kode == "tpt_muda":
        continue
    rows = []
    for p in cfg.PROVINSI_38 + ["INDONESIA"]:
        base = {"neet": 20, "tpt": 5, "informal": 60, "miskin": 10, "upah": 3e6, "pend_15_24": 1e6}[kode]
        vals = [None if (p in cfg.PROVINSI_PEMEKARAN and t < 2023) else round(base * rng.uniform(0.5, 1.5), 2) for t in tahun]
        rows.append([p.upper()] + vals)
    pd.DataFrame(rows, columns=["Provinsi"] + [str(t) for t in tahun]).to_csv(cfg.RAW_DIR / meta["file"], index=False)

panel = clean.bangun_panel()
assert panel["provinsi"].nunique() == 38, "harus 38 provinsi"
df = an.potong_tahun(panel, 2025)
ikp = an.indeks_kerentanan(df)
assert ikp["ikp"].between(0, 100).all()
print(an.kuadran(df)["kuadran"].value_counts())
print(an.paradoks(panel, 2023, 2025)["paradoks"].sum(), "provinsi paradoks (acak)")
print(an.cari_k(df, ["neet", "tpt", "informal", "miskin", "upah"]))
print(an.klaster(df, ["neet", "tpt", "informal", "miskin", "upah"], 3)[1])
print(an.simulasi_neet(df).head(3))
print(an.uji_sensitivitas(df, n_iter=50).head(3))
shutil.rmtree(tmp)
print("\nSEMUA UJI LULUS")
