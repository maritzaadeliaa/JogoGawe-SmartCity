"""Generator dan pengelola data dummy lokal (terpisah antara data publik dan pribadi)."""

from __future__ import annotations

import os
import random
from datetime import datetime
from pathlib import Path

import pandas as pd

from utils.constants import (
    BPJS_BPU_JKK_RATE,
    BPJS_BPU_JKM_NOMINAL,
    BPJS_BPU_MAX_DASAR_UPAH,
    BPJS_BPU_MIN_DASAR_UPAH,
    PILOT_RWS,
)

SEED = 42
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Data PUBLIK (katalog dan statistik agregat)
PELATIHAN_CSV = DATA_DIR / "katalog_pelatihan.csv"
LOWONGAN_CSV = DATA_DIR / "katalog_lowongan.csv"
STATISTIK_CSV = DATA_DIR / "statistik_bulanan.csv"
RW_STATISTIK_CSV = DATA_DIR / "statistik_rw.csv"
INTERAKSI_MENU_CSV = DATA_DIR / "interaksi_menu.csv"

# Data PRIBADI (terpisah dari katalog publik, disimpan dengan masking)
RUJUKAN_CSV = DATA_DIR / "rujukan_bpjs.csv"
PENDAMPINGAN_CSV = DATA_DIR / "permintaan_pendampingan.csv"


def mask_name(nama: str) -> str:
    """Samarkan nama warga untuk privasi, misal 'Budi Santoso' -> 'Budi S***'."""
    parts = str(nama).strip().split()
    if not parts:
        return "Warga ***"
    if len(parts) == 1:
        head = parts[0][:3]
        return f"{head}***"
    return f"{parts[0]} {parts[1][0]}***"


def mask_phone(hp: str) -> str:
    """Samarkan nomor HP, misal '08123456789' -> '0812****789'."""
    digits = "".join(ch for ch in str(hp) if ch.isdigit())
    if len(digits) < 7:
        return "08** **** ***"
    return f"{digits[:4]}****{digits[-3:]}"


def hitung_estimasi_iuran_bpu(penghasilan: int) -> dict[str, int]:
    """Hitung estimasi iuran BPJS BPU (JKK + JKM) berdasarkan konstanta simulasi."""
    dasar = max(BPJS_BPU_MIN_DASAR_UPAH, min(int(penghasilan), BPJS_BPU_MAX_DASAR_UPAH))
    jkk = int(round(dasar * BPJS_BPU_JKK_RATE / 100.0) * 100)
    jkm = int(BPJS_BPU_JKM_NOMINAL)
    total = jkk + jkm
    return {"dasar_upah": dasar, "jkk": jkk, "jkm": jkm, "total": total}


def _generate_pelatihan() -> pd.DataFrame:
    """Buat 8 data dummy katalog pelatihan vokasi."""
    rows = [
        {"id": "PLT-01", "nama": "Barista & Pengelolaan Kafe", "bidang": "Kuliner & F&B", "durasi": "14 hari", "biaya": "Gratis", "kuota": 12, "lokasi": "BLK Wonojati Surabaya"},
        {"id": "PLT-02", "nama": "Tata Boga & Katering UMKM", "bidang": "Kuliner & F&B", "durasi": "20 hari", "biaya": "Gratis", "kuota": 15, "lokasi": "Sentra Kuliner Tambaksari"},
        {"id": "PLT-03", "nama": "Teknisi Servis AC & Pendingin", "bidang": "Teknik & Servis", "durasi": "21 hari", "biaya": "Gratis", "kuota": 8, "lokasi": "BLK Surabaya Timur"},
        {"id": "PLT-04", "nama": "Servis Sepeda Motor Injeksi", "bidang": "Teknik & Servis", "durasi": "25 hari", "biaya": "Gratis", "kuota": 10, "lokasi": "Balai Latihan Kerja Surabaya"},
        {"id": "PLT-05", "nama": "Menjahit Busana & Konveksi", "bidang": "Tata Busana", "durasi": "30 hari", "biaya": "Gratis", "kuota": 15, "lokasi": "UPTD Pelatihan Surabaya"},
        {"id": "PLT-06", "nama": "Desain Pola & Bordir Digital", "bidang": "Tata Busana", "durasi": "14 hari", "biaya": "Berbayar (Rp 150.000)", "kuota": 10, "lokasi": "Balai RW 02 Tambaksari"},
        {"id": "PLT-07", "nama": "Admin Perkantoran & Excel", "bidang": "Digital & Administrasi", "durasi": "14 hari", "biaya": "Gratis", "kuota": 20, "lokasi": "Disperinaker Hub Surabaya"},
        {"id": "PLT-08", "nama": "Pemasaran Digital UMKM", "bidang": "Digital & Administrasi", "durasi": "10 hari", "biaya": "Gratis", "kuota": 18, "lokasi": "Siola Coworking Space"},
    ]
    return pd.DataFrame(rows)


