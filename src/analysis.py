"""Analisis inti RADAR Pemuda: indeks kerentanan, kuadran, K-Means, simulator NEET."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from src.config import INDIKATOR

KOMPONEN_INDEKS = [k for k, m in INDIKATOR.items() if m["indeks"]]


def potong_tahun(panel: pd.DataFrame, tahun: int) -> pd.DataFrame:
    return panel[panel["tahun"] == tahun].set_index("provinsi")


# ---------- 1. Indeks Kerentanan Pemuda (min-max, 0–100) ----------
def indeks_kerentanan(df: pd.DataFrame, bobot: dict | None = None) -> pd.DataFrame:
    """df: satu tahun, index = provinsi. Bobot default sama rata."""
    komponen = [k for k in KOMPONEN_INDEKS if k in df.columns and df[k].notna().any()]
    bobot = bobot or {k: 1 for k in komponen}
    skor = pd.DataFrame(index=df.index)
    for k in komponen:
        x = df[k]
        n = (x - x.min()) / (x.max() - x.min())
        skor[f"skor_{k}"] = n if INDIKATOR[k]["arah"] > 0 else 1 - n
    w = pd.Series({k: bobot.get(k, 0) for k in komponen}, dtype=float)
    w = w / w.sum()
    skor["ikp"] = sum(skor[f"skor_{k}"] * w[k] for k in komponen) * 100
    skor["peringkat"] = skor["ikp"].rank(ascending=False, method="min").astype("Int64")
    return skor


def uji_sensitivitas(df: pd.DataFrame, n_iter: int = 200, seed: int = 42) -> pd.DataFrame:
    """Bobot diacak (Dirichlet); hasil: rentang peringkat tiap provinsi."""
    rng = np.random.default_rng(seed)
    komponen = [k for k in KOMPONEN_INDEKS if k in df.columns and df[k].notna().any()]
    hasil = []
    for _ in range(n_iter):
        w = dict(zip(komponen, rng.dirichlet(np.ones(len(komponen)))))
        hasil.append(indeks_kerentanan(df, w)["peringkat"])
    r = pd.concat(hasil, axis=1).astype(float)
    return pd.DataFrame({"peringkat_min": r.min(axis=1), "peringkat_median": r.median(axis=1),
                         "peringkat_max": r.max(axis=1)}).astype(int)


# ---------- 2. Kuadran TPT vs NEET ----------
def kuadran(df: pd.DataFrame, x: str = "tpt", y: str = "neet") -> pd.DataFrame:
    mx, my = df[x].median(), df[y].median()

    def label(r):
        if pd.isna(r[x]) or pd.isna(r[y]):
            return None
        if r[x] < mx and r[y] >= my:
            return "Pengangguran tersembunyi"
        if r[x] >= mx and r[y] >= my:
            return "Rentan ganda"
        if r[x] >= mx and r[y] < my:
            return "Pengangguran terbuka"
        return "Relatif aman"

    out = df[[x, y]].copy()
    out["kuadran"] = out.apply(label, axis=1)
    out.attrs["median_x"], out.attrs["median_y"] = mx, my
    return out


# ---------- 3. Provinsi "paradoks" (pertanyaan a) ----------
def paradoks(panel: pd.DataFrame, tahun_awal: int, tahun_akhir: int, ambang: float = 0.1,
             buang: list[str] | None = None) -> pd.DataFrame:
    """Provinsi yang TPT-nya turun minimal `ambang` poin, tetapi NEET atau porsi informalnya
    naik minimal `ambang` poin. `buang`: provinsi yang seri datanya patah (pemekaran)."""
    a, b = potong_tahun(panel, tahun_awal), potong_tahun(panel, tahun_akhir)
    d = pd.DataFrame(index=b.index)
    for k in ["tpt", "neet", "informal"]:
        d[f"d_{k}"] = b[k] - a.reindex(b.index)[k]
    d = d.dropna(subset=["d_tpt", "d_neet", "d_informal"], how="any")
    if buang:
        d = d.drop(index=[x for x in buang if x in d.index])
    d["tpt_turun"] = d["d_tpt"] <= -ambang
    d["neet_naik"] = d["d_neet"] >= ambang
    d["informal_naik"] = d["d_informal"] >= ambang
    d["paradoks"] = d["tpt_turun"] & (d["neet_naik"] | d["informal_naik"])
    return d


# ---------- 4. K-Means ----------
def cari_k(df: pd.DataFrame, fitur: list[str], k_range=range(2, 7), seed: int = 42) -> pd.DataFrame:
    X = StandardScaler().fit_transform(df[fitur].dropna())
    rows = []
    for k in k_range:
        km = KMeans(n_clusters=k, n_init=200, random_state=seed).fit(X)
        rows.append({"k": k, "inertia": km.inertia_, "silhouette": silhouette_score(X, km.labels_)})
    return pd.DataFrame(rows)


def klaster(df: pd.DataFrame, fitur: list[str], k: int, seed: int = 42):
    data = df[fitur].dropna()
    scaler = StandardScaler().fit(data)
    km = KMeans(n_clusters=k, n_init=200, random_state=seed).fit(scaler.transform(data))
    label = pd.Series(km.labels_, index=data.index, name="klaster")
    profil = data.assign(klaster=label).groupby("klaster").mean().round(2)
    profil["jumlah_provinsi"] = label.value_counts().sort_index()
    return label, profil


def nama_klaster(profil: pd.DataFrame) -> dict:
    """Beri nama tiap klaster dari profil rata-ratanya (dibandingkan antarklaster)."""
    z = (profil[["neet", "tpt", "informal", "miskin"]] - profil[["neet", "tpt", "informal", "miskin"]].mean())
    z = z / profil[["neet", "tpt", "informal", "miskin"]].std(ddof=0)
    skor_terbuka = z["neet"] + z["tpt"]
    skor_tersembunyi = z["informal"] + z["miskin"] - z["tpt"]
    k_terbuka = skor_terbuka.idxmax()
    sisa = skor_tersembunyi.drop(k_terbuka)
    k_tersembunyi = sisa.idxmax()
    nama = {}
    for k in profil.index:
        if k == k_terbuka:
            nama[k] = "Rentan Ganda (NEET & TPT tinggi)"
        elif k == k_tersembunyi:
            nama[k] = "Rentan Tersembunyi (TPT rendah, informal & miskin tinggi)"
        else:
            nama[k] = "Relatif Tangguh"
    return nama


# ---------- 5. Simulator NEET (pertanyaan c) ----------
def simulasi_neet(df: pd.DataFrame, target: float | None = None) -> pd.DataFrame:
    """Potensi pemuda keluar dari NEET bila NEET provinsi turun ke target (default median nasional).
    Ini skenario, bukan prediksi."""
    target = df["neet"].median() if target is None else target
    out = df[["neet", "pend_15_24"]].dropna().copy()
    out["selisih_pp"] = (out["neet"] - target).clip(lower=0)
    out["potensi_pemuda"] = (out["selisih_pp"] / 100 * out["pend_15_24"]).round()
    out.attrs["target"] = target
    return out.sort_values("potensi_pemuda", ascending=False)
