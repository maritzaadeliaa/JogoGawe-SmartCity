"""Chatbot JogoGawe: state machine berbasis aturan, tanpa LLM."""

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
from utils.ui_components import rupiah

BACK = "Kembali ke menu"

MAIN_MENU_OPTIONS = [
    "1. Info Pelatihan",
    "2. Lowongan Kerja Formal",
    "3. Simulasi Iuran BPJS (BPU)",
    "4. Bantuan Agen RW",
]

MAIN_MENU_TEXT = (
    "Halo, aku JogoGawe dari Disperinaker Surabaya.\n"
    "Pilih layanan di bawah, atau ketik angka 1–4. Ketik menu kapan saja untuk kembali ke sini."
)

BACK_WORDS = {"0", "menu", "kembali", "kembali ke menu", "menu utama", "batal"}


# ---------------------------------------------------------------------------
# State helpers
# ---------------------------------------------------------------------------

def _now_hhmm() -> str:
    return datetime.now().strftime("%H.%M")


def _msg(role: str, text: str, cards: list[dict] | None = None, card_type: str = "") -> dict:
    return {"role": role, "text": text, "time": _now_hhmm(), "cards": cards or [], "card_type": card_type}


def reset_chat_state(ss) -> None:
    ss["chat_state"] = "MENU"
    ss["chat_context"] = {}
    ss["chat_messages"] = [_msg("bot", MAIN_MENU_TEXT)]
    ss["chat_quick_replies"] = list(MAIN_MENU_OPTIONS)


def init_chat_state(ss) -> None:
    if "chat_messages" not in ss:
        reset_chat_state(ss)


def _say(ss, text: str, replies: list[str], cards: list[dict] | None = None, card_type: str = "") -> None:
    ss["chat_messages"].append(_msg("bot", text, cards, card_type))
    ss["chat_quick_replies"] = replies


def _goto(ss, state: str) -> None:
    ss["chat_state"] = state


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def _parse_rupiah(text: str) -> int | None:
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits and int(digits) > 0 else None


def _match_menu_choice(norm: str) -> str | None:
    if norm.startswith("1") or "pelatihan" in norm:
        return "1"
    if norm.startswith("2") or "lowongan" in norm:
        return "2"
    if norm.startswith("3") or "bpjs" in norm or "iuran" in norm:
        return "3"
    if norm.startswith("4") or "agen" in norm:
        return "4"
    return None


def _match_rw(norm: str) -> str | None:
    compact = norm.replace(" ", "")
    for rw in PILOT_RWS:
        if compact in {rw.replace(" ", "").lower(), rw.split()[-1], str(int(rw.split()[-1]))}:
            return rw
    return None


def _channels_text() -> str:
    return "\n".join(f"• {c}" for c in BPJS_OFFICIAL_CHANNELS)


# ---------------------------------------------------------------------------
# Handlers per state
# ---------------------------------------------------------------------------

def _handle_menu(ss, norm: str, ctx: dict) -> None:
    choice = _match_menu_choice(norm)
    if choice is None:
        _say(ss, "Aku belum paham pesan itu. Ketik angka 1–4 atau pilih menu di bawah.", list(MAIN_MENU_OPTIONS))
        return

    increment_interaksi_menu(choice)

    if choice == "1":
        bidang = sorted(load_pelatihan()["bidang"].dropna().unique())
        _goto(ss, "PELATIHAN_BIDANG")
        _say(ss, "Kamu tertarik pelatihan di bidang apa?", bidang + ["Semua bidang", BACK])
    elif choice == "2":
        bidang = sorted(load_lowongan()["bidang"].dropna().unique())
        _goto(ss, "LOWONGAN_BIDANG")
        _say(ss, "Lowongan di bidang apa yang kamu cari?", bidang + ["Semua bidang", BACK])
    elif choice == "3":
        _goto(ss, "BPJS_PEKERJAAN")
        _say(
            ss,
            "Aku bantu hitung perkiraan iuran BPJS Ketenagakerjaan untuk pekerja Bukan Penerima Upah (BPU).\n"
            "Apa pekerjaanmu sekarang? Pilih contoh di bawah atau ketik sendiri.",
            ["Tukang Parkir", "Kurir Paket", "Penjahit Rumahan", "Ojek Online", BACK],
        )
    else:
        _goto(ss, "AGEN_RW_PILIH")
        _say(
            ss,
            "Agen RW bisa datang mendampingi kamu, misalnya untuk mendaftar pelatihan atau BPJS.\n"
            "Kamu tinggal di RW berapa?",
            list(PILOT_RWS) + [BACK],
        )


