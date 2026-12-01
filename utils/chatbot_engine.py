"""Mesin chatbot rule-based (state machine) untuk JogoGawe tanpa LLM."""

from __future__ import annotations

import re
from datetime import datetime

from utils.constants import (
    BPJS_DISCLAIMER,
    BPJS_OFFICIAL_CHANNELS,
    PENDIDIKAN_LEVELS,
    PILOT_RWS,
)
from utils.data_generator import (
    hitung_estimasi_iuran_bpu,
    increment_interaksi_menu,
    load_lowongan,
    load_pelatihan,
    mask_name,
    mask_phone,
    save_pendampingan_rw,
    save_rujukan_bpjs,
)

MAIN_MENU_OPTIONS = [
    "1. Info Pelatihan",
    "2. Lowongan Kerja Formal",
    "3. Simulasi Iuran BPJS (BPU)",
    "4. Bantuan Agen RW",
]

MAIN_MENU_TEXT = (
    "Halo! Aku JogoGawe, asisten kerja warga Kecamatan Tambaksari, Surabaya.\n"
    "Silakan pilih layanan di bawah ini (klik tombol atau ketik angka 1-4):"
)


def _now_hhmm() -> str:
    return datetime.now().strftime("%H.%M")


def init_chat_state(session_state: dict) -> None:
    """Inisialisasi state percakapan chatbot pada session_state."""
    if "chat_state" not in session_state:
        session_state["chat_state"] = "MENU"
    if "chat_context" not in session_state:
        session_state["chat_context"] = {}
    if "chat_messages" not in session_state:
        session_state["chat_messages"] = [
            {
                "role": "bot",
                "text": MAIN_MENU_TEXT,
                "time": _now_hhmm(),
                "cards": [],
                "card_type": "",
            }
        ]
    if "chat_quick_replies" not in session_state:
        session_state["chat_quick_replies"] = list(MAIN_MENU_OPTIONS)


def reset_chat_state(session_state: dict) -> None:
    """Reset percakapan kembali ke menu awal."""
    session_state["chat_state"] = "MENU"
    session_state["chat_context"] = {}
    session_state["chat_messages"] = [
        {
            "role": "bot",
            "text": MAIN_MENU_TEXT,
            "time": _now_hhmm(),
            "cards": [],
            "card_type": "",
        }
    ]
    session_state["chat_quick_replies"] = list(MAIN_MENU_OPTIONS)


def _append_msg(
    session_state: dict,
    role: str,
    text: str,
    cards: list[dict] | None = None,
    card_type: str = "",
) -> None:
    session_state["chat_messages"].append(
        {
            "role": role,
            "text": text,
            "time": _now_hhmm(),
            "cards": cards or [],
            "card_type": card_type,
        }
    )


def _parse_rupiah(text: str) -> int | None:
    digits = re.sub(r"[^\d]", "", text)
    if not digits:
        return None
    val = int(digits)
    return val if val > 0 else None


def _match_menu_choice(norm: str) -> str | None:
    if norm in {"1", "pelatihan", "info pelatihan", "1. info pelatihan"} or "pelatihan" in norm:
        return "1"
    if norm in {"2", "lowongan", "lowongan kerja", "lowongan kerja formal", "2. lowongan kerja formal"} or "lowongan" in norm:
        return "2"
    if norm in {"3", "bpjs", "simulasi", "simulasi iuran bpjs", "simulasi iuran bpjs (bpu)", "3. simulasi iuran bpjs (bpu)"} or "bpjs" in norm or "iuran" in norm:
        return "3"
    if norm in {"4", "agen", "agen rw", "bantuan", "bantuan agen rw", "4. bantuan agen rw"} or "agen" in norm:
        return "4"
    return None