def _generate_lowongan() -> pd.DataFrame:
    """Buat 12 data dummy lowongan kerja formal."""
    rows = [
        {"id": "LWG-01", "posisi": "Operator Gudang & Logistik", "perusahaan": "PT Sinar Logistik Jaya", "bidang": "Logistik & Transportasi", "pendidikan_min": "SMP", "lokasi": "Margomulyo, Surabaya", "gaji": "Rp 4.725.000", "status": "Formal (PKWT)"},
        {"id": "LWG-02", "posisi": "Pengemudi Armada Box", "perusahaan": "PT Trans Timur Nusantara", "bidang": "Logistik & Transportasi", "pendidikan_min": "SMA", "lokasi": "Rungkut, Surabaya", "gaji": "Rp 4.850.000", "status": "Formal (PKWT)"},
        {"id": "LWG-03", "posisi": "Petugas Kebersihan & Taman", "perusahaan": "PT Karya Bersih Mandiri", "bidang": "Layanan & Operasional", "pendidikan_min": "SD", "lokasi": "Tambaksari, Surabaya", "gaji": "Rp 4.725.000", "status": "Formal (PKWT)"},
        {"id": "LWG-04", "posisi": "Helper Produksi Kemasan", "perusahaan": "PT Pangan Sejahtera", "bidang": "Manufaktur & Produksi", "pendidikan_min": "SMP", "lokasi": "Karang Pilang, Surabaya", "gaji": "Rp 4.725.000", "status": "Formal (PKWTT)"},
        {"id": "LWG-05", "posisi": "Operator Mesin Jahit", "perusahaan": "PT Busana Indah Surabaya", "bidang": "Manufaktur & Produksi", "pendidikan_min": "SMP", "lokasi": "Tandes, Surabaya", "gaji": "Rp 4.750.000", "status": "Formal (PKWT)"},
        {"id": "LWG-06", "posisi": "Teknisi Maintenance Gedung", "perusahaan": "PT Graha Utama Properti", "bidang": "Teknik & Servis", "pendidikan_min": "SMA", "lokasi": "Gubeng, Surabaya", "gaji": "Rp 5.100.000", "status": "Formal (PKWT)"},
        {"id": "LWG-07", "posisi": "Mekanik Bengkel Resmi", "perusahaan": "PT Mitra Otomotif Jatim", "bidang": "Teknik & Servis", "pendidikan_min": "SMA", "lokasi": "Kenjeran, Surabaya", "gaji": "Rp 4.900.000", "status": "Formal (PKWTT)"},
        {"id": "LWG-08", "posisi": "Kasir & Pramuniaga Toko", "perusahaan": "PT Ritel Surabaya Makmur", "bidang": "Ritel & F&B", "pendidikan_min": "SMA", "lokasi": "Tambaksari, Surabaya", "gaji": "Rp 4.725.000", "status": "Formal (PKWT)"},
        {"id": "LWG-09", "posisi": "Barista Gerai Resmi", "perusahaan": "PT Kopi Nusantara Sejahtera", "bidang": "Ritel & F&B", "pendidikan_min": "SMA", "lokasi": "Genteng, Surabaya", "gaji": "Rp 4.800.000", "status": "Formal (PKWT)"},
        {"id": "LWG-10", "posisi": "Staf Administrasi Gudang", "perusahaan": "PT Distribusi Prima", "bidang": "Digital & Administrasi", "pendidikan_min": "D3", "lokasi": "Wonokromo, Surabaya", "gaji": "Rp 5.200.000", "status": "Formal (PKWT)"},
        {"id": "LWG-11", "posisi": "Analis Data Operasional", "perusahaan": "PT Pelabuhan Nusantara Tech", "bidang": "Digital & Administrasi", "pendidikan_min": "S1", "lokasi": "Perak, Surabaya", "gaji": "Rp 6.500.000", "status": "Formal (PKWTT)"},
        {"id": "LWG-12", "posisi": "Supervisor Layanan Pelanggan", "perusahaan": "PT Niaga Surabaya Digital", "bidang": "Digital & Administrasi", "pendidikan_min": "S1", "lokasi": "Tegalsari, Surabaya", "gaji": "Rp 6.200.000", "status": "Formal (PKWTT)"},
    ]
    return pd.DataFrame(rows)