def _handle_pelatihan(ss, norm: str, user_text: str, ctx: dict) -> None:
    df = load_pelatihan()
    if "semua" in norm:
        matched, label = df, "dari semua bidang"
    else:
        matched = df[df["bidang"].str.lower().str.contains(re.escape(norm), na=False)]
        if matched.empty:
            matched = df[df["nama"].str.lower().str.contains(re.escape(norm), na=False)]
        label = f"bidang {user_text}"

    if matched.empty:
        bidang = sorted(df["bidang"].dropna().unique())
        _say(ss, f"Belum ada pelatihan untuk “{user_text}”. Coba salah satu bidang ini:", bidang + ["Semua bidang", BACK])
        return

    cards = matched.head(3).to_dict(orient="records")
    _goto(ss, "DONE")
    _say(ss, f"Pelatihan {label} yang sedang buka:", ["2. Lowongan Kerja Formal", BACK], cards, "pelatihan")


def _handle_lowongan_bidang(ss, norm: str, ctx: dict) -> None:
    bidang = sorted(load_lowongan()["bidang"].dropna().unique())
    if "semua" in norm:
        ctx["lowongan_bidang"] = None
    else:
        hits = [b for b in bidang if norm in b.lower()]
        if not hits:
            _say(ss, "Bidang itu belum ada di daftar. Pilih salah satu:", bidang + ["Semua bidang", BACK])
            return
        ctx["lowongan_bidang"] = hits[0]

    _goto(ss, "LOWONGAN_PENDIDIKAN")
    _say(ss, "Apa pendidikan terakhirmu?", list(PENDIDIKAN_LEVELS) + [BACK])


def _handle_lowongan_pendidikan(ss, user_text: str, ctx: dict) -> None:
    edu = user_text.upper().strip()
    if edu not in PENDIDIKAN_LEVELS:
        _say(ss, "Pilih salah satu: SD, SMP, SMA, D3, atau S1.", list(PENDIDIKAN_LEVELS) + [BACK])
        return

    rank = {lvl: i for i, lvl in enumerate(PENDIDIKAN_LEVELS)}
    df = load_lowongan()
    eligible = df[df["pendidikan_min"].map(lambda x: rank.get(str(x).upper(), 99) <= rank[edu])]
    bidang = ctx.get("lowongan_bidang")

    _goto(ss, "DONE")
    replies = ["1. Info Pelatihan", BACK]

    if bidang:
        in_field = eligible[eligible["bidang"] == bidang]
        if not in_field.empty:
            cards = in_field.head(3).to_dict(orient="records")
            _say(ss, f"Lowongan {bidang} untuk lulusan {edu}:", replies, cards, "lowongan")
            return
        if eligible.empty:
            _say(ss, f"Belum ada lowongan formal untuk lulusan {edu}.", replies)
            return
        cards = eligible.head(3).to_dict(orient="records")
        _say(
            ss,
            f"Belum ada lowongan {bidang} untuk lulusan {edu}. Ini lowongan dari bidang lain yang bisa kamu lamar:",
            replies,
            cards,
            "lowongan",
        )
        return

    if eligible.empty:
        _say(ss, f"Belum ada lowongan formal untuk lulusan {edu}.", replies)
        return
    cards = eligible.head(3).to_dict(orient="records")
    _say(ss, f"Lowongan untuk lulusan {edu}:", replies, cards, "lowongan")


