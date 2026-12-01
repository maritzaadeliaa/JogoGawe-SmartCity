"""Aplikasi utama JogoGawe — Prototype Chatbot & Dashboard Disperinaker Kota Surabaya."""

from __future__ import annotations

import importlib
from pathlib import Path
import streamlit as st

from utils import ui_components
from utils.data_generator import ensure_data_files
from views import chatbot_view, dashboard_view, login_view

importlib.reload(ui_components)
importlib.reload(chatbot_view)
importlib.reload(login_view)
importlib.reload(dashboard_view)

st.set_page_config(
    page_title="JogoGawe — Disperinaker Surabaya",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Pastikan data dummy lokal tersedia dan muat CSS custom
ensure_data_files()
css_file = Path(__file__).resolve().parent / "styles.css"
ui_components.load_custom_css(str(css_file))

if "auth_user" not in st.session_state:
    st.session_state["auth_user"] = None
if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Simulasi Chatbot"

PAGES = ["Simulasi Chatbot", "Login Petugas", "Dashboard Disperinaker"]


def _set_page(target: str) -> None:
    st.session_state["active_page"] = target


# Sidebar Navigasi
with st.sidebar:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:10px;padding-bottom:10px;border-bottom:1px solid #C3C6D2;margin-bottom:10px;">
            <div style="width:36px;height:36px;border-radius:8px;background:#1F4E8C;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;">JG</div>
            <div>
                <div style="font-family:'Archivo',sans-serif;font-weight:700;font-size:17px;color:#1F4E8C;line-height:1.1;">JogoGawe</div>
                <div style="font-family:'Lato',sans-serif;font-size:11px;color:#434750;">Disperinaker Surabaya</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_sidebar = st.radio(
        "Menu Aplikasi",
        PAGES,
        index=PAGES.index(st.session_state["active_page"]),
    )
    if selected_sidebar != st.session_state["active_page"]:
        st.session_state["active_page"] = selected_sidebar
        st.rerun()

    st.divider()
    auth_user = st.session_state.get("auth_user")
    if auth_user:
        st.markdown(
            f"""
            <div style="background:#F3F3F9;border:1px solid #C3C6D2;border-radius:8px;padding:10px;font-size:12px;">
                <div><b>{auth_user['nama']}</b></div>
                <div style="color:#434750;margin-bottom:6px;">{auth_user['wilayah']}</div>
                <span class="role-badge">Peran: {auth_user['role']}</span>
                <div style="margin-top:6px;">
                    <span class="tls-badge" style="font-size:11px;">🔒 Terenkripsi TLS (simulasi)</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.caption("Status: Belum login (akses publik hanya ke Simulasi Chatbot).")

# Navigasi cepat di atas halaman (tetap terlihat meski sidebar ditutup / di mobile)
nav_cols = st.columns(3)
for idx, p_name in enumerate(PAGES):
    is_active = st.session_state["active_page"] == p_name
    with nav_cols[idx]:
        st.button(
            p_name,
            key=f"top_nav_{p_name}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
            on_click=_set_page,
            args=(p_name,),
        )

page = st.session_state["active_page"]

# Routing halaman
if page == "Simulasi Chatbot":
    chatbot_view.render_chatbot_page()
elif page == "Login Petugas":
    login_view.render_login_page()
elif page == "Dashboard Disperinaker":
    dashboard_view.render_dashboard_page()
