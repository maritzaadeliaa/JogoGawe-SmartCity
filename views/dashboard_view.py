"""Dashboard Disperinaker: tiga indikator terpisah, tren, rujukan, dan impor katalog."""

from __future__ import annotations

import html

import altair as alt
import pandas as pd
import streamlit as st

from utils.constants import PILOT_KECAMATAN, PILOT_RWS
from utils.data_generator import (
    LOWONGAN_CSV,
    PELATIHAN_CSV,
    load_interaksi_menu,
    load_lowongan,
    load_pelatihan,
    load_pendampingan,
    load_rujukan_bpjs,
    load_statistik_bulanan,
    load_statistik_rw,
)
from utils.ui_components import (
    SERVICES,
    angka,
    icon,
    icon_tile,
    kpi_card,
    note,
    ring_card,
    rupiah,
    status_breakdown,
)
from views.login_view import logout, render_login_form

BULAN = {
    "01": "Januari", "02": "Februari", "03": "Maret", "04": "April", "05": "Mei", "06": "Juni",
    "07": "Juli", "08": "Agustus", "09": "September", "10": "Oktober", "11": "November", "12": "Desember",
}

# kolom: (label, warna, warna lembut, ikon)
INDICATORS = {
    "peserta_pelatihan": ("Peserta pelatihan", "#2563EB", "#E8F0FE", "school"),
    "penempatan_formal": ("Penempatan kerja formal", "#0E7C66", "#E2F4EF", "work"),
    "pekerja_jaminan_sosial": ("Tercatat punya jaminan sosial", "#D97706", "#FEF3E2", "health_and_safety"),
}

STATUS_COLORS = {
    "Terdaftar": ("#0E7C66", "#E2F4EF"),
    "Proses Verifikasi": ("#D97706", "#FEF3E2"),
    "Menunggu Berkas": ("#64748B", "#EEF1F5"),
    "Dijadwalkan Agen RW": ("#0E7C66", "#E2F4EF"),
    "Menunggu Kontak Agen": ("#D97706", "#FEF3E2"),
}

CATALOG_COLUMNS = {
    "Katalog pelatihan": ({"id", "nama", "bidang", "durasi", "biaya", "kuota", "lokasi"}, PELATIHAN_CSV, load_pelatihan),
    "Katalog lowongan": (
        {"id", "posisi", "perusahaan", "bidang", "pendidikan_min", "lokasi", "gaji", "status"},
        LOWONGAN_CSV,
        load_lowongan,
    ),
}

# Label sumbu angka dengan pemisah ribuan titik (1.200, bukan 1,200)
ID_AXIS = alt.Axis(labelExpr="replace(format(datum.value, ','), /,/g, '.')")


def _bulan_nama(kode: str) -> str:
    tahun, bulan = kode.split("-")
    return f"{BULAN[bulan]} {tahun}"