def process_user_input(session_state: dict, raw_input: str) -> None:
    """Proses input pengguna berdasarkan state saat ini (rule-based state machine)."""
    user_text = raw_input.strip()
    if not user_text:
        return

    _append_msg(session_state, "user", user_text)
    norm = user_text.lower().strip()
    state = session_state.get("chat_state", "MENU")
    ctx = session_state.setdefault("chat_context", {})

    # Perintah global untuk kembali ke menu utama
    if norm in {"0", "menu", "kembali", "kembali ke menu", "menu utama", "batal"}:
        session_state["chat_state"] = "MENU"
        session_state["chat_context"] = {}
        _append_msg(session_state, "bot", MAIN_MENU_TEXT)
        session_state["chat_quick_replies"] = list(MAIN_MENU_OPTIONS)
        return

    # ------------------------------------------------------------------
    # STATE: MENU UTAMA
    # ------------------------------------------------------------------
    if state == "MENU":
        choice = _match_menu_choice(norm)
        if choice == "1":
            increment_interaksi_menu("1")
            df_plt = load_pelatihan()
            bidang_list = sorted(df_plt["bidang"].dropna().unique().tolist())
            session_state["chat_state"] = "PELATIHAN_BIDANG"
            _append_msg(
                session_state,
                "bot",
                "Kamu tertarik pelatihan di bidang apa? Pilih salah satu bidang di bawah ini atau ketik langsung:",
            )
            session_state["chat_quick_replies"] = bidang_list + ["Semua Bidang", "Kembali ke menu"]
            return

        if choice == "2":
            increment_interaksi_menu("2")
            df_lwg = load_lowongan()
            bidang_list = sorted(df_lwg["bidang"].dropna().unique().tolist())
            session_state["chat_state"] = "LOWONGAN_BIDANG"
            _append_msg(
                session_state,
                "bot",
                "Baik, mari cari lowongan kerja formal. Bidang pekerjaan apa yang kamu minati?",
            )
            session_state["chat_quick_replies"] = bidang_list + ["Semua Bidang", "Kembali ke menu"]
            return

        if choice == "3":
            increment_interaksi_menu("3")
            session_state["chat_state"] = "BPJS_PEKERJAAN"
            _append_msg(
                session_state,
                "bot",
                "Mari hitung estimasi iuran BPJS Ketenagakerjaan (pekerja Bukan Penerima Upah / BPU).\nApa jenis pekerjaanmu saat ini? (Contoh: Tukang Parkir, Kurir Paket, Penjahit, Ojek Online)",
            )
            session_state["chat_quick_replies"] = [
                "Tukang Parkir",
                "Kurir Paket",
                "Penjahit Rumahan",
                "Kembali ke menu",
            ]
            return

        if choice == "4":
            increment_interaksi_menu("4")
            session_state["chat_state"] = "AGEN_RW_PILIH"
            _append_msg(
                session_state,
                "bot",
                "Kamu bisa meminta pendampingan tatap muka dari Agen RW Kecamatan Tambaksari.\nPilih wilayah RW tempat tinggalmu:",
            )
            session_state["chat_quick_replies"] = list(PILOT_RWS) + ["Kembali ke menu"]
            return

        # Input di luar menu 1-4
        _append_msg(
            session_state,
            "bot",
            "Maaf, aku belum paham. Silakan pilih menu 1-4:\n"
            "1. Info Pelatihan\n"
            "2. Lowongan Kerja Formal\n"
            "3. Simulasi Iuran BPJS (BPU)\n"
            "4. Bantuan Agen RW",
        )
        session_state["chat_quick_replies"] = list(MAIN_MENU_OPTIONS)
        return

    # ------------------------------------------------------------------
    # STATE: INFO PELATIHAN
    # ------------------------------------------------------------------
    if state == "PELATIHAN_BIDANG":
        df_plt = load_pelatihan()
        if "semua" in norm:
            matched = df_plt.head(3)
            label_bidang = "semua bidang"
        else:
            matched = df_plt[df_plt["bidang"].str.lower().str.contains(re.escape(norm), na=False)]
            if matched.empty:
                matched = df_plt[df_plt["nama"].str.lower().str.contains(re.escape(norm), na=False)]
            label_bidang = user_text

        if matched.empty:
            bidang_list = sorted(df_plt["bidang"].dropna().unique().tolist())
            _append_msg(
                session_state,
                "bot",
                f"Pelatihan untuk '{user_text}' belum ditemukan. Silakan pilih bidang yang tersedia:",
            )
            session_state["chat_quick_replies"] = bidang_list + ["Semua Bidang", "Kembali ke menu"]
            return

        cards = matched.head(3).to_dict(orient="records")
        session_state["chat_state"] = "DONE_MENU"
        _append_msg(
            session_state,
            "bot",
            f"Berikut {len(cards)} pelatihan vokasi untuk {label_bidang} yang sedang buka:",
            cards=cards,
            card_type="pelatihan",
        )
        session_state["chat_quick_replies"] = ["Kembali ke menu"]
        return

    # ------------------------------------------------------------------
    # STATE: LOWONGAN KERJA FORMAL
    # ------------------------------------------------------------------
    if state == "LOWONGAN_BIDANG":
        df_lwg = load_lowongan()
        bidang_list = sorted(df_lwg["bidang"].dropna().unique().tolist())
        if "semua" in norm:
            ctx["lowongan_bidang"] = "SEMUA"
        else:
            matched_b = [b for b in bidang_list if norm in b.lower()]
            if not matched_b:
                _append_msg(
                    session_state,
                    "bot",
                    "Bidang lowongan tidak dikenali. Pilih salah satu bidang di bawah ini:",
                )
                session_state["chat_quick_replies"] = bidang_list + ["Semua Bidang", "Kembali ke menu"]
                return
            ctx["lowongan_bidang"] = matched_b[0]

        session_state["chat_state"] = "LOWONGAN_PENDIDIKAN"
        _append_msg(
            session_state,
            "bot",
            "Apa pendidikan terakhir kamu? (SD / SMP / SMA / D3 / S1)",
        )
        session_state["chat_quick_replies"] = list(PENDIDIKAN_LEVELS) + ["Kembali ke menu"]
        return

    if state == "LOWONGAN_PENDIDIKAN":
        edu = user_text.upper().strip()
        if edu not in PENDIDIKAN_LEVELS:
            _append_msg(
                session_state,
                "bot",
                "Pilih salah satu tingkat pendidikan: SD, SMP, SMA, D3, atau S1.",
            )
            session_state["chat_quick_replies"] = list(PENDIDIKAN_LEVELS) + ["Kembali ke menu"]
            return

        df_lwg = load_lowongan()
        rank = {lvl: idx for idx, lvl in enumerate(PENDIDIKAN_LEVELS)}
        user_rank = rank[edu]

        filtered = df_lwg[df_lwg["pendidikan_min"].map(lambda x: rank.get(str(x).upper(), 99) <= user_rank)]
        bidang_sel = ctx.get("lowongan_bidang", "SEMUA")
        if bidang_sel != "SEMUA":
            sub = filtered[filtered["bidang"] == bidang_sel]
            if not sub.empty:
                filtered = sub

        if filtered.empty:
            _append_msg(
                session_state,
                "bot",
                f"Belum ada lowongan formal yang cocok untuk pendidikan {edu} di bidang {bidang_sel}.",
            )
        else:
            cards = filtered.head(3).to_dict(orient="records")
            _append_msg(
                session_state,
                "bot",
                f"Berikut {len(cards)} lowongan kerja formal yang sesuai (pendidikan {edu}):",
                cards=cards,
                card_type="lowongan",
            )
        session_state["chat_state"] = "DONE_MENU"
        session_state["chat_quick_replies"] = ["Kembali ke menu"]
        return

    # ------------------------------------------------------------------
    # STATE: SIMULASI IURAN BPJS (BPU) & RUJUKAN
    # ------------------------------------------------------------------
    if state == "BPJS_PEKERJAAN":
        ctx["bpjs_pekerjaan"] = user_text
        session_state["chat_state"] = "BPJS_PENGHASILAN"
        _append_msg(
            session_state,
            "bot",
            f"Oke, pekerjaan: {user_text}.\nBerapa rata-rata penghasilan per bulan kamu? (Ketik angka dalam Rupiah, contoh: 1800000)",
        )
        session_state["chat_quick_replies"] = ["1.800.000", "2.800.000", "3.500.000", "Kembali ke menu"]
        return

    if state == "BPJS_PENGHASILAN":
        income = _parse_rupiah(user_text)
        if income is None or income < 100000:
            _append_msg(
                session_state,
                "bot",
                "Masukkan nominal penghasilan per bulan yang valid (minimal 100000), contoh: 1800000.",
            )
            session_state["chat_quick_replies"] = ["1.800.000", "2.800.000", "Kembali ke menu"]
            return

        hasil = hitung_estimasi_iuran_bpu(income)
        ctx["bpjs_penghasilan"] = income
        ctx["bpjs_estimasi"] = hasil["total"]

        income_fmt = f"Rp {income:,}".replace(",", ".")
        pekerjaan = ctx.get("bpjs_pekerjaan", "Pekerja BPU")

        card_payload = {
            "total": hasil["total"],
            "jkk": hasil["jkk"],
            "jkm": hasil["jkm"],
            "disclaimer": BPJS_DISCLAIMER,
        }
        session_state["chat_state"] = "BPJS_OFFER_RUJUKAN"
        _append_msg(
            session_state,
            "bot",
            f"Untuk {pekerjaan} dengan penghasilan {income_fmt}/bulan, berikut simulasi iuran BPU:\nApakah kamu ingin meminta rujukan pendaftaran ke BPJS Ketenagakerjaan?",
            cards=[card_payload],
            card_type="bpjs",
        )
        session_state["chat_quick_replies"] = ["Minta rujukan pendaftaran", "Kembali ke menu"]
        return

    if state == "BPJS_OFFER_RUJUKAN":
        if "rujukan" in norm or norm in {"ya", "iya", "mau", "lanjut"}:
            session_state["chat_state"] = "BPJS_CONSENT"
            _append_msg(
                session_state,
                "bot",
                "Sebelum mencatat rujukan, kami membutuhkan persetujuanmu:\n"
                "Apakah kamu setuju data nama dan nomor HP dicatat dalam bentuk disamarkan (masked) untuk diteruskan sebagai rujukan informasi ke kanal resmi BPJS Ketenagakerjaan?",
            )
            session_state["chat_quick_replies"] = ["Setuju", "Tidak Setuju", "Kembali ke menu"]
            return

        _append_msg(session_state, "bot", "Silakan pilih 'Minta rujukan pendaftaran' atau 'Kembali ke menu'.")
        session_state["chat_quick_replies"] = ["Minta rujukan pendaftaran", "Kembali ke menu"]
        return

    if state == "BPJS_CONSENT":
        if "tidak" in norm or norm in {"tolak", "nggak", "ga"}:
            channels = "\n".join(f"• {c}" for c in BPJS_OFFICIAL_CHANNELS)
            session_state["chat_state"] = "DONE_MENU"
            _append_msg(
                session_state,
                "bot",
                "Baik, data pribadimu tidak kami simpan.\nKamu tetap bisa mendaftar mandiri melalui kanal resmi BPJS Ketenagakerjaan:\n"
                + channels,
            )
            session_state["chat_quick_replies"] = ["Kembali ke menu"]
            return

        if "setuju" in norm or norm in {"ya", "iya", "ok"}:
            session_state["chat_state"] = "BPJS_NAMA"
            _append_msg(session_state, "bot", "Terima kasih. Silakan ketik nama lengkapmu:")
            session_state["chat_quick_replies"] = ["Kembali ke menu"]
            return

        _append_msg(session_state, "bot", "Pilih 'Setuju' untuk lanjut atau 'Tidak Setuju' untuk membatalkan.")
        session_state["chat_quick_replies"] = ["Setuju", "Tidak Setuju", "Kembali ke menu"]
        return

    if state == "BPJS_NAMA":
        ctx["bpjs_nama"] = user_text
        session_state["chat_state"] = "BPJS_HP"
        _append_msg(session_state, "bot", "Silakan ketik nomor HP aktifmu (contoh: 08123456789):")
        session_state["chat_quick_replies"] = ["Kembali ke menu"]
        return

    if state == "BPJS_HP":
        digits = re.sub(r"[^\d]", "", user_text)
        if len(digits) < 8:
            _append_msg(session_state, "bot", "Nomor HP tidak valid. Ketik minimal 8 digit angka (contoh: 08123456789):")
            session_state["chat_quick_replies"] = ["Kembali ke menu"]
            return
        ctx["bpjs_hp"] = digits
        session_state["chat_state"] = "BPJS_RW"
        _append_msg(session_state, "bot", "Pilih wilayah RW tempat tinggalmu di Kecamatan Tambaksari:")
        session_state["chat_quick_replies"] = list(PILOT_RWS) + ["Kembali ke menu"]
        return

    if state == "BPJS_RW":
        rw_match = next((r for r in PILOT_RWS if r.lower() == norm or r.replace(" ", "").lower() == norm.replace(" ", "")), None)
        if not rw_match:
            _append_msg(session_state, "bot", "Pilih salah satu wilayah RW pilot: RW 01, RW 02, atau RW 03.")
            session_state["chat_quick_replies"] = list(PILOT_RWS) + ["Kembali ke menu"]
            return

        nama = ctx.get("bpjs_nama", "Warga")
        hp = ctx.get("bpjs_hp", "08120000000")
        pekerjaan = ctx.get("bpjs_pekerjaan", "Pekerja BPU")
        estimasi = ctx.get("bpjs_estimasi", 24800)

        kode = save_rujukan_bpjs(
            nama=nama,
            no_hp=hp,
            rw=rw_match,
            jenis_pekerjaan=pekerjaan,
            estimasi_iuran=estimasi,
        )
        channels = "\n".join(f"• {c}" for c in BPJS_OFFICIAL_CHANNELS)
        session_state["chat_state"] = "DONE_MENU"
        _append_msg(
            session_state,
            "bot",
            f"Rujukan berhasil dicatat dengan kode {kode}.\n"
            f"Data tersimpan aman (disamarkan): {mask_name(nama)} | {mask_phone(hp)} | {rw_match}.\n\n"
            "Catatan penting: JogoGawe hanya mencatat rujukan dan TIDAK mendaftarkan secara langsung. "
            "Silakan lanjutkan pendaftaran resmi melalui kanal BPJS Ketenagakerjaan:\n"
            + channels,
        )
        session_state["chat_quick_replies"] = ["Kembali ke menu"]
        return

    # ------------------------------------------------------------------
    # STATE: BANTUAN AGEN RW
    # ------------------------------------------------------------------
    if state == "AGEN_RW_PILIH":
        rw_match = next((r for r in PILOT_RWS if r.lower() == norm or r.replace(" ", "").lower() == norm.replace(" ", "")), None)
        if not rw_match:
            _append_msg(session_state, "bot", "Pilih wilayah RW yang tersedia: RW 01, RW 02, atau RW 03.")
            session_state["chat_quick_replies"] = list(PILOT_RWS) + ["Kembali ke menu"]
            return

        tiket = save_pendampingan_rw(rw=rw_match)
        session_state["chat_state"] = "DONE_MENU"
        _append_msg(
            session_state,
            "bot",
            f"Permintaan pendampingan dicatat (Tiket: {tiket}) untuk wilayah {rw_match}, Kecamatan Tambaksari.\n"
            f"Agen {rw_match} setempat akan segera menghubungi kamu untuk jadwal pendampingan.",
        )
        session_state["chat_quick_replies"] = ["Kembali ke menu"]
        return

    # ------------------------------------------------------------------
    # STATE: SELESAI / KEMBALI KE MENU
    # ------------------------------------------------------------------
    _append_msg(
        session_state,
        "bot",
        "Maaf, aku belum paham. Silakan pilih 'Kembali ke menu' atau ketik 'menu' untuk memulai layanan lain.",
    )
    session_state["chat_quick_replies"] = ["Kembali ke menu"]


# Langkah skenario demo otomatis: Pak Budi, tukang parkir di Tambaksari
DEMO_PAK_BUDI_INPUTS = [
    "3. Simulasi Iuran BPJS (BPU)",
    "Tukang Parkir",
    "1800000",
    "Minta rujukan pendaftaran",
    "Setuju",
    "Budi Santoso",
    "08123456789",
    "RW 01",
]
