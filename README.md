# JogoGawe-SmartCity

Prototype aplikasi **JogoGawe** untuk **Disperinaker Kota Surabaya** (wilayah pilot: Kecamatan Tambaksari — RW 01, RW 02, RW 03) berbasis **Python 3.10+ & Streamlit**, tanpa API eksternal dan tanpa database eksternal.

## Fitur Utama
1. **Simulasi Chatbot (Rule-Based State Machine)**
   - Menu 1: **Info Pelatihan** (berdasarkan bidang minat, menampilkan nama, durasi, biaya, dan kuota).
   - Menu 2: **Lowongan Kerja Formal** (filter bidang & pendidikan SD/SMP/SMA/D3/S1).
   - Menu 3: **Simulasi Iuran BPJS Ketenagakerjaan (BPU)** (menghitung estimasi iuran JKK+JKM dengan disclaimer resmi, meminta persetujuan data pribadi, menyimpan rujukan ter-masking, dan mengarahkan ke kanal resmi BPJS).
   - Menu 4: **Bantuan Agen RW** (mencatat permintaan pendampingan ke tabel terpisah).
   - Tombol demo otomatis: *"Jalankan contoh skenario: Pak Budi, tukang parkir di Tambaksari"*.
2. **Login Petugas (RBAC Sederhana)**
   - `petugas` / `petugas123` — lihat dashboard & unduh laporan bulanan.
   - `admin` / `admin123` — lihat dashboard, unduh laporan, & unggah CSV/XLSX katalog pelatihan/lowongan.
3. **Dashboard Disperinaker**
   - 3 kartu indikator **terpisah**: Peserta Pelatihan, Penempatan Kerja Formal, dan Pekerja Tercatat Memiliki Jaminan Sosial.
   - Konversi sederhana (Pelatihan → Penempatan Kerja, Simulasi Iuran → Rujukan BPJS).
   - Grafik tren 10 bulan & sebaran per RW (RW 01–03).
   - Tabel rujukan BPJS (data pribadi dimasker) dengan filter bulan, RW, dan status + unduh CSV.

## Cara Menjalankan
```bash
cd JogoGawe-SmartCity
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Struktur Proyek
- `app.py` — Entry point Streamlit & navigasi sidebar.
- `styles.css` — CSS custom mengacu pada desain HTML Stitch.
- `utils/constants.py` — Konstanta simulasi iuran BPU, akun dummy, dan wilayah pilot.
- `utils/data_generator.py` — Generator data dummy deterministik (`SEED = 42`) dengan pemisahan data publik & data pribadi.
- `utils/chatbot_engine.py` — Rule-based state machine chatbot & skenario demo Pak Budi.
- `utils/ui_components.py` — Komponen UI HTML/CSS untuk chatbot & dashboard.
- `views/` — Halaman `chatbot_view.py`, `login_view.py`, dan `dashboard_view.py`.
- `data/` — File CSV lokal (dibuat otomatis saat aplikasi dijalankan).