def _style(chart: alt.Chart, height: int) -> alt.Chart:
    return (
        chart.properties(height=height)
        .configure(font="Plus Jakarta Sans", background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(grid=False, domainColor="#DCE2EA", tickColor="#DCE2EA", labelColor="#5B6779",
                        titleColor="#5B6779", labelFontSize=11)
        .configure_axisY(grid=True, gridColor="#EEF1F5", gridDash=[3, 3], domain=False, ticks=False)
    )


def _indicator_scale() -> alt.Scale:
    return alt.Scale(domain=[v[0] for v in INDICATORS.values()], range=[v[1] for v in INDICATORS.values()])


def _melt(df: pd.DataFrame, id_vars: list[str]) -> pd.DataFrame:
    out = df.melt(id_vars=id_vars, value_vars=list(INDICATORS), var_name="Indikator", value_name="Jumlah")
    out["Indikator"] = out["Indikator"].map({k: v[0] for k, v in INDICATORS.items()})
    return out


def _panel_head(ic: str, color: str, bg: str, title: str, subtitle: str, legend: bool = False) -> None:
    leg = ""
    if legend:
        leg = '<div class="jg-legend-inline">' + "".join(
            f'<span><i style="background:{c}"></i>{html.escape(lbl)}</span>' for lbl, c, _, _ in INDICATORS.values()
        ) + "</div>"
    st.html(
        f'<div class="jg-panel-head">{icon_tile(ic, color, bg, "sm")}<div><h3>{html.escape(title)}</h3>'
        f"<p>{html.escape(subtitle)}</p></div></div>{leg}"
    )


# ---------------------------------------------------------------------------
# Bagian-bagian dashboard
# ---------------------------------------------------------------------------

def _header(user: dict, bulanan: pd.DataFrame) -> None:
    periode = _bulan_nama(bulanan["bulan_kode"].iloc[-1])
    with st.container(key="dash_hero"):
        left, right = st.columns([3, 1.1], vertical_alignment="center")
        with left:
            st.html(
                '<div class="jg-page-head"><div class="jg-eyebrow">'
                f"{icon('monitoring')}Dashboard petugas</div>"
                "<h1>Ketenagakerjaan Tambaksari</h1>"
                "<p>Pantau pelatihan, penempatan kerja formal, dan kepesertaan jaminan sosial warga pilot.</p></div>"
                '<div class="jg-meta">'
                f"<span>{icon('location_on')}{PILOT_KECAMATAN} · {', '.join(PILOT_RWS)}</span>"
                f"<span>{icon('calendar_month')}Data terakhir {periode}</span>"
                f"<span>{icon('science')}Data simulasi</span></div>"
            )
        with right:
            with st.popover(f"{user['nama']}", icon=":material/account_circle:", width="stretch"):
                st.caption(f"{user['role']} · {user['wilayah']}")
                st.caption(f"Username: `{user['username']}`")
                st.button("Keluar", icon=":material/logout:", on_click=logout, width="stretch")
            st.download_button(
                "Laporan bulanan",
                data=bulanan.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"laporan_jogogawe_tambaksari_{bulanan['bulan_kode'].iloc[-1]}.csv",
                mime="text/csv",
                icon=":material/download:",
                width="stretch",
                help="CSV berisi semua bulan dan indikator.",
            )


def _kpis(bulanan: pd.DataFrame) -> None:
    latest, prev = bulanan.iloc[-1], bulanan.iloc[-2]
    for col, (key, (label, color, bg, ic)) in zip(st.columns(3), INDICATORS.items()):
        with col:
            kpi_card(label, int(latest[key]), int(prev[key]), color, bg, ic, bulanan[key].astype(float).tolist())
    st.write("")
    note(
        "Tiga angka ini dihitung terpisah. Pekerja yang tercatat punya jaminan sosial belum tentu bekerja formal, "
        "dan rujukan BPJS dari chatbot baru masuk hitungan setelah terdaftar resmi."
    )


def _conversions(bulanan: pd.DataFrame, rujukan: pd.DataFrame) -> None:
    latest = bulanan.iloc[-1]
    bulan_kode = latest["bulan_kode"]
    peserta, penempatan = int(latest["peserta_pelatihan"]), int(latest["penempatan_formal"])
    simulasi = int(latest["simulasi_iuran"])
    rujukan_bulan = int((rujukan["bulan_kode"] == bulan_kode).sum())

    c1, c2, c3 = st.columns(3)
    with c1:
        ring_card(
            "Pelatihan → penempatan",
            penempatan / peserta * 100 if peserta else 0,
            f"{angka(penempatan)} dari {angka(peserta)} peserta",
            "#0E7C66",
            f"Penempatan kerja formal dibagi peserta pelatihan, {_bulan_nama(bulan_kode)}.",
        )
    with c2:
        ring_card(
            "Simulasi iuran → rujukan",
            rujukan_bulan / simulasi * 100 if simulasi else 0,
            f"{angka(rujukan_bulan)} rujukan dari {angka(simulasi)} simulasi",
            "#D97706",
            f"Rujukan BPJS dibagi simulasi iuran, {_bulan_nama(bulan_kode)}.",
        )
    with c3:
        counts = rujukan["status"].value_counts()
        status_breakdown(
            [(s, int(counts.get(s, 0)), STATUS_COLORS.get(s, ("#94A3B8", ""))[0])
             for s in ["Terdaftar", "Proses Verifikasi", "Menunggu Berkas"]],
            "Status rujukan BPJS",
            f"Semua rujukan tercatat ({angka(len(rujukan))})",
        )


def _charts(bulanan: pd.DataFrame, per_rw: pd.DataFrame) -> None:
    first, last = _bulan_nama(bulanan["bulan_kode"].iloc[0]), _bulan_nama(bulanan["bulan_kode"].iloc[-1])
    left, right = st.columns([1.45, 1], gap="medium")

    with left, st.container(key="panel_trend"):
        _panel_head("show_chart", "#2563EB", "#E8F0FE", "Tren bulanan", f"{first} – {last}", legend=True)
        data = _melt(bulanan, ["bulan_kode", "bulan_label"])
        base = alt.Chart(data).encode(
            x=alt.X("bulan_label:N", sort=bulanan["bulan_label"].tolist(), title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Jumlah:Q", title=None, axis=ID_AXIS),
            color=alt.Color("Indikator:N", scale=_indicator_scale(), legend=None),
            tooltip=[alt.Tooltip("bulan_label:N", title="Bulan"), "Indikator:N", alt.Tooltip("Jumlah:Q", format=",")],
        )
        area = base.mark_area(opacity=0.07).encode(y=alt.Y("Jumlah:Q", stack=None, title=None, axis=ID_AXIS))
        chart = area + base.mark_line(strokeWidth=2.5) + base.mark_point(
            filled=True, size=40, stroke="white", strokeWidth=1.5, opacity=1
        )
        st.altair_chart(_style(chart, 290), width="stretch", theme=None)

    with right, st.container(key="panel_rw"):
        _panel_head("location_city", "#7C3AED", "#F1EAFE", "Sebaran per RW", "Akumulasi sejak awal pilot", legend=True)
        data = _melt(per_rw, ["rw"])
        chart = (
            alt.Chart(data)
            .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("rw:N", sort=PILOT_RWS, title=None, axis=alt.Axis(labelAngle=0)),
                xOffset=alt.XOffset("Indikator:N", sort=[v[0] for v in INDICATORS.values()]),
                y=alt.Y("Jumlah:Q", title=None, axis=ID_AXIS),
                color=alt.Color("Indikator:N", scale=_indicator_scale(), legend=None),
                tooltip=[alt.Tooltip("rw:N", title="RW"), "Indikator:N", alt.Tooltip("Jumlah:Q", format=",")],
            )
        )
        st.altair_chart(_style(chart, 290), width="stretch", theme=None)


def _menu_usage() -> None:
    df = load_interaksi_menu()
    svc_colors = [s[3] for s in SERVICES]
    df["menu"] = df["menu_nama"].str.replace(r"^\d\.\s*", "", regex=True)
    total = int(df["jumlah_interaksi"].sum())

    with st.container(key="panel_menu"):
        _panel_head("forum", "#E11D48", "#FDE8EE", "Pemakaian menu chatbot",
                    f"{angka(total)} kali menu dibuka, tanpa data pribadi")
        chart = (
            alt.Chart(df)
            .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6, height=24)
            .encode(
                x=alt.X("jumlah_interaksi:Q", title=None, axis=None),
                y=alt.Y("menu:N", sort=df["menu"].tolist(), title=None, axis=alt.Axis(labelLimit=0, labelFontSize=12)),
                color=alt.Color("menu:N", scale=alt.Scale(domain=df["menu"].tolist(), range=svc_colors), legend=None),
                tooltip=[alt.Tooltip("menu:N", title="Menu"), alt.Tooltip("jumlah_interaksi:Q", title="Interaksi", format=",")],
            )
        )
        text = chart.mark_text(align="left", dx=8, color="#0E1B2C", fontWeight=600).encode(
            text=alt.Text("jumlah_interaksi:Q", format=",")
        )
        st.altair_chart(_style(chart + text, 180), width="stretch", theme=None)


