# Data mentah — yang harus diunduh dari BPS

Simpan setiap tabel sebagai CSV dengan format lebar:
kolom pertama = nama provinsi, kolom berikutnya = tahun (judul kolom hanya angka tahun, mis. 2019, 2020, ...).
Hapus baris judul/catatan kaki dari ekspor BPS. Baris "INDONESIA" boleh dibiarkan (otomatis dibuang).

| File | Isi | Tabel BPS yang dicari (bps.go.id > Tabel Statistik) | Periode |
|---|---|---|---|
| neet.csv | Persentase usia muda 15–24 tahun yang tidak sekolah, bekerja, atau mengikuti pelatihan (NEET) menurut provinsi | "Persentase Usia Muda (15-24 Tahun) yang Sedang Tidak Sekolah, Bekerja atau Mengikuti Pelatihan" | Agustus, 2019–terbaru |
| tpt.csv | Tingkat Pengangguran Terbuka menurut provinsi | "Tingkat Pengangguran Terbuka Menurut Provinsi" | Agustus |
| informal.csv | Persentase pekerja/tenaga kerja informal menurut provinsi | "Proporsi Lapangan Kerja Informal Menurut Provinsi" / "Persentase Tenaga Kerja Informal" | Agustus |
| upah.csv | Rata-rata upah/gaji bersih sebulan buruh menurut provinsi | "Rata-rata Upah/Gaji Bersih Sebulan Buruh/Karyawan/Pegawai Menurut Provinsi" | Agustus |
| miskin.csv | Persentase penduduk miskin menurut provinsi | "Persentase Penduduk Miskin Menurut Provinsi" | Maret (konsisten) |
| penduduk_15_24.csv | Jumlah penduduk usia 15–24 menurut provinsi (jumlahkan 15–19 + 20–24) | "Jumlah Penduduk Menurut Kelompok Umur" per provinsi / proyeksi penduduk | tahunan |
| tpt_muda.csv (opsional) | TPT umur 15–24 menurut provinsi | cek publikasi Keadaan Angkatan Kerja / tabel TPT menurut kelompok umur & provinsi | Agustus |

Catat untuk setiap file: judul tabel persis, URL, tanggal unduh → isi di `SUMBER_DATA.md`.
