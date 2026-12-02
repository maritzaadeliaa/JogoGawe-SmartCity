"""Buat hash kata sandi untuk .streamlit/secrets.toml.

Pemakaian (dari folder proyek):
    python scripts/hash_password.py
"""

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils.auth import hash_password  # noqa: E402

pw = getpass.getpass("Kata sandi baru: ")
if pw != getpass.getpass("Ulangi: "):
    sys.exit("Kata sandi tidak sama.")
if len(pw) < 10:
    sys.exit("Minimal 10 karakter.")
print(f'password_hash = "{hash_password(pw)}"')
