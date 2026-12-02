"""Beranda: penjelasan singkat JogoGawe untuk warga, petugas, dan penguji."""

from __future__ import annotations

import html

import streamlit as st

from utils.constants import BPJS_DISCLAIMER
from utils.data_generator import hitung_estimasi_iuran_bpu
from utils.ui_components import chat_html, icon, icon_tile, rupiah, service_cards_html
from views import nav

# Angka dari proposal Kelompok 8, dengan sumber aslinya.
FACTS = [
    ("60,73%", "pekerja di Surabaya bekerja formal pada Agustus 2025, turun dari 63,85% pada Agustus 2023.",
     "BPS Kota Surabaya, 2025", "#2563EB"),
    ("613.468", "orang bekerja di sektor informal, atau 39,27% dari seluruh penduduk bekerja.",
     "BPS Kota Surabaya, 2025", "#7C3AED"),
    ("± 45%", "tenaga kerja Surabaya tercatat sebagai peserta BPJS Ketenagakerjaan: 607.866 dari sekitar 1,4 juta.",
     "Suara Surabaya, 2026", "#D97706"),
]

FLOW = [
    ("chat", "#0E7C66", "#E2F4EF", "Warga memilih menu", "Lewat WhatsApp, sendiri atau didampingi agen RW.", "Warga"),
    ("shield_lock", "#2563EB", "#E8F0FE", "Rujukan dicatat terpisah",
     "Katalog publik dan data pribadi disimpan di file berbeda. Nama dan nomor HP disamarkan.", "Sistem"),
    ("monitoring", "#D97706", "#FEF3E2", "Petugas memantau",
     "Tiga indikator, tren bulanan, dan sebaran per RW di dashboard.", "Disperinaker"),
]

# Tiga prinsip rancangan dari proposal, bagian 5.1.
PRINCIPLES = [
    ("rule", "Jaminan sosial ≠ kerja formal",
     "Pekerja yang tercatat punya jaminan sosial tidak otomatis dihitung bekerja formal."),
    ("calculate", "Iuran hanya perkiraan",
     "Angka simulasi bukan perhitungan resmi BPJS Ketenagakerjaan."),
    ("verified_user", "Pendaftaran tetap di BPJS",
     "JogoGawe mencatat rujukan; pendaftaran resmi lewat kanal BPJS Ketenagakerjaan."),
]


def _preview_messages() -> list[dict]:
    fee = hitung_estimasi_iuran_bpu(1_800_000)
    return [
        {"role": "bot", "time": "08.02", "text": "Halo, aku JogoGawe dari Disperinaker Surabaya. Pilih layanan, atau ketik angka 1–4."},
        {"role": "user", "time": "08.02", "text": "3"},
        {"role": "user", "time": "08.03", "text": "Tukang parkir, penghasilan 1.800.000"},
        {"role": "bot", "time": "08.03", "text": "Perkiraan iuran BPJS Ketenagakerjaan untukmu:",
         "card_type": "bpjs", "cards": [{**fee, "disclaimer": BPJS_DISCLAIMER}]},
    ]


def _section_head(title: str, subtitle: str = "") -> None:
    sub = f"<p>{html.escape(subtitle)}</p>" if subtitle else ""
    st.html(f'<div class="jg-section-head"><h2>{html.escape(title)}</h2>{sub}</div>')