def _handle_bpjs(ss, state: str, norm: str, user_text: str, ctx: dict) -> None:
    if state == "BPJS_PEKERJAAN":
        ctx["bpjs_pekerjaan"] = user_text
        _goto(ss, "BPJS_PENGHASILAN")
        _say(
            ss,
            "Berapa rata-rata penghasilanmu per bulan? Ketik angkanya, misalnya 1800000.",
            ["1.800.000", "2.500.000", "3.500.000", BACK],
        )
        return

    if state == "BPJS_PENGHASILAN":
        income = _parse_rupiah(user_text)
        if income is None or income < 100_000:
            _say(ss, "Angkanya belum terbaca. Ketik penghasilan per bulan dalam Rupiah, misalnya 1800000.", ["1.800.000", "2.500.000", BACK])
            return
        hasil = hitung_estimasi_iuran_bpu(income)
        ctx["bpjs_penghasilan"] = income
        ctx["bpjs_estimasi"] = hasil["total"]
        pekerjaan = ctx.get("bpjs_pekerjaan", "pekerja BPU")
        card = {"total": hasil["total"], "jkk": hasil["jkk"], "jkm": hasil["jkm"], "disclaimer": BPJS_DISCLAIMER}
        _goto(ss, "BPJS_OFFER_RUJUKAN")
        _say(
            ss,
            f"Perkiraan untuk {pekerjaan} dengan penghasilan {rupiah(income)} per bulan:\n"
            "Mau aku catat rujukan pendaftaran ke BPJS Ketenagakerjaan?",
            ["Ya, catat rujukan", "Tidak, terima kasih", BACK],
            [card],
            "bpjs",
        )
        return

    if state == "BPJS_OFFER_RUJUKAN":
        if "rujukan" in norm or norm in {"ya", "iya", "mau", "lanjut"}:
            _goto(ss, "BPJS_CONSENT")
            _say(
                ss,
                "Untuk mencatat rujukan, aku perlu nama dan nomor HP-mu. Di dashboard petugas, "
                "keduanya hanya tampil sebagian (contoh: Budi S***, 0812****789).\n"
                "Kamu setuju datamu dicatat untuk rujukan ini?",
                ["Setuju", "Tidak setuju", BACK],
            )
            return
        if "tidak" in norm:
            _goto(ss, "DONE")
            _say(ss, "Baik. Kalau nanti mau mendaftar sendiri, kanal resminya:\n" + _channels_text(), [BACK])
            return
        _say(ss, "Pilih “Ya, catat rujukan” atau “Tidak, terima kasih”.", ["Ya, catat rujukan", "Tidak, terima kasih", BACK])
        return

    if state == "BPJS_CONSENT":
        if "tidak" in norm or norm in {"tolak", "nggak", "ga", "gak"}:
            _goto(ss, "DONE")
            _say(ss, "Baik, tidak ada data yang dicatat. Kamu tetap bisa mendaftar sendiri lewat:\n" + _channels_text(), [BACK])
            return
        if "setuju" in norm or norm in {"ya", "iya", "ok", "oke"}:
            _goto(ss, "BPJS_NAMA")
            _say(ss, "Terima kasih. Siapa nama lengkapmu?", [BACK])
            return
        _say(ss, "Pilih “Setuju” untuk lanjut atau “Tidak setuju” untuk berhenti.", ["Setuju", "Tidak setuju", BACK])
        return

    if state == "BPJS_NAMA":
        ctx["bpjs_nama"] = user_text
        _goto(ss, "BPJS_HP")
        _say(ss, "Nomor HP yang aktif? Contoh: 08123456789", [BACK])
        return

    if state == "BPJS_HP":
        digits = re.sub(r"[^\d]", "", user_text)
        if len(digits) < 8:
            _say(ss, "Nomor HP minimal 8 angka. Coba ketik lagi, contoh: 08123456789", [BACK])
            return
        ctx["bpjs_hp"] = digits
        _goto(ss, "BPJS_RW")
        _say(ss, "Kamu tinggal di RW berapa?", list(PILOT_RWS) + [BACK])
        return

    if state == "BPJS_RW":
        rw = _match_rw(norm)
        if not rw:
            _say(ss, "Layanan ini baru tersedia di RW 01, RW 02, dan RW 03 Tambaksari.", list(PILOT_RWS) + [BACK])
            return
        nama = ctx.get("bpjs_nama", "Warga")
        hp = ctx.get("bpjs_hp", "")
        kode = save_rujukan_bpjs(
            nama=nama,
            no_hp=hp,
            rw=rw,
            jenis_pekerjaan=ctx.get("bpjs_pekerjaan", "Pekerja BPU"),
            estimasi_iuran=ctx.get("bpjs_estimasi", 0),
        )
        _goto(ss, "DONE")
        _say(
            ss,
            f"Rujukan tercatat dengan kode {kode}.\n"
            f"Yang tersimpan: {mask_name(nama)} · {mask_phone(hp)} · {rw}.\n\n"
            "JogoGawe tidak mendaftarkanmu ke BPJS. Selesaikan pendaftaran lewat salah satu kanal resmi:\n"
            + _channels_text(),
            ["4. Bantuan Agen RW", BACK],
        )


