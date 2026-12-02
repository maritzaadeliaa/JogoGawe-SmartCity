"""Potongan HTML untuk bagian UI yang tidak disediakan Streamlit."""

from __future__ import annotations

import base64
import html
from pathlib import Path

import streamlit as st

# Setiap layanan punya warna dan ikon sendiri, dipakai di beranda, chat, dan dashboard.
# (kunci, nama, ikon Material Symbols, warna utama, warna latar lembut, deskripsi)
SERVICES = [
    ("pelatihan", "Info pelatihan", "school", "#2563EB", "#E8F0FE",
     "Pelatihan vokasi per bidang, dengan durasi, biaya, dan kuota."),
    ("lowongan", "Lowongan kerja formal", "work", "#7C3AED", "#F1EAFE",
     "Disaring menurut bidang dan pendidikan terakhir."),
    ("bpjs", "Simulasi iuran BPJS (BPU)", "health_and_safety", "#D97706", "#FEF3E2",
     "Perkiraan iuran JKK dan JKM, lalu rujukan ke kanal resmi BPJS."),
    ("agen", "Bantuan agen RW", "diversity_3", "#E11D48", "#FDE8EE",
     "Minta agen RW datang mendampingi."),
]
SERVICE_BY_KEY = {s[0]: s for s in SERVICES}


def service_for_label(label: str) -> str | None:
    """Tebak layanan dari label tombol, untuk mewarnai tombol balasan cepat."""
    low = label.lower()
    if "pelatihan" in low:
        return "pelatihan"
    if "lowongan" in low:
        return "lowongan"
    if "bpjs" in low or "rujukan" in low:
        return "bpjs"
    if "agen" in low:
        return "agen"
    return None


def rupiah(value: int | float) -> str:
    """Format angka ke Rupiah gaya Indonesia, misal 24800 -> 'Rp 24.800'."""
    return f"Rp {int(value):,}".replace(",", ".")


def angka(value: int | float) -> str:
    """Format angka bulat dengan pemisah ribuan titik."""
    return f"{int(value):,}".replace(",", ".")


def persen(value: float) -> str:
    return f"{value:.1f}%".replace(".", ",")


def load_css(path: Path) -> None:
    st.html(f"<style>{path.read_text(encoding='utf-8')}</style>")


def _esc(value: object) -> str:
    return html.escape(str(value))


def icon(name: str, cls: str = "") -> str:
    return f'<span class="ms {cls}">{_esc(name)}</span>'


def icon_tile(name: str, color: str, bg: str, size: str = "") -> str:
    return f'<span class="jg-tile {size}" style="color:{color};background:{bg}">{icon(name)}</span>'


def page_header(eyebrow: str, title: str, subtitle: str = "") -> None:
    sub = f"<p>{_esc(subtitle)}</p>" if subtitle else ""
    st.html(
        f'<div class="jg-page-head"><div class="jg-eyebrow">{_esc(eyebrow)}</div>'
        f"<h1>{_esc(title)}</h1>{sub}</div>"
    )


def service_cards_html(compact: bool = False) -> str:
    cls = "jg-svc-grid compact" if compact else "jg-svc-grid"
    cards = "".join(
        f'<div class="jg-svc" style="--svc:{color};--svc-bg:{bg}">'
        f'{icon_tile(ic, color, bg)}<div class="jg-svc-num">0{i}</div>'
        f'<div class="jg-svc-name">{_esc(name)}</div><div class="jg-svc-desc">{_esc(desc)}</div></div>'
        for i, (_, name, ic, color, bg, desc) in enumerate(SERVICES, start=1)
    )
    return f'<div class="{cls}">{cards}</div>'


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------

def _pelatihan_html(item: dict) -> str:
    biaya = str(item.get("biaya", "Gratis"))
    tag_cls = "jg-tag" if biaya.lower() == "gratis" else "jg-tag jg-tag-neutral"
    _, _, ic, color, bg, _ = SERVICE_BY_KEY["pelatihan"]
    return (
        f'<div class="jg-item" style="--svc:{color}">'
        f'<div class="jg-item-top">{icon_tile(ic, color, bg, "sm")}'
        f'<div class="jg-item-main"><div class="jg-item-title">{_esc(item["nama"])}</div>'
        f'<div class="jg-item-sub">{icon("schedule")}{_esc(item["durasi"])}'
        f'<span class="sep"></span>{icon("group")}kuota {_esc(item["kuota"])}</div>'
        f'<div class="jg-item-sub">{icon("location_on")}{_esc(item["lokasi"])}</div></div>'
        f'<span class="{tag_cls}">{_esc(biaya)}</span></div></div>'
    )


