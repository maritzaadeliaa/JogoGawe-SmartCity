"""Konstanta JogoGawe: tarif simulasi iuran BPU dan wilayah pilot.

Akun login tidak disimpan di kode; lihat utils/auth.py dan .streamlit/secrets.toml.
"""

# Tarif iuran BPJS Ketenagakerjaan untuk pekerja Bukan Penerima Upah (BPU).
# Angka di bawah hanya untuk simulasi. Cocokkan dengan ketentuan BPJS
# Ketenagakerjaan yang berlaku sebelum dipakai di luar demo.
BPJS_BPU_JKK_RATE = 0.01              # JKK 1% dari penghasilan yang dilaporkan
BPJS_BPU_JKM_NOMINAL = 6_800          # JKM nominal tetap per bulan
BPJS_BPU_JHT_RATE = 0.02              # JHT 2% (opsional, belum dipakai di simulasi)
BPJS_BPU_MIN_DASAR_UPAH = 1_000_000
BPJS_BPU_MAX_DASAR_UPAH = 20_700_000
BPJS_DISCLAIMER = "Estimasi, bukan perhitungan resmi BPJS Ketenagakerjaan."

# Pendaftaran resmi tetap lewat kanal BPJS; JogoGawe hanya mencatat rujukan.
BPJS_OFFICIAL_CHANNELS = [
    "Aplikasi Jamsostek Mobile (JMO)",
    "bpjsketenagakerjaan.go.id",
    "Kantor Cabang BPJS Ketenagakerjaan Surabaya atau agen Perisai terdekat",
]

PILOT_KECAMATAN = "Kecamatan Tambaksari"
PILOT_RWS = ["RW 01", "RW 02", "RW 03"]

PENDIDIKAN_LEVELS = ["SD", "SMP", "SMA", "D3", "S1"]
