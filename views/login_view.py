"""Tampilan (2) Login Petugas dengan RBAC sederhana."""

from __future__ import annotations

import streamlit as st

from utils.constants import DUMMY_USERS
from utils.ui_components import render_demo_banner


def render_login_page() -> None:
    """Render halaman Login Petugas / Admin Disperinaker."""
    render_demo_banner()

    _, center_col, _ = st.columns([1, 1.6, 1])
    with center_col:
        st.markdown(
            """
            <div class="dash-header" style="margin-bottom:14px;">
                <div>
                    <h2 class="dash-title" style="font-size:20px;">Login Petugas Disperinaker</h2>
                    <p class="dash-subtitle">Akses terbatas untuk pemantauan indikator &amp; data rujukan warga</p>
                </div>
                <span class="tls-badge">🔒 Terenkripsi TLS (simulasi)</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        auth_user = st.session_state.get("auth_user")
        if auth_user:
            st.success(f"Anda sudah masuk sebagai **{auth_user['nama']}**.")
            st.markdown(
                f"""
                <div class="section-card" style="margin-top:8px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                        <span><b>Peran Aktif:</b> <span class="role-badge">{auth_user['role']}</span></span>
                        <span class="tls-badge">🔒 Terenkripsi TLS (simulasi)</span>
                    </div>
                    <div style="font-size:13px;color:#434750;">
                        • Username: <code>{auth_user['username']}</code><br>
                        • Wilayah: {auth_user['wilayah']}<br>
                        • Hak Unggah Katalog CSV/XLSX: <b>{'Ya' if auth_user['can_upload_csv'] else 'Tidak (Hanya Lihat & Unduh)'}</b>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.write("")
            if st.button("Keluar (Logout)", use_container_width=True):
                st.session_state["auth_user"] = None
                st.rerun()
            return

        with st.form("login_form"):
            username = st.text_input("Username", placeholder="petugas atau admin")
            password = st.text_input("Kata Sandi", type="password", placeholder="Masukkan kata sandi")
            submitted = st.form_submit_button("Masuk ke Dashboard", type="primary", use_container_width=True)

            if submitted:
                u_key = username.strip().lower()
                user_rec = DUMMY_USERS.get(u_key)
                if user_rec and user_rec["password"] == password:
                    st.session_state["auth_user"] = {
                        "username": u_key,
                        "nama": user_rec["nama"],
                        "role": user_rec["role"],
                        "wilayah": user_rec["wilayah"],
                        "can_upload_csv": user_rec["can_upload_csv"],
                    }
                    st.success(f"Login berhasil! Peran aktif: {user_rec['role']}. Silakan buka menu Dashboard Disperinaker di sidebar.")
                    st.rerun()
                else:
                    st.error("Username atau kata sandi salah.")

        st.markdown(
            """
            <div class="section-card" style="font-size:12px;color:#434750;">
                <b>Akun Dummy untuk Demo:</b><br>
                • <code>petugas</code> / <code>petugas123</code> → Lihat dashboard &amp; unduh laporan<br>
                • <code>admin</code> / <code>admin123</code> → Lihat dashboard, unduh laporan, &amp; impor CSV/XLSX katalog
            </div>
            """,
            unsafe_allow_html=True,
        )