def _lowongan_html(item: dict) -> str:
    kontrak = str(item.get("status", "")).replace("Formal ", "").strip("()")
    _, _, ic, color, bg, _ = SERVICE_BY_KEY["lowongan"]
    return (
        f'<div class="jg-item" style="--svc:{color}">'
        f'<div class="jg-item-top">{icon_tile(ic, color, bg, "sm")}'
        f'<div class="jg-item-main"><div class="jg-item-title">{_esc(item["posisi"])}</div>'
        f'<div class="jg-item-sub">{icon("apartment")}{_esc(item["perusahaan"])}</div>'
        f'<div class="jg-item-sub">{icon("location_on")}{_esc(item["lokasi"])}'
        f'<span class="sep"></span>{icon("school")}min. {_esc(item["pendidikan_min"])}</div>'
        f'<div class="jg-item-pay">{_esc(item["gaji"])}<span>/bulan</span></div></div>'
        f'<span class="jg-tag jg-tag-violet">{_esc(kontrak)}</span></div></div>'
    )


def _bpjs_html(item: dict) -> str:
    total = max(int(item["total"]), 1)
    jkk_pct = int(item["jkk"]) / total * 100
    return (
        '<div class="jg-item jg-fee">'
        f'<div class="jg-fee-label">{icon("health_and_safety")}Perkiraan iuran per bulan</div>'
        f'<div class="jg-fee-total">{rupiah(item["total"])}</div>'
        f'<div class="jg-fee-bar"><span style="width:{jkk_pct:.0f}%"></span></div>'
        f'<div class="jg-fee-row"><span><i class="dot jkk"></i>JKK · Jaminan Kecelakaan Kerja</span><span>{rupiah(item["jkk"])}</span></div>'
        f'<div class="jg-fee-row"><span><i class="dot jkm"></i>JKM · Jaminan Kematian</span><span>{rupiah(item["jkm"])}</span></div>'
        f'<div class="jg-fee-note">{icon("info")}{_esc(item["disclaimer"])}</div></div>'
    )


_CARD_RENDERERS = {"pelatihan": _pelatihan_html, "lowongan": _lowongan_html, "bpjs": _bpjs_html}


def _message_html(msg: dict) -> str:
    role = msg.get("role", "bot")
    text = _esc(msg.get("text", "")).replace("\n", "<br>")
    render_card = _CARD_RENDERERS.get(msg.get("card_type", ""))
    cards = "".join(render_card(c) for c in msg.get("cards") or []) if render_card else ""
    return (
        f'<div class="jg-msg jg-msg-{role}"><div>{text}</div>{cards}'
        f'<div class="jg-msg-time">{_esc(msg.get("time", ""))}</div></div>'
    )


TYPING_HTML = '<div class="jg-msg jg-msg-user jg-typing"><span></span><span></span><span></span></div>'


def chat_html(messages: list[dict], compact: bool = False, typing: bool = False) -> str:
    body = "".join(_message_html(m) for m in messages) + (TYPING_HTML if typing else "")
    body_cls = "jg-chat-body jg-chat-body-compact" if compact else "jg-chat-body"
    return (
        '<div class="jg-chat-head">'
        f'<span class="jg-chat-back">{icon("arrow_back")}</span>'
        '<div class="jg-chat-avatar">JG</div>'
        '<div class="jg-chat-id"><div class="jg-chat-name">JogoGawe '
        f'<span class="jg-verified">{icon("verified")}</span></div>'
        '<div class="jg-chat-status">Layanan kerja Disperinaker Surabaya</div></div>'
        f'<span class="jg-chat-actions">{icon("more_vert")}</span></div>'
        f'<div class="{body_cls}"><div class="jg-chat-stack">'
        '<div class="jg-chat-day">Hari ini</div>'
        f"{body}</div></div>"
    )


def chat_transcript(messages: list[dict], compact: bool = False, typing: bool = False) -> None:
    """Header chat dan riwayat pesan. Tombol & input dirender oleh Streamlit di bawahnya."""
    st.html(chat_html(messages, compact=compact, typing=typing))


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