def _generate_statistik_bulanan(rng: random.Random) -> pd.DataFrame:
    """Buat data bulanan 10 bulan (tren naik wajar) untuk 3 indikator terpisah."""
    months = [
        "2026-02", "2026-03", "2026-04", "2026-05", "2026-06",
        "2026-07", "2026-08", "2026-09", "2026-10", "2026-11",
    ]
    month_labels = ["Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov"]

    peserta = 620
    penempatan = 195
    jamsos = 380
    simulasi_bpjs = 510

    rows = []
    for m_iso, m_lbl in zip(months, month_labels):
        rows.append({
            "bulan_kode": m_iso,
            "bulan_label": m_lbl,
            "peserta_pelatihan": peserta,
            "penempatan_formal": penempatan,
            "pekerja_jaminan_sosial": jamsos,
            "simulasi_iuran": simulasi_bpjs,
        })
        peserta += rng.randint(58, 86)
        penempatan += rng.randint(18, 30)
        jamsos += rng.randint(42, 65)
        simulasi_bpjs += rng.randint(50, 75)

    return pd.DataFrame(rows)


def _generate_statistik_rw() -> pd.DataFrame:
    """Buat data sebaran per RW pilot (RW 01, RW 02, RW 03) di Kecamatan Tambaksari."""
    rows = [
        {"rw": "RW 01", "peserta_pelatihan": 462, "penempatan_formal": 156, "pekerja_jaminan_sosial": 318},
        {"rw": "RW 02", "peserta_pelatihan": 438, "penempatan_formal": 141, "pekerja_jaminan_sosial": 294},
        {"rw": "RW 03", "peserta_pelatihan": 384, "penempatan_formal": 121, "pekerja_jaminan_sosial": 253},
    ]
    return pd.DataFrame(rows)


def _generate_interaksi_menu() -> pd.DataFrame:
    """Buat data agregat awal jumlah interaksi chatbot per menu 1-4 (tanpa data pribadi)."""
    rows = [
        {"menu_kode": "1", "menu_nama": "1. Info Pelatihan", "jumlah_interaksi": 542},
        {"menu_kode": "2", "menu_nama": "2. Lowongan Kerja Formal", "jumlah_interaksi": 489},
        {"menu_kode": "3", "menu_nama": "3. Simulasi Iuran BPJS (BPU)", "jumlah_interaksi": 615},
        {"menu_kode": "4", "menu_nama": "4. Bantuan Agen RW", "jumlah_interaksi": 198},
    ]
    return pd.DataFrame(rows)