def _status_style(value: str) -> str:
    fg, bg = STATUS_COLORS.get(value, ("#5B6779", "#EEF1F5"))
    return f"color:{fg};background-color:{bg};font-weight:600"


def _tables(rujukan: pd.DataFrame, pendampingan: pd.DataFrame) -> None:
    rujukan = rujukan.assign(tanggal=pd.to_datetime(rujukan["tanggal"]))
    pendampingan = pendampingan.assign(tanggal=pd.to_datetime(pendampingan["tanggal"]))

    with st.container(key="panel_tables"):
        _panel_head("table_view", "#0E7C66", "#E2F4EF", "Data rujukan warga",
                    "Nama dan nomor HP disamarkan sejak dicatat. Data lengkap tidak disimpan di sistem ini.")

        tab_bpjs, tab_agen = st.tabs([f"Rujukan BPJS ({len(rujukan)})", f"Permintaan agen RW ({len(pendampingan)})"])

        with tab_bpjs:
            f1, f2, f3 = st.columns(3)
            bulan_opts = sorted(rujukan["bulan_kode"].unique(), reverse=True)
            sel_bulan = f1.selectbox("Bulan", ["Semua"] + bulan_opts,
                                     format_func=lambda k: k if k == "Semua" else _bulan_nama(k))
            sel_rw = f2.selectbox("RW", ["Semua"] + PILOT_RWS)
            sel_status = f3.selectbox("Status", ["Semua"] + sorted(rujukan["status"].unique()))

            view = rujukan
            if sel_bulan != "Semua":
                view = view[view["bulan_kode"] == sel_bulan]
            if sel_rw != "Semua":
                view = view[view["rw"] == sel_rw]
            if sel_status != "Semua":
                view = view[view["status"] == sel_status]

            shown = view.drop(columns=["bulan_kode"]).assign(estimasi_iuran=view["estimasi_iuran"].map(rupiah))
            st.dataframe(
                shown.style.map(_status_style, subset=["status"]),
                width="stretch",
                hide_index=True,
                column_config={
                    "kode_rujukan": "Kode",
                    "nama_warga": "Nama",
                    "no_hp": "No. HP",
                    "rw": "RW",
                    "jenis_pekerjaan": "Pekerjaan",
                    "estimasi_iuran": "Estimasi iuran",
                    "tanggal": st.column_config.DateColumn("Tanggal", format="D MMM YYYY"),
                    "status": "Status",
                },
            )
            st.download_button(
                f"Unduh {len(view)} baris (CSV)",
                data=view.to_csv(index=False).encode("utf-8-sig"),
                file_name="rujukan_bpjs_tambaksari.csv",
                mime="text/csv",
                icon=":material/download:",
            )

        with tab_agen:
            st.dataframe(
                pendampingan.style.map(_status_style, subset=["status"]),
                width="stretch",
                hide_index=True,
                column_config={
                    "kode_tiket": "Tiket",
                    "rw": "RW",
                    "nama_warga": "Nama",
                    "kebutuhan": "Kebutuhan",
                    "tanggal": st.column_config.DateColumn("Tanggal", format="D MMM YYYY"),
                    "status": "Status",
                },
            )