def _hero() -> None:
    fee = hitung_estimasi_iuran_bpu(1_800_000)["total"]
    with st.container(key="hero"):
        left, right = st.columns([1.15, 1], gap="large", vertical_alignment="center")
        with left:
            st.html(
                '<div class="jg-hero">'
                '<span class="jg-chip"><b>PILOT</b>Kecamatan Tambaksari · RW 01–03</span>'
                "<h1>Info kerja dan jaminan sosial, <em>cukup lewat WhatsApp</em></h1>"
                "<p>Warga Surabaya bisa mencari pelatihan vokasi dan lowongan kerja formal, menghitung perkiraan "
                "iuran BPJS Ketenagakerjaan, atau meminta agen RW datang mendampingi.</p>"
                "</div>"
            )
            b1, b2, _ = st.columns([1, 1, 0.5])
            if b1.button("Coba chatbot", icon=":material/chat:", type="primary", width="stretch"):
                nav.go("chatbot")
            if b2.button("Masuk petugas", icon=":material/login:", width="stretch"):
                nav.go("dashboard")
            st.html(
                '<div class="jg-hero-points">'
                f"<span>{icon('install_mobile')}Tanpa instalasi aplikasi</span>"
                f"<span>{icon('translate')}Bahasa Indonesia sederhana</span>"
                f"<span>{icon('visibility_off')}Data pribadi disamarkan</span></div>"
            )
        with right:
            st.html(
                '<div class="jg-phone">'
                f'<div class="jg-phone-screen">{chat_html(_preview_messages(), compact=True)}</div>'
                f'<div class="jg-float right">{icon_tile("health_and_safety", "#D97706", "#FEF3E2", "sm")}'
                f"<div>Iuran BPU<b>{rupiah(fee)}/bln</b></div></div>"
                f'<div class="jg-float left">{icon_tile("apps", "#2563EB", "#E8F0FE", "sm")}'
                "<div>Satu nomor<b>4 layanan</b></div></div>"
                "</div>"
            )


def _facts() -> None:
    _section_head(
        "Kenapa JogoGawe",
        "Penurunan pengangguran di Surabaya belum diikuti kenaikan pekerjaan formal, dan sebagian besar pekerja "
        "belum terlindungi jaminan sosial.",
    )
    cards = "".join(
        f'<div class="jg-fact" style="--fact:{color}"><div class="jg-fact-value">{html.escape(v)}</div>'
        f"<p>{html.escape(t)}</p><cite>{icon('description')}{html.escape(s)}</cite></div>"
        for v, t, s, color in FACTS
    )
    st.html(f'<div class="jg-facts">{cards}</div>')


def _services() -> None:
    _section_head("Empat layanan untuk warga", "Semua bisa dicoba di halaman Chatbot warga.")
    st.html(service_cards_html())


def _flow() -> None:
    _section_head("Alur data", "Dari pesan warga sampai laporan bulanan petugas.")
    steps = "".join(
        f'<div class="jg-flow-step">{icon_tile(ic, c, bg)}<h4>{html.escape(t)}</h4>'
        f'<p>{html.escape(d)}</p><span class="who">{html.escape(who)}</span></div>'
        for ic, c, bg, t, d, who in FLOW
    )
    st.html(f'<div class="jg-flow">{steps}</div>')


def _principles() -> None:
    _section_head("Prinsip rancangan")
    cards = "".join(
        f'<div class="jg-principle">{icon_tile(ic, "", "")}<div><b>{html.escape(t)}</b>{html.escape(d)}</div></div>'
        for ic, t, d in PRINCIPLES
    )
    st.html(f'<div class="jg-principles">{cards}</div>')


def _cta() -> None:
    with st.container(key="cta"):
        left, right = st.columns([2, 1], vertical_alignment="center")
        left.html(
            '<div class="jg-cta"><h3>Coba alurnya sendiri</h3>'
            "<p>Putar skenario Pak Budi, tukang parkir di RW 01, atau masuk sebagai petugas untuk melihat dashboard.</p></div>"
        )
        with right:
            if st.button("Buka chatbot", icon=":material/arrow_forward:", type="primary", width="stretch", key="cta_chat"):
                nav.go("chatbot")
            if st.button("Dashboard petugas", icon=":material/monitoring:", width="stretch", key="cta_dash"):
                nav.go("dashboard")


def render_landing_page() -> None:
    _hero()
    st.write("")
    _facts()
    st.write("")
    _services()
    st.write("")
    _flow()
    st.write("")
    _principles()
    st.write("")
    _cta()
    st.html(
        '<div class="jg-footer"><span>Prototipe Final Project Smart City · Kelompok 8</span>'
        "<span>Semua data di aplikasi ini adalah data simulasi.</span></div>"
    )
