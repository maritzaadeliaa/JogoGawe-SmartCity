"""Konstanta aplikasi JogoGawe (simulasi BPJS BPU, akun RBAC, dan wilayah pilot)."""

# ==============================================================================
# KONSTANTA SIMULASI IURAN BPJS KETENAGAKERJAAN (PEKERJA BUKAN PENERIMA UPAH / BPU)
# contoh, sesuaikan dengan ketentuan BPJS Ketenagakerjaan yang berlaku
# ==============================================================================
BPJS_BPU_JKK_RATE = 0.01          # contoh, sesuaikan dengan ketentuan BPJS Ketenagakerjaan yang berlaku (1% JKK)
BPJS_BPU_JKM_NOMINAL = 6800       # contoh, sesuaikan dengan ketentuan BPJS Ketenagakerjaan yang berlaku (Rp 6.800 JKM)
BPJS_BPU_JHT_RATE = 0.02          # contoh, sesuaikan dengan ketentuan BPJS Ketenagakerjaan yang berlaku (2% JHT opsional)
BPJS_BPU_MIN_DASAR_UPAH = 1000000 # contoh, sesuaikan dengan ketentuan BPJS Ketenagakerjaan yang berlaku
BPJS_BPU_MAX_DASAR_UPAH = 20700000 # contoh, sesuaikan dengan ketentuan BPJS Ketenagakerjaan yang berlaku
BPJS_DISCLAIMER = "Estimasi, bukan perhitungan resmi"

# Kanal resmi BPJS Ketenagakerjaan (arahan rujukan, bukan pendaftaran langsung)
BPJS_OFFICIAL_CHANNELS = [
    "Aplikasi Jamsostek Mobile (JMO)",
    "Situs resmi: https://www.bpjsketenagakerjaan.go.id",
    "Kantor Cabang BPJS Ketenagakerjaan Kota Surabaya atau Agen Perisai terdekat",
]

# ==============================================================================
# WILAYAH PILOT & AKUN RBAC DUMMY
# ==============================================================================
PILOT_KECAMATAN = "Kecamatan Tambaksari"
PILOT_RWS = ["RW 01", "RW 02", "RW 03"]

# Akun dummy untuk simulasi RBAC (tanpa database eksternal)
DUMMY_USERS = {
    "petugas": {
        "password": "petugas123",
        "nama": "Rina Wulandari",
        "role": "Petugas",
        "wilayah": "Kec. Tambaksari",
        "can_upload_csv": False,
    },
    "admin": {
        "password": "admin123",
        "nama": "Bambang Pratama",
        "role": "Admin",
        "wilayah": "Disperinaker Surabaya",
        "can_upload_csv": True,
    },
}

PENDIDIKAN_LEVELS = ["SD", "SMP", "SMA", "D3", "S1"]
