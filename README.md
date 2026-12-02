# JogoGawe

Prototipe chatbot warga dan dashboard petugas untuk Disperinaker Kota Surabaya, wilayah pilot Kecamatan Tambaksari (RW 01–03). Dibuat dengan Python dan Streamlit, tanpa API atau database eksternal. Semua data adalah data simulasi.

## Halaman

**Beranda** menjelaskan JogoGawe dan latar belakangnya, dengan tautan ke dua halaman lain.

**Chatbot warga** meniru alur chatbot WhatsApp berbasis aturan (rule-based). Ada empat menu:

1. Info pelatihan – pelatihan vokasi per bidang, dengan durasi, biaya, dan kuota.
2. Lowongan kerja formal – disaring menurut bidang dan pendidikan terakhir (SD sampai S1).
3. Simulasi iuran BPJS Ketenagakerjaan (BPU) – perkiraan iuran JKK + JKM. Kalau warga setuju, nama dan nomor HP dicatat dalam bentuk tersamar sebagai rujukan, lalu warga diarahkan ke kanal resmi BPJS. JogoGawe tidak mendaftarkan warga ke BPJS.
4. Bantuan agen RW – mencatat permintaan pendampingan ke tabel terpisah.

Tombol **Putar skenario Pak Budi** menjalankan contoh lengkap menu 3: tukang parkir di RW 01 dengan penghasilan Rp 1.800.000.

**Dashboard petugas** terkunci sampai login. Isinya:

- tiga indikator yang dihitung terpisah: peserta pelatihan, penempatan kerja formal, dan pekerja yang tercatat punya jaminan sosial;
- konversi pelatihan → penempatan dan simulasi iuran → rujukan BPJS pada bulan terakhir;
- tren bulanan, sebaran per RW, dan jumlah pemakaian tiap menu chatbot;
- tabel rujukan BPJS dan permintaan agen RW (nama dan HP disamarkan), dengan filter dan unduh CSV;
- impor katalog pelatihan/lowongan dari CSV atau XLSX (khusus admin).

Ada dua peran: **Petugas** (lihat dashboard, unduh laporan) dan **Admin** (ditambah impor katalog).

## Menjalankan

Butuh Python 3.10–3.13.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Buka http://localhost:8501.

### Akun petugas

Akun tidak ditulis di kode. Kata sandi disimpan sebagai hash PBKDF2 di `.streamlit/secrets.toml`, yang tidak ikut git.

```bash
cp .streamlit/secrets.example.toml .streamlit/secrets.toml
python scripts/hash_password.py     # tempel hasilnya ke password_hash tiap akun
```

Kalau dideploy ke Streamlit Community Cloud, isi yang sama ditempel di menu *Settings → Secrets*. Setelah lima kali salah kata sandi, form login terkunci 60 detik.

File CSV di `data/` dibuat otomatis saat aplikasi pertama kali jalan (seed 42) dan bertambah setiap kali chatbot mencatat rujukan. Untuk kembali ke data awal, hapus folder `data/` lalu jalankan ulang.

## Struktur

```
app.py                     navigasi tiga halaman (st.navigation)
scripts/hash_password.py   membuat hash kata sandi untuk secrets.toml
styles.css                 gaya bingkai chat, gelembung pesan, dan kartu indikator
.streamlit/config.toml     warna, font, dan palet grafik
assets/logo.svg
utils/
  constants.py             tarif simulasi iuran BPU, wilayah pilot
  data_generator.py        data dummy; katalog publik dan data pribadi disimpan di file terpisah
  chatbot_engine.py        state machine chatbot dan skenario Pak Budi
  auth.py                  login: baca akun dari st.secrets, cek hash kata sandi
  ui_components.py         potongan HTML untuk chat dan kartu indikator
views/
  landing_view.py
  chatbot_view.py
  dashboard_view.py
  login_view.py
stitch_jogogawe_chatbot_interface/   mockup HTML awal (referensi desain)
```

## Batasan prototipe

- Batas percobaan login berlaku per sesi browser, belum per akun atau per alamat IP. Belum ada sesi berbatas waktu.
- TLS bergantung pada tempat deploy (Streamlit Community Cloud sudah memakai HTTPS); aplikasi lokal berjalan di HTTP.
- Tarif iuran BPU di `utils/constants.py` hanya untuk simulasi dan perlu dicocokkan dengan ketentuan BPJS Ketenagakerjaan yang berlaku.
- Chatbot hanya memahami pilihan menu dan kata kunci sederhana, belum memakai NLP.