def _svg_img(svg: str, cls: str) -> str:
    """st.html membuang <svg> inline, jadi SVG dikirim sebagai gambar data URI."""
    if "xmlns" not in svg:
        svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    data = base64.b64encode(svg.encode()).decode()
    return f'<img class="{cls}" alt="" src="data:image/svg+xml;base64,{data}">'


def sparkline_svg(values: list[float], color: str, width: int = 240, height: int = 48) -> str:
    """Garis tren kecil dengan area berwarna di bawahnya."""
    if len(values) < 2:
        return ""
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    step = width / (len(values) - 1)
    pts = [(i * step, height - 4 - (v - lo) / span * (height - 10)) for i, v in enumerate(values)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"0,{height} {line} {width},{height}"
    gid = "spark" + color.strip("#")
    return _svg_img(
        f'<svg viewBox="0 0 {width} {height}" width="{width}" height="{height}" preserveAspectRatio="none">'
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="0.22"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
        f'<polygon points="{area}" fill="url(#{gid})"/>'
        f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>',
        "jg-spark",
    )


def kpi_card(label: str, value: int, prev: int, color: str, bg: str, icon_name: str, history: list[float]) -> None:
    diff = value - prev
    if prev > 0:
        pct = persen(abs(diff) / prev * 100)
        up = diff >= 0
        sign = "+" if up else "−"
        delta = (
            f'<span class="jg-delta {"up" if up else "down"}">{icon("trending_up" if up else "trending_down")}'
            f'{sign}{pct}</span><span class="jg-delta-text">{sign}{angka(abs(diff))} dari bulan lalu</span>'
        )
    else:
        delta = '<span class="jg-delta-text">Belum ada data bulan sebelumnya</span>'
    st.html(
        f'<div class="jg-kpi" style="--kpi:{color}">'
        f'<div class="jg-kpi-top">{icon_tile(icon_name, color, bg)}<div class="jg-kpi-label">{_esc(label)}</div></div>'
        f'<div class="jg-kpi-value">{angka(value)}</div>'
        f'<div class="jg-kpi-delta">{delta}</div>'
        f"{sparkline_svg(history, color)}</div>"
    )


def ring_card(title: str, pct: float, caption: str, color: str, help_text: str) -> None:
    """Kartu dengan cincin persentase (SVG) untuk angka konversi."""
    r = 34
    c = 2 * 3.14159 * r
    filled = max(0.0, min(pct, 100.0)) / 100 * c
    st.html(
        '<div class="jg-ring-card"><div class="jg-ring">'
        + _svg_img(
            f'<svg viewBox="0 0 84 84" width="84" height="84">'
            f'<circle cx="42" cy="42" r="{r}" fill="none" stroke="#EDF1F5" stroke-width="9"/>'
            f'<circle cx="42" cy="42" r="{r}" fill="none" stroke="{color}" stroke-width="9" stroke-linecap="round" '
            f'stroke-dasharray="{filled:.1f} {c:.1f}" transform="rotate(-90 42 42)"/></svg>',
            "jg-ring-img",
        )
        + f'<span class="jg-ring-value">{persen(pct)}</span></div>'
        f'<div><div class="jg-ring-title">{_esc(title)}</div>'
        f'<div class="jg-ring-caption">{_esc(caption)}</div>'
        f'<div class="jg-ring-help">{_esc(help_text)}</div></div></div>'
    )


def status_breakdown(counts: list[tuple[str, int, str]], title: str, caption: str) -> None:
    """Satu batang bertumpuk + legenda untuk sebaran status."""
    total = sum(n for _, n, _ in counts) or 1
    bar = "".join(
        f'<span style="width:{n / total * 100:.1f}%;background:{c}" title="{_esc(s)}: {n}"></span>'
        for s, n, c in counts if n
    )
    legend = "".join(
        f'<div class="jg-legend-row"><i style="background:{c}"></i><span>{_esc(s)}</span>'
        f"<b>{angka(n)}</b><em>{persen(n / total * 100)}</em></div>"
        for s, n, c in counts
    )
    st.html(
        f'<div class="jg-status-card"><div class="jg-ring-title">{_esc(title)}</div>'
        f'<div class="jg-ring-caption">{_esc(caption)}</div>'
        f'<div class="jg-stack-bar">{bar}</div>{legend}</div>'
    )


def note(text: str, icon_name: str = "info") -> None:
    st.html(f'<p class="jg-note">{icon(icon_name)}<span>{_esc(text)}</span></p>')