def _handle_agen(ss, norm: str) -> None:
    rw = _match_rw(norm)
    if not rw:
        _say(ss, "Agen RW baru tersedia di RW 01, RW 02, dan RW 03 Tambaksari.", list(PILOT_RWS) + [BACK])
        return
    tiket = save_pendampingan_rw(rw=rw)
    _goto(ss, "DONE")
    _say(
        ss,
        f"Permintaan pendampingan tercatat dengan nomor tiket {tiket}.\n"
        f"Agen {rw} akan menghubungimu untuk mengatur jadwal.",
        [BACK],
    )


def process_user_input(ss, raw_input: str) -> None:
    """Proses satu pesan pengguna sesuai state percakapan saat ini."""
    user_text = raw_input.strip()
    if not user_text:
        return

    ss["chat_messages"].append(_msg("user", user_text))
    norm = user_text.lower()
    state = ss.get("chat_state", "MENU")
    ctx = ss.setdefault("chat_context", {})

    if norm in BACK_WORDS:
        _goto(ss, "MENU")
        ss["chat_context"] = {}
        _say(ss, "Mau dibantu apa lagi?", list(MAIN_MENU_OPTIONS))
        return

    if state in {"MENU", "DONE"}:
        # Dari state DONE, pilihan menu langsung (mis. tombol "1. Info Pelatihan") tetap diproses.
        if state == "DONE" and _match_menu_choice(norm) is None:
            _say(ss, "Ketik menu untuk melihat layanan lain.", [BACK])
            return
        _goto(ss, "MENU")
        _handle_menu(ss, norm, ctx)
    elif state == "PELATIHAN_BIDANG":
        _handle_pelatihan(ss, norm, user_text, ctx)
    elif state == "LOWONGAN_BIDANG":
        _handle_lowongan_bidang(ss, norm, ctx)
    elif state == "LOWONGAN_PENDIDIKAN":
        _handle_lowongan_pendidikan(ss, user_text, ctx)
    elif state.startswith("BPJS_"):
        _handle_bpjs(ss, state, norm, user_text, ctx)
    elif state == "AGEN_RW_PILIH":
        _handle_agen(ss, norm)


# Skenario demo: Pak Budi, tukang parkir di Tambaksari.
DEMO_PAK_BUDI_INPUTS = [
    "3. Simulasi Iuran BPJS (BPU)",
    "Tukang Parkir",
    "1800000",
    "Ya, catat rujukan",
    "Setuju",
    "Budi Santoso",
    "08123456789",
    "RW 01",
]
