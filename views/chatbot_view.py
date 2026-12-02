"""Halaman simulasi chatbot WhatsApp untuk warga."""

from __future__ import annotations

import time

import streamlit as st

from utils.chatbot_engine import (
    DEMO_PAK_BUDI_INPUTS,
    init_chat_state,
    process_user_input,
    reset_chat_state,
)
from utils.ui_components import chat_transcript, icon, page_header, service_cards_html, service_for_label

DEMO_DELAY_S = 1.4
DEMO_STEP_LABELS = ["Menu 3", "Pekerjaan", "Penghasilan", "Minta rujukan", "Setuju", "Nama", "Nomor HP", "RW 01"]


def _send(text: str) -> None:
    process_user_input(st.session_state, text)


def _start_demo() -> None:
    reset_chat_state(st.session_state)
    st.session_state["demo_step"] = 0
    st.session_state["demo_running"] = True


def _reset() -> None:
    st.session_state["demo_running"] = False
    reset_chat_state(st.session_state)


def _scenario_card(demo_running: bool) -> None:
    step = st.session_state.get("demo_step", 0) if demo_running else 0
    total = len(DEMO_PAK_BUDI_INPUTS)
    chips = "".join(
        f'<span class="{"done" if demo_running and i < step else ""}">{label}</span>'
        for i, label in enumerate(DEMO_STEP_LABELS)
    )
    progress = (
        f'<div class="jg-progress"><span style="width:{step / total * 100:.0f}%"></span></div>' if demo_running else ""
    )
    with st.container(key="scenario_card"):
        st.html(
            '<div class="jg-scenario">'
            f'<div class="jg-scenario-avatar">{icon("person")}</div>'
            "<div><b>Skenario Pak Budi</b>"
            "<p>Tukang parkir di RW 01 dengan penghasilan Rp 1.800.000 menghitung iuran BPJS BPU, "
            "lalu meminta rujukan pendaftaran.</p></div></div>"
            f'<div class="jg-steps">{chips}</div>{progress}'
        )
        c1, c2 = st.columns(2)
        c1.button(
            "Sedang berjalan…" if demo_running else "Putar skenario",
            icon=":material/play_arrow:",
            type="primary",
            width="stretch",
            disabled=demo_running,
            on_click=_start_demo,
        )
        c2.button("Mulai ulang", icon=":material/restart_alt:", width="stretch", on_click=_reset)


def _side_panel(demo_running: bool) -> None:
    page_header(
        "Chatbot warga",
        "Simulasi chatbot WhatsApp",
        "Di versi akhir, warga Tambaksari menghubungi nomor WhatsApp Disperinaker. "
        "Halaman ini meniru alurnya agar bisa dicoba tanpa WhatsApp.",
    )
    _scenario_card(demo_running)
    st.write("")
    st.html(service_cards_html(compact=True))
    st.write("")
    st.html(
        '<div class="jg-tips">Coba ketik: <code>1</code><code>lowongan</code>'
        "<code>bpjs</code><code>menu</code></div>"
    )


def _chat_panel(demo_running: bool) -> None:
    with st.container(key="chat_frame"):
        chat_transcript(st.session_state["chat_messages"], typing=demo_running)

        with st.container():
            replies = st.session_state.get("chat_quick_replies", [])
            if demo_running:
                step = st.session_state.get("demo_step", 0)
                st.caption(f"Pak Budi sedang mengetik… langkah {min(step + 1, len(DEMO_PAK_BUDI_INPUTS))} dari {len(DEMO_PAK_BUDI_INPUTS)}")
            elif replies:
                with st.container(key="quick_replies", horizontal=True, gap="small"):
                    for i, label in enumerate(replies):
                        svc = service_for_label(label) or "x"
                        st.button(label, key=f"qr_{svc}_{i}", on_click=_send, args=(label,))

            typed = st.chat_input("Ketik pesan", disabled=demo_running, key="composer")
            if typed:
                _send(typed)
                st.rerun()


def render_chatbot_page() -> None:
    init_chat_state(st.session_state)
    demo_running = st.session_state.get("demo_running", False)

    left, right = st.columns([1, 1.15], gap="large")
    with left:
        _side_panel(demo_running)
    with right:
        _chat_panel(demo_running)

    if demo_running:
        step = st.session_state.get("demo_step", 0)
        if step < len(DEMO_PAK_BUDI_INPUTS):
            time.sleep(DEMO_DELAY_S)
            _send(DEMO_PAK_BUDI_INPUTS[step])
            st.session_state["demo_step"] = step + 1
        else:
            st.session_state["demo_running"] = False
        st.rerun()
