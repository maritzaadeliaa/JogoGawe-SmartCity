"""JogoGawe – prototipe chatbot warga dan dashboard Disperinaker Kota Surabaya."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from utils.data_generator import ensure_data_files
from utils.ui_components import load_css
from views import nav
from views.chatbot_view import render_chatbot_page
from views.dashboard_view import render_dashboard_page
from views.landing_view import render_landing_page

ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="JogoGawe", page_icon=":material/work:", layout="wide")
st.logo(str(ROOT / "assets" / "logo.svg"), size="large")

ensure_data_files()
load_css(ROOT / "styles.css")
st.session_state.setdefault("auth_user", None)

nav.PAGES.update(
    beranda=st.Page(render_landing_page, title="Beranda", icon=":material/home:", default=True),
    chatbot=st.Page(render_chatbot_page, title="Chatbot warga", icon=":material/chat:", url_path="chatbot"),
    dashboard=st.Page(render_dashboard_page, title="Dashboard petugas", icon=":material/monitoring:", url_path="dashboard"),
)
st.navigation(list(nav.PAGES.values()), position="top").run()
