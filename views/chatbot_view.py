"""Tampilan (1) Simulasi Chatbot bergaya WhatsApp (tanpa logo WhatsApp asli)."""

from __future__ import annotations

import time
import streamlit as st

from utils.chatbot_engine import (
    DEMO_PAK_BUDI_INPUTS,
    init_chat_state,
    process_user_input,
    reset_chat_state,
)
from utils.ui_components import (
    render_chat_shell,
    render_demo_banner,
    render_raw_html,
)


def render_chatbot_page() -> None:
    """Render halaman Simulasi Chatbot bergaya WhatsApp Web (landscape di desktop, responsif di mobile)."""
    render_demo_banner()
    init_chat_state(st.session_state)

    # Layout 2 panel ala WhatsApp Web (kiri: daftar layanan & kontrol demo, kanan: layar chat)
    left_panel, right_panel = st.columns([1.05, 2.25], gap="medium")

    with left_panel:
        with st.container(border=True):
            render_raw_html(
                """
                <div class="wa-left-header">
                    <div style="display:flex;align-items:center;gap:10px;">
                        <div class="chat-avatar" style="width:34px;height:34px;font-size:17px;">
                            <span class="material-symbols-outlined">work_outline</span>
                        </div>
                        <div>
                            <div style="font-family:'Alata',sans-serif;font-size:15px;color:#171D16;">JogoGawe</div>
                            <div style="font-size:11px;color:#006B25;">Layanan Warga Surabaya</div>
                        </div>
                    </div>
                    <span class="chat-badge-free">Aktif</span>
                </div>
                <div class="wa-contact-item">
                    <div class="chat-avatar" style="width:38px;height:38px;font-size:18px;flex-shrink:0;">
                        <span class="material-symbols-outlined">smart_toy</span>
                    </div>
                    <div style="min-width:0;">
                        <p class="wa-contact-name">Asisten JogoGawe</p>
                        <p class="wa-contact-preview">Pelatihan • Lowongan • BPJS BPU • Agen RW</p>
                    </div>
                </div>
                """
            )

            if st.button(
                "▶ Skenario Demo: Pak Budi (Tukang Parkir)",
                use_container_width=True,
                type="primary",
                disabled=st.session_state.get("demo_running", False),
            ):
                reset_chat_state(st.session_state)
                st.session_state["demo_running"] = True
                st.session_state["demo_step"] = 0
                st.rerun()

            if st.button("🔄 Reset Percakapan", use_container_width=True):
                st.session_state["demo_running"] = False
                st.session_state["demo_step"] = 0
                reset_chat_state(st.session_state)
                st.rerun()

            render_raw_html(
                """
                <div class="wa-info-box">
                    <b>Panduan Singkat:</b><br>
                    • Pilih opsi langsung di dalam layar chat atau ketik angka <b>1–4</b>.<br>
                    • Ketik <b>menu</b> kapan saja untuk kembali ke menu utama.<br>
                    • Wilayah pilot: <b>Kec. Tambaksari (RW 01–03)</b>.
                </div>
                """
            )

    with right_panel:
        with st.container(border=True):
            quick_replies = st.session_state.get("chat_quick_replies", [])
            demo_running = st.session_state.get("demo_running", False)

            # Bingkai Chat (Header + Riwayat Pesan Scrollable + Opsi di dalam Bubble Bot)
            render_chat_shell(
                st.session_state["chat_messages"],
                quick_replies=quick_replies,
                demo_running=demo_running,
            )

            # Tombol bridge tersembunyi untuk menerima klik dari tombol di dalam bubble bot
            if quick_replies and not demo_running:
                with st.container():
                    st.markdown('<span class="qr-bridge-marker"></span>', unsafe_allow_html=True)
                    for idx, label in enumerate(quick_replies):
                        if st.button(label, key=f"qr_{idx}_{label}"):
                            process_user_input(st.session_state, label)
                            st.rerun()

            # Kolom Ketik Pesan (Composer) di bagian bawah layar chat
            if not st.session_state.get("demo_running", False):
                with st.form("chat_composer_form", clear_on_submit=True):
                    in_col, btn_col = st.columns([4.5, 1])
                    with in_col:
                        user_msg = st.text_input(
                            "Ketik pesan",
                            placeholder="Ketik angka 1-4 atau pesan...",
                            label_visibility="collapsed",
                        )
                    with btn_col:
                        submitted = st.form_submit_button("Kirim", type="primary", use_container_width=True)
                    if submitted and user_msg.strip():
                        process_user_input(st.session_state, user_msg)
                        st.rerun()
            else:
                step = st.session_state.get("demo_step", 0)
                st.info(f"Memutar skenario demo otomatis (langkah {step + 1}/{len(DEMO_PAK_BUDI_INPUTS)})...")

    # Eksekusi langkah demi langkah dengan jeda 1.7 detik untuk rekaman demo
    if st.session_state.get("demo_running", False):
        step = st.session_state.get("demo_step", 0)
        if step < len(DEMO_PAK_BUDI_INPUTS):
            time.sleep(1.7)
            process_user_input(st.session_state, DEMO_PAK_BUDI_INPUTS[step])
            st.session_state["demo_step"] = step + 1
            st.rerun()
        else:
            st.session_state["demo_running"] = False
            st.session_state["demo_step"] = 0
            st.rerun()
