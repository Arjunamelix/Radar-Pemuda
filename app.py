"""RADAR Pemuda — Dashboard Streamlit.   Jalankan: streamlit run app.py"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import analysis as an
from src.config import (FITUR_KLASTER, INDIKATOR, PROCESSED_DIR, PROVINSI_PATAH_SERI, RAW_DIR,
                        TAHUN_ANALISIS)
from src.geo import IBU_KOTA

st.set_page_config(page_title="RADAR Pemuda", page_icon="📡", layout="wide")

# Warna: 3 slot kategorikal pertama (aman untuk buta warna) + abu netral
WARNA_KLASTER = {"Rentan Ganda (NEET & TPT tinggi)": "#f47230",
                 "Rentan Tersembunyi (TPT rendah, informal & miskin tinggi)": "#257de0",
                 "Relatif Tangguh": "#00b894"}
WARNA_KUADRAN = {"Rentan ganda": "#f47230", "Pengangguran tersembunyi": "#257de0",
                 "Pengangguran terbuka": "#f2a600", "Relatif aman": "#00b894"}
SIMBOL_KUADRAN = {"Rentan ganda": "diamond", "Pengangguran tersembunyi": "circle",
                  "Pengangguran terbuka": "square", "Relatif aman": "triangle-up"}
URUT_KLASTER = list(WARNA_KLASTER)
FMT = lambda x, d=2: f"{round(float(x) + 1e-9, d):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
LAYOUT = dict(template="simple_white", font=dict(size=13), margin=dict(l=10, r=10, t=40, b=10))


@st.cache_data
def muat():
    panel = pd.read_csv(PROCESSED_DIR / "panel_provinsi.csv")
    tk = pd.read_csv(RAW_DIR / "sumut_kabkota_tpt.csv")
    pk = pd.read_csv(RAW_DIR / "sumut_kabkota_penduduk_15_24.csv")[["kabkota", "2025"]]
    sumut = tk.merge(pk.rename(columns={"2025": "pend_15_24"}), on="kabkota")
    return panel, sumut


@st.cache_data
def hitung(tahun: int):
    panel, _ = muat()
    d = an.potong_tahun(panel, tahun)
    ikp = an.indeks_kerentanan(d)
    kd = an.kuadran(d)
    lab, profil = an.klaster(d, FITUR_KLASTER, 3)
    nama = an.nama_klaster(profil)
    d = d.join(ikp[["ikp", "peringkat"]]).join(kd[["kuadran"]])
    d["kelompok"] = lab.map(nama)
    profil.index = profil.index.map(nama)
    return d, kd.attrs["median_x"], kd.attrs["median_y"], profil.reindex(URUT_KLASTER)


panel, sumut = muat()
d, MED_TPT, MED_NEET, profil = hitung(TAHUN_ANALISIS)
sim = an.simulasi_neet(d)
jp = an.paradoks(panel, 2019, TAHUN_ANALISIS, 0.1, PROVINSI_PATAH_SERI)
tren = panel[panel.provinsi.isin(d.index)].groupby("tahun")[["tpt", "informal", "neet", "miskin"]].median()

# ---------------- Sidebar ----------------
st.sidebar.title("📡 RADAR Pemuda")
st.sidebar.caption("Bonus atau Beban? Paradoks Pengangguran Muda di 38 Provinsi Indonesia")
HAL = ["Ringkasan", "Tren & Paradoks", "Kuadran TPT vs NEET", "Peta & Indeks Kerentanan",
       "Kelompok Provinsi", "Simulator NEET", "Studi Lokal: Sumatera Utara", "Insight & Rekomendasi",
       "Data & Metodologi"]
halaman = st.sidebar.radio("Halaman", HAL)
kelompok_pilih = st.sidebar.multiselect("Filter kelompok provinsi", URUT_KLASTER, default=URUT_KLASTER)
sorot = st.sidebar.multiselect("Sorot provinsi", sorted(d.index), default=["Sumatera Utara"])
st.sidebar.caption(f"Tahun analisis: {TAHUN_ANALISIS} (terbaru yang lengkap). Sumber: BPS.")
dv = d[d["kelompok"].isin(kelompok_pilih)]
if dv.empty:
    st.warning("Pilih minimal satu kelompok provinsi di sidebar.")
    st.stop()


def tabel_lihat(df, cols):
    with st.expander("Lihat tabel data"):
        st.dataframe(df[cols].round(2), width="stretch")


# ---------------- Halaman ----------------
if halaman == "Ringkasan":
    st.title("Bonus atau Beban?")
    st.markdown("##### Membaiknya angka pengangguran belum tentu dirasakan anak muda. "
                "RADAR Pemuda membaca 38 provinsi lewat NEET, TPT, pekerja informal, dan kemiskinan.")
    c = st.columns(4)
    c[0].metric("Median NEET 15–24", f"{FMT(MED_NEET)}%",
                f"{FMT(tren.loc[TAHUN_ANALISIS,'neet']-tren.loc[2019,'neet'])} poin sejak 2019", delta_color="inverse")
    c[1].metric("Median TPT", f"{FMT(MED_TPT)}%",
                f"{FMT(tren.loc[TAHUN_ANALISIS,'tpt']-tren.loc[2019,'tpt'])} poin sejak 2019", delta_color="inverse")
    c[2].metric("Median pekerja informal", f"{FMT(tren.loc[TAHUN_ANALISIS,'informal'])}%",
                f"+{FMT(tren.loc[TAHUN_ANALISIS,'informal']-tren.loc[2019,'informal'])} poin sejak 2019", delta_color="inverse")
    c[3].metric("Provinsi 'paradoks' 2019–2025", f"{int(jp.paradoks.sum())} dari {len(jp)}")
    st.divider()
    a, b = st.columns([3, 2])
    with a:
        st.subheader("Indeks Kerentanan Pemuda per provinsi")
        top = dv.sort_values("ikp").reset_index()
        fig = px.bar(top, x="ikp", y="provinsi", orientation="h", color="kelompok",
                     color_discrete_map=WARNA_KLASTER, height=max(350, 22 * len(top)),
                     labels={"ikp": "Indeks (0–100, makin tinggi makin rentan)", "provinsi": "", "kelompok": ""},
                     hover_data={"neet": ":.2f", "tpt": ":.2f", "informal": ":.2f", "miskin": ":.2f"})
        fig.update_layout(**{**LAYOUT, "margin": dict(l=10, r=10, t=90, b=10)}, bargap=0.25,
                          legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0, font=dict(size=11)))
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(fig, width="stretch")
    with b:
        st.subheader("Tiga temuan utama")
        st.info(f"**Pengangguran turun, pekerjaan informal naik.** Median TPT provinsi turun dari "
                f"{FMT(tren.loc[2019,'tpt'])}% (2019) ke {FMT(tren.loc[TAHUN_ANALISIS,'tpt'])}% ({TAHUN_ANALISIS}), "
                f"tetapi median porsi pekerja informal naik dari {FMT(tren.loc[2019,'informal'])}% ke "
                f"{FMT(tren.loc[TAHUN_ANALISIS,'informal'])}%.")
        n_ts = int((d.kuadran == "Pengangguran tersembunyi").sum())
        st.info(f"**TPT tidak menangkap NEET.** {n_ts} provinsi punya TPT di bawah median tetapi NEET di atas median "
                f"(pengangguran tersembunyi). Korelasi NEET dengan porsi informal hanya {FMT(d['neet'].corr(d['informal']))}.")
        st.info(f"**Potensi terpusat.** Jika NEET provinsi turun ke median ({FMT(MED_NEET)}%), sekitar "
                f"{FMT(sim.potensi_pemuda.sum(),0)} pemuda berpotensi keluar dari NEET; "
                f"{FMT(sim.loc['Jawa Barat','potensi_pemuda']/sim.potensi_pemuda.sum()*100,1)}% di antaranya ada di Jawa Barat.")
    tabel_lihat(dv.sort_values("peringkat"), ["peringkat", "ikp", "kelompok", "neet", "tpt", "informal", "miskin"])

elif halaman == "Tren & Paradoks":
    st.title("Tren & provinsi paradoks")
    ind = st.selectbox("Indikator", ["tpt", "informal", "neet", "miskin"], format_func=lambda k: INDIKATOR[k]["label"])
    t = panel[panel.provinsi.isin(dv.index)]
    nas = t.groupby("tahun")[ind].median().dropna().reset_index()
    fig = go.Figure(go.Scatter(x=nas.tahun, y=nas[ind], mode="lines+markers", name="Median provinsi",
                               line=dict(width=2, color="#191919"), marker=dict(size=8)))
    for i, p in enumerate(sorot):
        s = t[t.provinsi == p].dropna(subset=[ind])
        fig.add_scatter(x=s.tahun, y=s[ind], mode="lines+markers", name=p, line=dict(width=2),
                        marker=dict(size=8), marker_color=["#257de0", "#f47230", "#00b894"][i % 3])
    fig.update_layout(**LAYOUT, yaxis_title=INDIKATOR[ind]["label"], xaxis_title="", hovermode="x unified", height=420)
    st.plotly_chart(fig, width="stretch")
    st.caption("Papua dan Papua Barat sebelum 2024 masih mencakup wilayah provinsi hasil pemekaran.")
    st.subheader("Provinsi paradoks: TPT turun, tetapi NEET atau pekerja informal naik")
    c1, c2 = st.columns(2)
    periode = c1.radio("Periode", ["2019 → 2025 (jangka panjang)", "2024 → 2025 (jangka pendek)"], horizontal=True)
    ambang = c2.slider("Ambang perubahan minimal (poin)", 0.0, 1.0, 0.1, 0.05)
    awal = 2019 if periode.startswith("2019") else 2024
    px_ = an.paradoks(panel, awal, TAHUN_ANALISIS, ambang, PROVINSI_PATAH_SERI if awal == 2019 else None)
    px_ = px_[px_.index.isin(dv.index)]
    st.markdown(f"**{int(px_.paradoks.sum())} dari {len(px_)} provinsi** memenuhi definisi paradoks.")
    tampil = px_[px_.paradoks].sort_values("d_informal", ascending=False).reset_index()
    if not tampil.empty:
        m = tampil.melt(id_vars="provinsi", value_vars=["d_tpt", "d_neet", "d_informal"], var_name="indikator", value_name="perubahan")
        m["indikator"] = m["indikator"].map({"d_tpt": "TPT", "d_neet": "NEET", "d_informal": "Informal"})
        fig = px.bar(m, x="perubahan", y="provinsi", color="indikator", barmode="group", orientation="h",
                     color_discrete_map={"TPT": "#257de0", "NEET": "#f47230", "Informal": "#00b894"},
                     labels={"perubahan": "Perubahan (poin persen)", "provinsi": "", "indikator": ""},
                     height=max(300, 60 * len(tampil)))
        fig.add_vline(x=0, line_color="#666")
        fig.update_layout(**LAYOUT, legend=dict(orientation="h", y=1.05))
        st.plotly_chart(fig, width="stretch")
    tabel_lihat(px_.sort_values("paradoks", ascending=False), ["d_tpt", "d_neet", "d_informal", "paradoks"])

elif halaman == "Kuadran TPT vs NEET":
    st.title(f"Kuadran TPT vs NEET, {TAHUN_ANALISIS}")
    st.markdown(f"Garis putus-putus = median provinsi (TPT {FMT(MED_TPT)}%, NEET {FMT(MED_NEET)}%). "
                "**Kiri atas** = TPT rendah tetapi NEET tinggi: pengangguran tersembunyi.")
    x = dv.reset_index()
    x["label"] = x.apply(lambda r: r.provinsi if (r.kuadran == "Pengangguran tersembunyi" or r.neet >= 25
                                                  or r.neet <= 12) else "", axis=1)
    fig = px.scatter(x, x="tpt", y="neet", color="kuadran", symbol="kuadran", hover_name="provinsi",
                     text="label", color_discrete_map=WARNA_KUADRAN, symbol_map=SIMBOL_KUADRAN,
                     labels={"tpt": "TPT (%)", "neet": "NEET 15–24 (%)", "kuadran": ""}, height=640,
                     hover_data={"informal": ":.2f", "miskin": ":.2f", "kuadran": False, "label": False})
    fig.update_traces(textposition="top center", textfont_size=10, marker=dict(size=11, line=dict(width=2, color="white")))
    fig.add_vline(x=MED_TPT, line_dash="dash", line_color="#999")
    fig.add_hline(y=MED_NEET, line_dash="dash", line_color="#999")
    for p in sorot:
        if p in dv.index:
            fig.add_annotation(x=dv.loc[p, "tpt"], y=dv.loc[p, "neet"], text=f"<b>{p}</b>", showarrow=True, arrowhead=2, ay=-40)
    fig.update_layout(**LAYOUT, legend=dict(orientation="h", y=1.04))
    st.plotly_chart(fig, width="stretch")
    st.caption("Label hanya untuk provinsi kunci; arahkan kursor ke titik untuk melihat provinsi lain.")
    c = st.columns(4)
    for i, q in enumerate(["Pengangguran tersembunyi", "Rentan ganda", "Pengangguran terbuka", "Relatif aman"]):
        anggota = dv.index[dv.kuadran == q].tolist()
        c[i].markdown(f"**{q}** ({len(anggota)})")
        c[i].caption(", ".join(anggota) or "-")

elif halaman == "Peta & Indeks Kerentanan":
    st.title("Peta & Indeks Kerentanan Pemuda (IKP)")
    st.markdown("IKP = rata-rata skor min-max dari NEET, TPT, porsi informal, dan kemiskinan (0–100; makin tinggi makin rentan). "
                "Titik = ibu kota provinsi, ukuran = jumlah penduduk 15–24.")
    g = dv.reset_index()
    g["lat"] = g.provinsi.map(lambda p: IBU_KOTA[p][0])
    g["lon"] = g.provinsi.map(lambda p: IBU_KOTA[p][1])
    fig = px.scatter_geo(g, lat="lat", lon="lon", color="ikp", size="pend_15_24", hover_name="provinsi",
                         color_continuous_scale=["#cfe3fa", "#257de0", "#0b3d7a"], size_max=40,
                         hover_data={"ikp": ":.1f", "peringkat": True, "kelompok": True, "lat": False, "lon": False,
                                     "pend_15_24": ":,.0f"},
                         labels={"ikp": "IKP", "pend_15_24": "Penduduk 15–24"})
    fig.update_geos(fitbounds="locations", showcountries=True, countrycolor="#ccc", showland=True,
                    landcolor="#f4f4f4", showocean=True, oceancolor="#ffffff", projection_type="mercator")
    fig.update_traces(marker=dict(line=dict(width=1, color="white")))
    fig.update_layout(**LAYOUT, height=480)
    st.plotly_chart(fig, width="stretch")
    a, b = st.columns(2)
    with a:
        st.subheader("10 provinsi paling rentan")
        st.dataframe(dv.sort_values("ikp", ascending=False).head(10)[["peringkat", "ikp", "neet", "tpt", "informal", "miskin"]].round(1),
                     width="stretch")
    with b:
        st.subheader("Uji sensitivitas bobot")
        st.caption("Bobot keempat indikator diacak 500 kali. Rentang peringkat sempit = posisi provinsi kuat.")
        sens = an.uji_sensitivitas(d, 500).join(d["peringkat"]).sort_values("peringkat").head(10)
        st.dataframe(sens, width="stretch")

elif halaman == "Kelompok Provinsi":
    st.title("Tiga kelompok provinsi (K-Means, k = 3)")
    st.markdown("Pengelompokan memakai NEET, TPT, porsi informal, dan kemiskinan yang distandarkan.")
    pr = profil.reset_index().rename(columns={"klaster": "kelompok"})
    m = pr.melt(id_vars="kelompok", value_vars=FITUR_KLASTER, var_name="indikator", value_name="rata")
    m["indikator"] = m["indikator"].map(lambda k: INDIKATOR[k]["label"])
    fig = px.bar(m, x="indikator", y="rata", color="kelompok", barmode="group", color_discrete_map=WARNA_KLASTER,
                 labels={"rata": "Rata-rata kelompok", "indikator": "", "kelompok": ""}, height=420, text_auto=".1f")
    fig.update_layout(**LAYOUT, legend=dict(orientation="h", y=1.08))
    st.plotly_chart(fig, width="stretch")
    rekom = {
        "Rentan Ganda (NEET & TPT tinggi)": "Perluas transisi sekolah-ke-kerja: magang, link-and-match SMK/vokasi dengan industri, dan bursa kerja muda. Prioritas volume: Jawa Barat dan Banten.",
        "Rentan Tersembunyi (TPT rendah, informal & miskin tinggi)": "Jangan hanya memantau TPT. Jadikan NEET dan porsi informal sebagai indikator kinerja daerah; dorong pelatihan keterampilan, formalisasi usaha mikro, dan perlindungan sosial pekerja informal.",
        "Relatif Tangguh": "Pertahankan capaian, tetapi awasi kualitas kerja: beberapa provinsi di kelompok ini tetap mencatat kenaikan porsi informal sejak 2019.",
    }
    for k in URUT_KLASTER:
        if k not in kelompok_pilih:
            continue
        ang = d.index[d.kelompok == k].tolist()
        with st.container(border=True):
            st.markdown(f"<span style='color:{WARNA_KLASTER[k]}'>●</span> **{k}** — {len(ang)} provinsi", unsafe_allow_html=True)
            st.caption(", ".join(ang))
            st.markdown(f"Rekomendasi: {rekom[k]}")
    st.caption("Hasil K-Means stabil antar-inisialisasi, tetapi kesesuaian dengan metode Ward hanya sedang (ARI 0,42), "
               "sehingga kelompok dibaca sebagai profil umum.")

elif halaman == "Simulator NEET":
    st.title("Simulator penurunan NEET")
    st.markdown("Berapa pemuda 15–24 tahun yang berpotensi keluar dari NEET jika NEET setiap provinsi di atas target turun tepat ke target?")
    pilihan = st.radio("Target", ["Median nasional", "Kuartil bawah", "Atur sendiri"], horizontal=True)
    if pilihan == "Median nasional":
        target = float(d.neet.median())
    elif pilihan == "Kuartil bawah":
        target = float(d.neet.quantile(0.25))
    else:
        target = st.slider("Target NEET (%)", float(d.neet.min()), float(d.neet.max()), float(d.neet.median()), 0.1)
    s = an.simulasi_neet(dv, target)
    s = s[s.potensi_pemuda > 0]
    c = st.columns(3)
    c[0].metric("Target NEET", f"{FMT(target)}%")
    c[1].metric("Potensi pemuda keluar dari NEET", FMT(s.potensi_pemuda.sum(), 0))
    c[2].metric("Provinsi di atas target", len(s))
    if not s.empty:
        fig = px.bar(s.reset_index().sort_values("potensi_pemuda"), x="potensi_pemuda", y="provinsi", orientation="h",
                     labels={"potensi_pemuda": "Potensi pemuda (orang)", "provinsi": ""},
                     height=max(300, 24 * len(s)), color_discrete_sequence=["#257de0"],
                     hover_data={"neet": ":.2f", "selisih_pp": ":.2f", "pend_15_24": ":,.0f"})
        fig.update_layout(**LAYOUT)
        st.plotly_chart(fig, width="stretch")
    st.caption(f"Skenario, bukan prediksi. Penduduk 15–24 tahun {TAHUN_ANALISIS}: proyeksi penduduk BPS.")

elif halaman == "Studi Lokal: Sumatera Utara":
    st.title("Studi lokal: Sumatera Utara")
    su = d.loc["Sumatera Utara"]
    c = st.columns(4)
    c[0].metric("NEET 15–24", f"{FMT(su.neet)}%", f"{FMT(su.neet-MED_NEET)} vs median", delta_color="inverse")
    c[1].metric("TPT", f"{FMT(su.tpt)}%", f"{FMT(su.tpt-MED_TPT)} vs median", delta_color="inverse")
    c[2].metric("Peringkat IKP", f"{int(su.peringkat)} dari 38")
    c[3].metric("Penduduk 15–24", FMT(su.pend_15_24, 0))
    st.markdown(f"Sumatera Utara berada di kuadran **{su.kuadran}** dan kelompok **{su.kelompok}**.")
    st.subheader(f"TPT kabupaten/kota, {TAHUN_ANALISIS}")
    s = sumut.sort_values("tpt").copy()
    s["kawasan"] = s.kabkota.map(lambda k: "Kawasan Danau Toba" if k in
                                 ["Toba Samosir / Toba", "Samosir", "Humbang Hasundutan", "Tapanuli Utara", "Simalungun", "Karo", "Dairi"]
                                 else ("Kota" if k.startswith("Kota") else "Kabupaten lain"))
    fig = px.bar(s, x="tpt", y="kabkota", orientation="h", color="kawasan",
                 color_discrete_map={"Kawasan Danau Toba": "#00b894", "Kota": "#f47230", "Kabupaten lain": "#257de0"},
                 labels={"tpt": "TPT (%)", "kabkota": "", "kawasan": ""}, height=820,
                 hover_data={"tpt_laki": ":.2f", "tpt_perempuan": ":.2f", "pend_15_24": ":,.0f"})
    fig.add_vline(x=su.tpt, line_dash="dash", line_color="#191919", annotation_text=f"Rata-rata Sumut {FMT(su.tpt)}%",
                  annotation_position="top right", layer="above")
    fig.update_yaxes(categoryorder="total ascending")
    fig.update_layout(**{**LAYOUT, "margin": dict(l=10, r=10, t=70, b=10)},
                      legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0))
    st.plotly_chart(fig, width="stretch")
    st.info("TPT tertinggi ada di Kota Medan, Pematangsiantar, Deli Serdang, Tapanuli Tengah, dan Mandailing Natal (di atas 7%), "
            "sedangkan kawasan Danau Toba (Toba, Samosir, Humbang Hasundutan, Tapanuli Utara) sekitar 1% atau kurang. "
            "BPS belum menerbitkan NEET dan porsi informal tingkat kab/kota, jadi TPT rendah belum tentu berarti kondisi kerja pemuda baik.")
    tabel_lihat(sumut.set_index("kabkota"), ["tpt", "tpt_laki", "tpt_perempuan", "pend_15_24"])

elif halaman == "Insight & Rekomendasi":
    st.title("Insight & rekomendasi")
    st.markdown(open("INSIGHT_REKOMENDASI.md", encoding="utf-8").read().split("\n", 2)[2])

else:
    st.title("Data & metodologi")
    st.markdown(open("SUMBER_DATA.md", encoding="utf-8").read())
    st.markdown("""### Metode
1. **Tren** median provinsi 2019–2025.
2. **Provinsi paradoks:** TPT turun ≥ ambang, dan NEET atau porsi informal naik ≥ ambang (default 0,1 poin).
3. **Kuadran** TPT vs NEET dengan garis median provinsi.
4. **Indeks Kerentanan Pemuda:** normalisasi min-max NEET, TPT, informal, kemiskinan; bobot sama; uji sensitivitas 500 bobot acak. Upah tidak dimasukkan karena belum disesuaikan harga antarprovinsi.
5. **K-Means** (k = 3, data distandarkan, 200 inisialisasi) untuk mengelompokkan provinsi.
6. **Simulator:** (NEET − target) × penduduk 15–24 untuk provinsi di atas target.

### Keterbatasan
- NEET 2026 belum terbit; NEET dan informal tingkat kab/kota belum tersedia.
- Indeks bersifat relatif antarprovinsi (bukan ukuran absolut).
- Analisis bersifat deskriptif; tidak menyimpulkan sebab-akibat.""")
    st.download_button("Unduh panel provinsi (CSV)", panel.to_csv(index=False), "panel_provinsi.csv")
    st.dataframe(panel, width="stretch")