def _generate_rujukan_bpjs(rng: random.Random) -> pd.DataFrame:
    """Buat 40 data rujukan BPJS fiktif dengan nama dan nomor HP dimasker."""
    first_names = [
        "Budi", "Siti", "Agus", "Dewi", "Slamet", "Rina", "Hendra", "Yuni",
        "Eko", "Sri", "Wahyu", "Lestari", "Dedi", "Ningsih", "Rudi", "Fitri",
        "Tono", "Wati", "Bambang", "Indah",
    ]
    last_names = [
        "Santoso", "Rahayu", "Prasetyo", "Kurnia", "Widodo", "Wulandari",
        "Saputra", "Handayani", "Purnomo", "Utami", "Hidayat", "Susanti",
    ]
    jobs = [
        ("Tukang Parkir", 1800000),
        ("Kurir Paket", 2800000),
        ("Penjahit Rumahan", 2200000),
        ("Ojek Online", 3000000),
        ("Pedagang Kaki Lima", 2500000),
        ("Teknisi AC Lepas", 3200000),
        ("Asisten Rumah Tangga", 1700000),
        ("Buruh Harian Lepas", 2100000),
    ]
    statuses = ["Terdaftar", "Terdaftar", "Proses Verifikasi", "Menunggu Berkas"]
    months = ["2026-08", "2026-09", "2026-10", "2026-11"]

    rows = []
    for idx in range(1, 41):
        nama_asli = f"{rng.choice(first_names)} {rng.choice(last_names)}"
        hp_asli = f"08{rng.choice(['12', '13', '52', '57', '78', '96'])}{rng.randint(1000000, 9999999)}"
        pekerjaan, base_income = rng.choice(jobs)
        income = base_income + rng.choice([-200000, 0, 200000, 400000])
        estimasi = hitung_estimasi_iuran_bpu(income)["total"]
        bulan_kode = rng.choice(months)
        day = rng.randint(1, 28)
        tanggal = f"{bulan_kode}-{day:02d}"
        rows.append({
            "kode_rujukan": f"RJ-2026-{idx:03d}",
            "nama_warga": mask_name(nama_asli),
            "no_hp": mask_phone(hp_asli),
            "rw": rng.choice(PILOT_RWS),
            "jenis_pekerjaan": pekerjaan,
            "estimasi_iuran": estimasi,
            "bulan_kode": bulan_kode,
            "tanggal": tanggal,
            "status": rng.choice(statuses),
        })

    df = pd.DataFrame(rows).sort_values("tanggal", ascending=False).reset_index(drop=True)
    return df


def _generate_pendampingan_awal() -> pd.DataFrame:
    """Buat tabel awal permintaan pendampingan Agen RW (terpisah dari katalog)."""
    rows = [
        {
            "kode_tiket": "AG-2026-001",
            "rw": "RW 01",
            "nama_warga": mask_name("Sutrisno Hadi"),
            "kebutuhan": "Pendampingan aktivasi JMO & BPJS BPU",
            "tanggal": "2026-11-16",
            "status": "Dijadwalkan Agen RW",
        },
        {
            "kode_tiket": "AG-2026-002",
            "rw": "RW 02",
            "nama_warga": mask_name("Mulyani Putri"),
            "kebutuhan": "Konsultasi pendaftaran pelatihan menjahit",
            "tanggal": "2026-11-18",
            "status": "Menunggu Kontak Agen",
        },
    ]
    return pd.DataFrame(rows)


def ensure_data_files(force_reset: bool = False) -> None:
    """Pastikan seluruh file CSV dummy tersedia di folder data/ dengan seed tetap."""
    os.makedirs(DATA_DIR, exist_ok=True)
    rng = random.Random(SEED)

    if force_reset or not PELATIHAN_CSV.exists():
        _generate_pelatihan().to_csv(PELATIHAN_CSV, index=False)
    if force_reset or not LOWONGAN_CSV.exists():
        _generate_lowongan().to_csv(LOWONGAN_CSV, index=False)
    if force_reset or not STATISTIK_CSV.exists():
        _generate_statistik_bulanan(rng).to_csv(STATISTIK_CSV, index=False)
    if force_reset or not RW_STATISTIK_CSV.exists():
        _generate_statistik_rw().to_csv(RW_STATISTIK_CSV, index=False)
    if force_reset or not INTERAKSI_MENU_CSV.exists():
        _generate_interaksi_menu().to_csv(INTERAKSI_MENU_CSV, index=False)
    if force_reset or not RUJUKAN_CSV.exists():
        _generate_rujukan_bpjs(rng).to_csv(RUJUKAN_CSV, index=False)
    if force_reset or not PENDAMPINGAN_CSV.exists():
        _generate_pendampingan_awal().to_csv(PENDAMPINGAN_CSV, index=False)


