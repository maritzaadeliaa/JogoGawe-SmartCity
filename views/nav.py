"""Daftar halaman, diisi app.py, supaya halaman lain bisa memanggil st.switch_page."""

from __future__ import annotations

import streamlit as st

PAGES: dict[str, st.Page] = {}


def go(name: str) -> None:
    st.switch_page(PAGES[name])
