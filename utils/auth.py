"""Login petugas: akun dibaca dari st.secrets, kata sandi disimpan sebagai hash PBKDF2.

Format .streamlit/secrets.toml (file ini tidak ikut git):

    [users.petugas]
    nama = "Rina Wulandari"
    role = "Petugas"
    wilayah = "Kec. Tambaksari"
    can_upload_csv = false
    password_hash = "pbkdf2_sha256$600000$<salt-hex>$<hash-hex>"

Buat hash baru dengan: python scripts/hash_password.py
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

import streamlit as st

ALGO = "pbkdf2_sha256"
ITERATIONS = 600_000


def hash_password(password: str, *, iterations: int = ITERATIONS) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)
    return f"{ALGO}${iterations}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iterations, salt_hex, hash_hex = stored.split("$")
    except ValueError:
        return False
    if algo != ALGO:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations))
    return hmac.compare_digest(digest.hex(), hash_hex)


def configured_users() -> dict:
    """Akun dari st.secrets['users']; dict kosong kalau belum dikonfigurasi."""
    try:
        return {k: dict(v) for k, v in st.secrets.get("users", {}).items()}
    except FileNotFoundError:
        return {}


def authenticate(username: str, password: str) -> dict | None:
    """Kembalikan data akun (tanpa hash) kalau cocok, selain itu None."""
    key = username.strip().lower()
    user = configured_users().get(key)
    if not user or not verify_password(password, str(user.get("password_hash", ""))):
        return None
    return {
        "username": key,
        "nama": user.get("nama", key),
        "role": user.get("role", "Petugas"),
        "wilayah": user.get("wilayah", ""),
        "can_upload_csv": bool(user.get("can_upload_csv", False)),
    }