def load_pelatihan() -> pd.DataFrame:
    ensure_data_files()
    return pd.read_csv(PELATIHAN_CSV)


def load_lowongan() -> pd.DataFrame:
    ensure_data_files()
    return pd.read_csv(LOWONGAN_CSV)


def load_statistik_bulanan() -> pd.DataFrame:
    ensure_data_files()
    return pd.read_csv(STATISTIK_CSV)


def load_statistik_rw() -> pd.DataFrame:
    ensure_data_files()
    return pd.read_csv(RW_STATISTIK_CSV)


def load_interaksi_menu() -> pd.DataFrame:
    ensure_data_files()
    return pd.read_csv(INTERAKSI_MENU_CSV, dtype={"menu_kode": str})


def increment_interaksi_menu(menu_kode: str) -> None:
    """Tambah counter interaksi agregat untuk menu 1-4."""
    df = load_interaksi_menu()
    mask = df["menu_kode"].astype(str) == str(menu_kode)
    if mask.any():
        df.loc[mask, "jumlah_interaksi"] = df.loc[mask, "jumlah_interaksi"].astype(int) + 1
        df.to_csv(INTERAKSI_MENU_CSV, index=False)


def load_rujukan_bpjs() -> pd.DataFrame:
    ensure_data_files()
    return pd.read_csv(RUJUKAN_CSV)


def load_pendampingan() -> pd.DataFrame:
    ensure_data_files()
    return pd.read_csv(PENDAMPINGAN_CSV)


def save_rujukan_bpjs(
    nama: str,
    no_hp: str,
    rw: str,
    jenis_pekerjaan: str,
    estimasi_iuran: int,
) -> str:
    """Simpan pengajuan rujukan BPJS baru ke tabel pribadi dengan data dimasker."""
    df = load_rujukan_bpjs()
    next_num = len(df) + 1
    now = datetime.now()
    kode = f"RJ-{now.year}-{next_num:03d}"
    new_row = {
        "kode_rujukan": kode,
        "nama_warga": mask_name(nama),
        "no_hp": mask_phone(no_hp),
        "rw": rw if rw in PILOT_RWS else PILOT_RWS[0],
        "jenis_pekerjaan": jenis_pekerjaan.strip(),
        "estimasi_iuran": int(estimasi_iuran),
        "bulan_kode": now.strftime("%Y-%m"),
        "tanggal": now.strftime("%Y-%m-%d"),
        "status": "Proses Verifikasi",
    }
    df = pd.concat([pd.DataFrame([new_row]), df], ignore_index=True)
    df.to_csv(RUJUKAN_CSV, index=False)
    return kode


def save_pendampingan_rw(rw: str, nama: str = "Warga Tambaksari", kebutuhan: str = "Pendampingan tatap muka Agen RW") -> str:
    """Simpan permintaan bantuan Agen RW ke tabel pribadi terpisah."""
    df = load_pendampingan()
    next_num = len(df) + 1
    now = datetime.now()
    kode = f"AG-{now.year}-{next_num:03d}"
    new_row = {
        "kode_tiket": kode,
        "rw": rw if rw in PILOT_RWS else PILOT_RWS[0],
        "nama_warga": mask_name(nama),
        "kebutuhan": kebutuhan,
        "tanggal": now.strftime("%Y-%m-%d"),
        "status": "Menunggu Kontak Agen",
    }
    df = pd.concat([pd.DataFrame([new_row]), df], ignore_index=True)
    df.to_csv(PENDAMPINGAN_CSV, index=False)
    return kode
