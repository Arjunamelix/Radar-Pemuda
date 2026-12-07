"""Membaca tabel BPS (format lebar) lalu menggabungkannya menjadi satu panel provinsi x tahun.

Cara pakai:  python -m src.clean
Hasil     :  data/processed/panel_provinsi.csv
"""
import re
import pandas as pd

from src.config import RAW_DIR, PROCESSED_DIR, INDIKATOR, PROVINSI_38, ALIAS_PROVINSI


def normalisasi_provinsi(nama: str) -> str | None:
    if pd.isna(nama):
        return None
    s = re.sub(r"\s+", " ", str(nama)).strip()
    up = s.upper()
    if up in ALIAS_PROVINSI:
        return ALIAS_PROVINSI[up]
    for p in PROVINSI_38:
        if p.upper() == up:
            return p
    return None  # baris non-provinsi (INDONESIA, catatan kaki, dll.) dibuang


def angka(x):
    """Ubah teks angka gaya Indonesia ('1.234,5', '-', '…') menjadi float."""
    if pd.isna(x):
        return None
    s = str(x).strip()
    if s in {"", "-", "…", "...", "NA", "n.a"}:
        return None
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def baca_lebar(path, nama_indikator: str) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    df = df.rename(columns={df.columns[0]: "provinsi"})
    df["provinsi"] = df["provinsi"].map(normalisasi_provinsi)
    df = df.dropna(subset=["provinsi"])
    tahun_cols = [c for c in df.columns if re.fullmatch(r"\d{4}", str(c).strip())]
    long = df.melt(id_vars="provinsi", value_vars=tahun_cols, var_name="tahun", value_name=nama_indikator)
    long["tahun"] = long["tahun"].astype(int)
    long[nama_indikator] = long[nama_indikator].map(angka)
    return long


def bangun_panel() -> pd.DataFrame:
    panel = None
    laporan = []
    for kode, meta in INDIKATOR.items():
        path = RAW_DIR / meta["file"]
        if not path.exists():
            laporan.append(f"  - {meta['file']}: BELUM ADA")
            continue
        d = baca_lebar(path, kode)
        laporan.append(f"  - {meta['file']}: {d['provinsi'].nunique()} provinsi, tahun {d['tahun'].min()}–{d['tahun'].max()}")
        panel = d if panel is None else panel.merge(d, on=["provinsi", "tahun"], how="outer")
    print("Status data mentah:\n" + "\n".join(laporan))
    if panel is None:
        raise SystemExit("Belum ada file di data/raw/. Lihat data/raw/README.md")
    panel = panel.sort_values(["provinsi", "tahun"]).reset_index(drop=True)
    return panel


if __name__ == "__main__":
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    panel = bangun_panel()
    out = PROCESSED_DIR / "panel_provinsi.csv"
    panel.to_csv(out, index=False)
    print(f"\nTersimpan: {out}  ({len(panel)} baris)")
    print("\nJumlah nilai kosong per indikator per tahun:")
    print(panel.drop(columns="provinsi").groupby("tahun").apply(lambda g: g.isna().sum()).drop(columns="tahun", errors="ignore"))
