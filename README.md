# RADAR Pemuda — Tim CIPELIPAMPAM (Institut Teknologi Del)

**Bonus atau Beban? Paradoks Pengangguran Muda di 38 Provinsi Indonesia**
AI & Coding Dashboard Challenge, Festival & Expo Sains Data Nasional 2026 — Subtema Sosial dan Kependudukan

## Menjalankan di laptop
```bash
pip install -r requirements.txt
streamlit run app.py
```
`python -m src.clean` hanya perlu dijalankan lagi jika file di `data/raw/` diubah.

## Struktur
```
app.py                         dashboard Streamlit (9 halaman)
INSIGHT_REKOMENDASI.md         6 insight + 5 rekomendasi (ditampilkan juga di dashboard)
SUMBER_DATA.md                 daftar tabel BPS, URL, periode
notebooks/analisis_radar_pemuda.ipynb   notebook analisis lengkap (sudah dijalankan)
data/raw/                      tabel BPS mentah (CSV)
data/processed/panel_provinsi.csv       panel 38 provinsi x 2019–2026
src/config.py                  provinsi, indikator, tahun analisis
src/clean.py                   raw -> panel
src/analysis.py                indeks, kuadran, paradoks, K-Means, simulator
src/geo.py                     koordinat ibu kota provinsi (peta titik)
.streamlit/config.toml         tema dashboard
tests/uji_pipeline.py          uji kode (data acak sementara, bukan data karya)
```

## Deploy ke Streamlit Community Cloud (gratis, link publik)
1. Buat repo GitHub **publik** (mis. `radar-pemuda`), unggah seluruh isi folder ini (termasuk `data/` dan `.streamlit/`).
2. Buka https://share.streamlit.io → login dengan GitHub → **Create app** → pilih repo, branch `main`, file `app.py`.
3. (Opsional) atur subdomain, mis. `radar-pemuda-cipelipampam.streamlit.app`.
4. Setelah aktif, buka link di jendela penyamaran (incognito) untuk memastikan juri bisa membuka tanpa login.
5. Cek halaman **Peta & Indeks Kerentanan**: peta titik memuat basemap dari internet.

## Roadmap (deadline 16 Des 2026, 23.59 WIB)
| Langkah | Status | Keluaran |
|---|---|---|
| 1. Data | ✅ selesai | 6 tabel BPS + TPT & penduduk kab/kota Sumut |
| 2. Analisis | ✅ selesai | notebook, INSIGHT_REKOMENDASI.md |
| 3. Dashboard | ✅ selesai (tinggal deploy) | app.py 9 halaman |
| 4. Ringkasan PDF | berikutnya | RINGKASAN_CIPELIPAMPAM_ITDel.pdf (maks 3 hlm, TNR 12, spasi 1,5, + AI disclosure) |
| 5. Video & berkas | berikutnya | video demo, DASHBOARD_...pdf, ORISINALITAS_...pdf, repo publik |
| 6. Submit | 16 Des siang | cek checklist Lampiran 3 guidebook |
