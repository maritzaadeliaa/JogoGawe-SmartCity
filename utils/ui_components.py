"""Komponen UI HTML/CSS untuk meniru desain Stitch di Streamlit."""

from __future__ import annotations

import html
import streamlit as st
import streamlit.components.v1 as components


def load_custom_css(css_path: str = "styles.css") -> None:
    """Muat file styles.css ke dalam halaman Streamlit."""
    with open(css_path, "r", encoding="utf-8") as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _clean_html(raw: str) -> str:
    """Hapus indentasi berlebih agar Markdown Streamlit tidak menganggap HTML sebagai code block."""
    return "".join(line.strip() for line in raw.splitlines())


def render_raw_html(raw_html: str) -> None:
    """Render HTML murni menggunakan st.html jika tersedia, atau fallback ke st.markdown."""
    cleaned = _clean_html(raw_html)
    if hasattr(st, "html"):
        st.html(cleaned)
    else:
        st.markdown(cleaned, unsafe_allow_html=True)


_render_raw_html = render_raw_html


def render_demo_banner() -> None:
    """Tampilkan banner kecil DATA SIMULASI UNTUK DEMO di setiap halaman."""
    _render_raw_html(
        f"""
        <div class="demo-banner">
            <div class="demo-banner-left">
                <span class="demo-banner-tag">DATA SIMULASI UNTUK DEMO</span>
                <span>Wilayah Pilot: Kecamatan Tambaksari (RW 01, RW 02, RW 03) — Kota Surabaya</span>
            </div>
            <div class="demo-banner-right">Mode: Offline / Dummy Lokal</div>
        </div>
        """
    )


def _chat_header_html() -> str:
    """HTML header chatbot JogoGawe tanpa logo WhatsApp asli."""
    return _clean_html(
        """
        <div class="chat-header">
            <div class="chat-header-left">
                <div class="chat-avatar-wrap">
                    <div class="chat-avatar">
                        <span class="material-symbols-outlined">work_outline</span>
                    </div>
                    <span class="chat-online-dot" title="Bot aktif"></span>
                </div>
                <div>
                    <p class="chat-title">JogoGawe</p>
                    <p class="chat-subtitle">Asisten Kerja Surabaya • Online</p>
                </div>
            </div>
            <span class="material-symbols-outlined" style="color:#3E4A3D;">more_vert</span>
        </div>
        """
    )


def _format_cards_html(cards: list[dict], card_type: str) -> str:
    """Bangun HTML kartu pelatihan, lowongan, atau hasil BPJS di dalam bubble bot."""
    if not cards:
        return ""

    if card_type == "pelatihan":
        parts = []
        for item in cards:
            biaya = str(item.get("biaya", "Gratis"))
            badge_cls = "chat-badge-free" if biaya.lower() == "gratis" else "chat-badge-paid"
            parts.append(
                _clean_html(
                    f"""
                    <div class="chat-card">
                        <div class="chat-card-head">
                            <span class="chat-card-title">{html.escape(str(item['nama']))}</span>
                            <span class="{badge_cls}">{html.escape(biaya)}</span>
                        </div>
                        <div class="chat-card-meta">
                            <span>⏱ {html.escape(str(item['durasi']))}</span>
                            <span>👥 Kuota {html.escape(str(item['kuota']))}</span>
                            <span>📍 {html.escape(str(item['lokasi']))}</span>
                        </div>
                    </div>
                    """
                )
            )
        return "".join(parts)

    if card_type == "lowongan":
        parts = []
        for item in cards:
            parts.append(
                _clean_html(
                    f"""
                    <div class="chat-card">
                        <div class="chat-card-head">
                            <span class="chat-card-title">{html.escape(str(item['posisi']))}</span>
                            <span class="chat-badge-free">{html.escape(str(item['status']))}</span>
                        </div>
                        <div class="chat-card-meta">
                            <span>🏢 {html.escape(str(item['perusahaan']))}</span>
                            <span>🎓 Min. {html.escape(str(item['pendidikan_min']))}</span>
                            <span>💰 {html.escape(str(item['gaji']))}</span>
                            <span>📍 {html.escape(str(item['lokasi']))}</span>
                        </div>
                    </div>
                    """
                )
            )
        return "".join(parts)

    if card_type == "bpjs":
        item = cards[0]
        total_fmt = f"Rp {int(item['total']):,}".replace(",", ".")
        jkk_fmt = f"Rp {int(item['jkk']):,}".replace(",", ".")
        jkm_fmt = f"Rp {int(item['jkm']):,}".replace(",", ".")
        return _clean_html(
            f"""
            <div class="chat-card">
                <div style="font-size:12px;font-weight:600;color:#006B25;">Estimasi Iuran Bulanan (BPU)</div>
                <div class="bpjs-result-amount">{total_fmt}/bulan</div>
                <div style="font-size:12px;color:#3E4A3D;line-height:1.45;">
                    • <b>JKK</b> ({jkk_fmt}): Jaminan Kecelakaan Kerja, menanggung biaya medis &amp; santunan cedera kerja.<br>
                    • <b>JKM</b> ({jkm_fmt}): Jaminan Kematian, santunan tunai bagi ahli waris.
                </div>
                <div class="bpjs-disclaimer">{html.escape(str(item['disclaimer']))}</div>
            </div>
            """
        )

    return ""


