"""Form login petugas Disperinaker."""

from __future__ import annotations

import time

import streamlit as st

from utils.auth import authenticate, configured_users
from utils.ui_components import icon, page_header

MAX_ATTEMPTS = 5
COOLDOWN_S = 60

BRAND_POINTS = [
    ("monitoring", "Tiga indikator kinerja yang dihitung terpisah"),
    ("visibility_off", "Nama dan nomor HP warga tampil tersamar"),
    ("admin_panel_settings", "Akses dibedakan untuk petugas dan admin"),
]


def logout() -> None:
    st.session_state["auth_user"] = None


def _locked_for() -> int:
    until = st.session_state.get("login_locked_until", 0)
    return max(0, int(until - time.time()))


def _brand_panel() -> None:
    points = "".join(f"<li>{icon(ic)}<span>{text}</span></li>" for ic, text in BRAND_POINTS)
    st.html(
        '<div class="jg-login-brand">'
        f'<div class="jg-eyebrow">{icon("shield_lock")}Khusus petugas Disperinaker</div>'
        "<h2>Dashboard ketenagakerjaan Tambaksari</h2>"
        "<p>Dashboard berisi data rujukan warga, jadi hanya petugas yang punya akun yang bisa membukanya.</p>"
        f"<ul>{points}</ul></div>"
    )


def _form() -> None:
    page_header("Masuk", "Selamat datang kembali", "Gunakan akun yang diberikan admin Disperinaker.")

    if not configured_users():
        st.warning(
            "Belum ada akun petugas. Salin `.streamlit/secrets.example.toml` menjadi "
            "`.streamlit/secrets.toml`, lalu isi hash kata sandi dari `python scripts/hash_password.py`."
        )
        return

    wait = _locked_for()
    with st.form("login_form", border=False):
        username = st.text_input("Username", autocomplete="username")
        password = st.text_input("Kata sandi", type="password", autocomplete="current-password")
        submitted = st.form_submit_button(
            "Masuk", icon=":material/login:", type="primary", width="stretch", disabled=wait > 0
        )

    if wait > 0:
        st.error(f"Terlalu banyak percobaan gagal. Coba lagi dalam {wait} detik.")
        return

    if submitted:
        user = authenticate(username, password)
        if user:
            st.session_state["login_failures"] = 0
            st.session_state["auth_user"] = user
            st.rerun()

        failures = st.session_state.get("login_failures", 0) + 1
        st.session_state["login_failures"] = failures
        if failures >= MAX_ATTEMPTS:
            st.session_state["login_failures"] = 0
            st.session_state["login_locked_until"] = time.time() + COOLDOWN_S
            st.rerun()
        st.error("Username atau kata sandi salah.")

    st.caption("Lupa kata sandi atau belum punya akun? Hubungi admin Disperinaker.")


def render_login_form() -> None:
    with st.container(key="login_shell"):
        left, right = st.columns([1, 1.05])
        with left, st.container(key="login_brand"):
            _brand_panel()
        with right, st.container(key="login_form"):
            _form()