def _admin_import() -> None:
    with st.container(key="panel_admin"):
        _panel_head("upload_file", "#7C3AED", "#F1EAFE", "Impor katalog",
                    "Khusus admin. File baru menggantikan seluruh isi katalog yang dipilih, dan chatbot langsung memakainya.")

        target = st.segmented_control("Katalog", list(CATALOG_COLUMNS), default="Katalog pelatihan",
                                      label_visibility="collapsed")
        if target is None:
            return
        required, path, loader = CATALOG_COLUMNS[target]
        st.caption("Kolom wajib: " + ", ".join(f"`{c}`" for c in sorted(required)))

        uploaded = st.file_uploader("File CSV atau XLSX", type=["csv", "xlsx"], key=f"upload_{target}")
        if uploaded is None:
            with st.expander(f"Isi {target.lower()} saat ini ({len(loader())} baris)"):
                st.dataframe(loader(), width="stretch", hide_index=True)
            return

        try:
            new_df = pd.read_csv(uploaded) if uploaded.name.lower().endswith(".csv") else pd.read_excel(uploaded)
        except Exception as exc:  # noqa: BLE001 – tampilkan pesan apa pun dari parser ke admin
            st.error(f"File tidak bisa dibaca: {exc}")
            return

        missing = required - set(new_df.columns)
        if missing:
            st.error("Kolom berikut tidak ada: " + ", ".join(sorted(missing)))
            return
        if new_df.empty:
            st.error("File tidak berisi baris data.")
            return

        st.dataframe(new_df, width="stretch", hide_index=True)
        if st.button(f"Ganti {target.lower()} dengan {len(new_df)} baris ini", type="primary"):
            new_df.to_csv(path, index=False)
            st.success(f"{target} diperbarui ({len(new_df)} baris).")


def render_dashboard_page() -> None:
    user = st.session_state.get("auth_user")
    if not user:
        render_login_form()
        return

    bulanan = load_statistik_bulanan()
    rujukan = load_rujukan_bpjs()

    _header(user, bulanan)
    st.write("")
    _kpis(bulanan)
    st.write("")
    _conversions(bulanan, rujukan)
    st.write("")
    _charts(bulanan, load_statistik_rw())
    st.write("")
    _menu_usage()
    st.write("")
    _tables(rujukan, load_pendampingan())

    if user.get("can_upload_csv"):
        st.write("")
        _admin_import()
