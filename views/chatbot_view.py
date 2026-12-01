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
)


def render_chatbot_page() -> None:
    """Render halaman Simulasi Chatbot rule-based."""
    render_demo_banner()
    init_chat_state(st.session_state)

    # Bar kontrol demo & reset di atas bingkai chat
    col_l, col_c, col_r = st.columns([1, 2.2, 1])
    with col_c:
        c1, c2 = st.columns([3, 1.1])
        with c1:
            if st.button(
                "▶ Jalankan contoh skenario: Pak Budi, tukang parkir di Tambaksari",
                use_container_width=True,
                type="primary",
                disabled=st.session_state.get("demo_running", False),
            ):
                reset_chat_state(st.session_state)
                st.session_state["demo_running"] = True
                st.session_state["demo_step"] = 0
                st.rerun()
        with c2:
            if st.button("Reset Chat", use_container_width=True):
                st.session_state["demo_running"] = False
                st.session_state["demo_step"] = 0
                reset_chat_state(st.session_state)
                st.rerun()

        # Bingkai Chatbot bergaya Stitch
        render_chat_shell(st.session_state["chat_messages"])

        # Quick-reply buttons (menu 1-4 atau opsi lanjutan)
        quick_replies = st.session_state.get("chat_quick_replies", [])
        if quick_replies and not st.session_state.get("demo_running", False):
            st.markdown(
                "<div style='font-size:12px;color:#3E4A3D;margin:10px 0 4px 0;font-weight:600;'>Pilihan cepat:</div>",
                unsafe_allow_html=True,
            )
            cols = st.columns(2) if len(quick_replies) > 1 else [st.container()]
            for idx, label in enumerate(quick_replies):
                target_col = cols[idx % len(cols)]
                with target_col:
                    if st.button(label, key=f"qr_{idx}_{label}", use_container_width=True):
                        process_user_input(st.session_state, label)
                        st.rerun()

        # Input teks bebas (bisa ketik angka 1-4, kata kunci, atau input form)
        if not st.session_state.get("demo_running", False):
            with st.form("chat_composer_form", clear_on_submit=True):
                in_col, btn_col = st.columns([4, 1])
                with in_col:
                    user_msg = st.text_input(
                        "Ketik pesan",
                        placeholder="Ketik angka 1-4 atau pesan...",
                        label_visibility="collapsed",
                    )
                with btn_col:
                    submitted = st.form_submit_button("Kirim", use_container_width=True)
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