def _icon_for_option(label: str) -> str:
    """Pilih ikon Material Symbols yang sesuai untuk tombol opsi di dalam bubble."""
    low = label.lower()
    if "pelatihan" in low:
        return "school"
    if "lowongan" in low:
        return "badge"
    if "bpjs" in low or "iuran" in low or "hitung" in low:
        return "calculate"
    if "agen" in low or "bantuan" in low:
        return "support_agent"
    if "kembali" in low or "menu" in low:
        return "arrow_back"
    if "rujukan" in low:
        return "assignment_turned_in"
    if "tidak" in low:
        return "cancel"
    if "setuju" in low:
        return "check_circle"
    if "rw " in low:
        return "location_on"
    return "chevron_right"


def _format_in_bubble_options(options: list[str]) -> str:
    """Render daftar tombol quick-reply di dalam bubble bot."""
    if not options:
        return ""
    btns = []
    for opt in options:
        icon = _icon_for_option(opt)
        esc = html.escape(opt)
        btns.append(
            f'<button type="button" class="in-bubble-btn" data-qr-label="{esc}">'
            f'<span class="material-symbols-outlined">{icon}</span>'
            f'<span>{esc}</span>'
            f'</button>'
        )
    return f'<div class="in-bubble-options">{"".join(btns)}</div>'


def render_chat_shell(
    messages: list[dict],
    quick_replies: list[str] | None = None,
    demo_running: bool = False,
) -> None:
    """Render seluruh bingkai chatbot (header + pesan + opsi di dalam bubble) dalam satu panggilan."""
    bubbles_html = [
        '<div class="chat-shell">',
        _chat_header_html(),
        '<div class="chat-body" id="jogogawe-chat-body">',
        '<div class="chat-date-divider"><span class="chat-date-pill">Hari ini</span></div>',
    ]

    last_bot_idx = -1
    for i, m in enumerate(messages):
        if m.get("role", "bot") == "bot":
            last_bot_idx = i

    for idx, msg in enumerate(messages):
        role = msg.get("role", "bot")
        text_html = html.escape(str(msg.get("text", ""))).replace("\n", "<br>")
        time_str = html.escape(str(msg.get("time", "09.15")))
        cards = msg.get("cards") or []
        card_type = msg.get("card_type", "")

        if role == "user":
            bubbles_html.append(
                _clean_html(
                    f"""
                    <div class="msg-row-user">
                        <div class="bubble-user">
                            <div>{text_html}</div>
                            <div class="msg-time"><span>{time_str}</span><span>✓✓</span></div>
                        </div>
                    </div>
                    """
                )
            )
        else:
            cards_html = _format_cards_html(cards, card_type)
            opts_html = ""
            if idx == last_bot_idx and quick_replies and not demo_running:
                opts_html = _format_in_bubble_options(quick_replies)
            bubbles_html.append(
                _clean_html(
                    f"""
                    <div class="msg-row-bot">
                        <div class="bot-mini-avatar">
                            <span class="material-symbols-outlined" style="font-size:16px;">smart_toy</span>
                        </div>
                        <div class="bubble-bot">
                            <div>{text_html}</div>
                            {cards_html}
                            {opts_html}
                            <div class="msg-time"><span>{time_str}</span></div>
                        </div>
                    </div>
                    """
                )
            )

    bubbles_html.append("</div></div>")
    _render_raw_html("".join(bubbles_html))
    # Auto-scroll ke pesan terbaru + hubungkan klik tombol di dalam bubble ke bridge Streamlit
    components.html(
        f"""
        <script>
        (function() {{
            try {{
                var doc = window.parent.document;
                var el = doc.getElementById('jogogawe-chat-body');
                if (el) {{
                    el.scrollTop = el.scrollHeight;
                }}
                var btns = doc.querySelectorAll('.in-bubble-btn');
                btns.forEach(function(b) {{
                    b.onclick = function() {{
                        var targetText = b.getAttribute('data-qr-label');
                        var stBtns = doc.querySelectorAll('button');
                        for (var i = 0; i < stBtns.length; i++) {{
                            if (stBtns[i].innerText && stBtns[i].innerText.trim() === targetText) {{
                                stBtns[i].click();
                                break;
                            }}
                        }}
                    }};
                }});
            }} catch (e) {{}}
        }})();
        </script>
        <!-- msg_count:{len(messages)}_{len(quick_replies or [])} -->
        """,
        height=0,
    )


def render_metric_card(title: str, value: int, delta_pct: float, accent_color: str, icon_name: str) -> None:
    """Render satu kartu indikator dashboard Disperinaker (terpisah antar indikator)."""
    val_fmt = f"{value:,}".replace(",", ".")
    delta_fmt = f"+{delta_pct:.1f}% vs bulan lalu".replace(".", ",")
    _render_raw_html(
        f"""
        <div class="metric-card">
            <div class="metric-label">
                <span>{html.escape(title)}</span>
                <span class="material-symbols-outlined" style="color:{accent_color};font-size:20px;">{icon_name}</span>
            </div>
            <div class="metric-value-row">
                <div class="metric-value">{val_fmt}</div>
                <span class="metric-delta">▲ {delta_fmt}</span>
            </div>
        </div>
        """
    )
