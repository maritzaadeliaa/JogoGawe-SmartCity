"""Tampilan (3) Dashboard Disperinaker Kota Surabaya."""

from __future__ import annotations

import altair as alt
import pandas as pd
import streamlit as st

from utils.constants import PILOT_RWS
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
from utils.ui_components import render_demo_banner, render_metric_card, render_raw_html


def _pct_change(current: int, prev: int) -> float:
    if prev <= 0:
        return 0.0
    return ((current - prev) / prev) * 100.0


def render_dashboard_page() -> None:
    """Render halaman Dashboard Disperinaker (terkunci sebelum login)."""
    render_demo_banner()

    auth_user = st.session_state.get("auth_user")
    if not auth_user:
        st.warning("Akses Dashboard Disperinaker dibatasi. Silakan masuk terlebih dahulu melalui menu **Login Petugas** di sidebar.")
        return

    # Header Dashboard
    render_raw_html(
        f"""
        <div class="dash-header">
            <div>
                <h1 class="dash-title">JogoGawe — Dashboard Disperinaker Kota Surabaya</h1>
                <p class="dash-subtitle">
                    Pemantauan terpisah: pelatihan vokasi, penempatan kerja formal, dan kepesertaan jaminan sosial (Kec. Tambaksari).
                </p>
            </div>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
                <span class="role-badge">Peran: {auth_user['role']} ({auth_user['nama']})</span>
                <span class="tls-badge">🔒 Terenkripsi TLS (simulasi)</span>
            </div>
        </div>
        """
    )

    df_bulanan = load_statistik_bulanan()
    df_rw = load_statistik_rw()
    df_rujukan = load_rujukan_bpjs()
    df_pendampingan = load_pendampingan()

    latest = df_bulanan.iloc[-1]
    prev = df_bulanan.iloc[-2]

    # Tambahan real-time dari rujukan baru yang masuk selama sesi demo
    extra_rujukan = max(0, len(df_rujukan) - 40)
    total_pelatihan = int(latest["peserta_pelatihan"])
    total_penempatan = int(latest["penempatan_formal"])
    total_jamsos = int(latest["pekerja_jaminan_sosial"]) + extra_rujukan

    delta_pelatihan = _pct_change(total_pelatihan, int(prev["peserta_pelatihan"]))
    delta_penempatan = _pct_change(total_penempatan, int(prev["penempatan_formal"]))
    delta_jamsos = _pct_change(total_jamsos, int(prev["pekerja_jaminan_sosial"]))

    # 1. Tiga Kartu Indikator TERPISAH
    c1, c2, c3 = st.columns(3)
    with c1:
        render_metric_card(
            "Jumlah Peserta Pelatihan",
            total_pelatihan,
            delta_pelatihan,
            "#1F4E8C",
            "school",
        )
    with c2:
        render_metric_card(
            "Jumlah Penempatan Kerja Formal",
            total_penempatan,
            delta_penempatan,
            "#157347",
            "work",
        )
    with c3:
        render_metric_card(
            "Jumlah Pekerja Tercatat Memiliki Jaminan Sosial",
            total_jamsos,
            delta_jamsos,
            "#B45309",
            "verified_user",
        )

    st.caption(
        "Catatan kebijakan: Status jaminan sosial (BPJS Ketenagakerjaan BPU/PU) TIDAK disamakan dengan status kerja formal. "
        "Ketiga indikator dipantau secara terpisah."
    )

    # 2. Konversi Sederhana + Tombol Unduh Laporan Bulanan
    conv_pelatihan_kerja = (total_penempatan / total_pelatihan * 100.0) if total_pelatihan else 0.0
    total_simulasi = int(latest["simulasi_iuran"]) + extra_rujukan
    conv_simulasi_rujukan = (len(df_rujukan) / total_simulasi * 100.0) if total_simulasi else 0.0

    k1, k2, k3 = st.columns([1.2, 1.2, 1.0])
    with k1:
        st.metric(
            "Konversi Pelatihan → Penempatan Kerja",
            f"{conv_pelatihan_kerja:.1f}%",
            f"{total_penempatan} dari {total_pelatihan} peserta",
        )
    with k2:
        st.metric(
            "Konversi Simulasi Iuran → Rujukan BPJS",
            f"{conv_simulasi_rujukan:.1f}%",
            f"{len(df_rujukan)} rujukan tercatat",
        )
    with k3:
        st.write("")
        csv_laporan = df_bulanan.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="⬇ Unduh Laporan Bulanan (CSV)",
            data=csv_laporan,
            file_name="laporan_bulanan_jogogawe_tambaksari.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True,
        )

    st.divider()

    # 3. Grafik Tren 10 Bulan & Grafik Batang Sebaran per RW
    g_left, g_right = st.columns([1.35, 1.0])

    with g_left:
        st.subheader("Tren 10 Bulan Terakhir (Feb – Nov 2026)")
        df_melt = df_bulanan.melt(
            id_vars=["bulan_kode", "bulan_label"],
            value_vars=["peserta_pelatihan", "penempatan_formal", "pekerja_jaminan_sosial"],
            var_name="Indikator",
            value_name="Jumlah",
        )
        label_map = {
            "peserta_pelatihan": "Peserta Pelatihan",
            "penempatan_formal": "Penempatan Kerja Formal",
            "pekerja_jaminan_sosial": "Jaminan Sosial",
        }
        df_melt["Indikator"] = df_melt["Indikator"].map(label_map)
        month_order = df_bulanan["bulan_label"].tolist()

        line_chart = (
            alt.Chart(df_melt)
            .mark_line(point=True, strokeWidth=2.5)
            .encode(
                x=alt.X("bulan_label:N", sort=month_order, title="Bulan"),
                y=alt.Y("Jumlah:Q", title="Jumlah Warga"),
                color=alt.Color(
                    "Indikator:N",
                    scale=alt.Scale(
                        domain=["Peserta Pelatihan", "Penempatan Kerja Formal", "Jaminan Sosial"],
                        range=["#1F4E8C", "#157347", "#B45309"],
                    ),
                    legend=alt.Legend(orient="top"),
                ),
                tooltip=["bulan_label", "Indikator", "Jumlah"],
            )
            .properties(height=290)
        )
        st.altair_chart(line_chart, use_container_width=True)

    with g_right:
        st.subheader("Sebaran per RW (Kec. Tambaksari)")
        df_rw_melt = df_rw.melt(
            id_vars=["rw"],
            value_vars=["peserta_pelatihan", "penempatan_formal", "pekerja_jaminan_sosial"],
            var_name="Indikator",
            value_name="Jumlah",
        )
        df_rw_melt["Indikator"] = df_rw_melt["Indikator"].map(label_map)

        bar_chart = (
            alt.Chart(df_rw_melt)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("rw:N", title="Wilayah RW", sort=PILOT_RWS),
                y=alt.Y("Jumlah:Q", title="Jumlah Warga"),
                xOffset="Indikator:N",
                color=alt.Color(
                    "Indikator:N",
                    scale=alt.Scale(
                        domain=["Peserta Pelatihan", "Penempatan Kerja Formal", "Jaminan Sosial"],
                        range=["#1F4E8C", "#157347", "#B45309"],
                    ),
                    legend=alt.Legend(orient="top"),
                ),
                tooltip=["rw", "Indikator", "Jumlah"],
            )
            .properties(height=290)
        )
        st.altair_chart(bar_chart, use_container_width=True)

    st.divider()

    # 3b. Statistik Interaksi Chatbot per Menu 1-4 (Agregat)
    st.subheader("Jumlah Interaksi Chatbot per Menu (Agregat)")
    df_menu = load_interaksi_menu()
    menu_chart = (
        alt.Chart(df_menu)
        .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5, color="#1F4E8C")
        .encode(
            x=alt.X("jumlah_interaksi:Q", title="Jumlah Interaksi"),
            y=alt.Y("menu_nama:N", title="Menu Layanan", sort=df_menu["menu_nama"].tolist()),
            tooltip=["menu_nama", "jumlah_interaksi"],
        )
        .properties(height=190)
    )
    st.altair_chart(menu_chart, use_container_width=True)

    st.divider()

    # 4. Tabel Rujukan BPJS (Nama & No HP dimasker) dengan Filter Bulan & RW
    st.subheader("Tabel Rujukan BPJS Ketenagakerjaan (Data Pribadi Dimasker)")
    f1, f2, f3 = st.columns(3)
    bulan_opts = ["Semua Bulan"] + sorted(df_rujukan["bulan_kode"].unique().tolist(), reverse=True)
    rw_opts = ["Semua RW"] + PILOT_RWS
    status_opts = ["Semua Status"] + sorted(df_rujukan["status"].unique().tolist())

    with f1:
        sel_bulan = st.selectbox("Filter Bulan", bulan_opts)
    with f2:
        sel_rw = st.selectbox("Filter RW", rw_opts)
    with f3:
        sel_status = st.selectbox("Filter Status", status_opts)

    filtered_rujukan = df_rujukan.copy()
    if sel_bulan != "Semua Bulan":
        filtered_rujukan = filtered_rujukan[filtered_rujukan["bulan_kode"] == sel_bulan]
    if sel_rw != "Semua RW":
        filtered_rujukan = filtered_rujukan[filtered_rujukan["rw"] == sel_rw]
    if sel_status != "Semua Status":
        filtered_rujukan = filtered_rujukan[filtered_rujukan["status"] == sel_status]

    st.dataframe(
        filtered_rujukan,
        use_container_width=True,
        hide_index=True,
        column_config={
            "kode_rujukan": "Kode Rujukan",
            "nama_warga": "Nama Warga (Masked)",
            "no_hp": "No. HP (Masked)",
            "rw": "Wilayah RW",
            "jenis_pekerjaan": "Jenis Pekerjaan",
            "estimasi_iuran": st.column_config.NumberColumn("Estimasi Iuran (Rp)", format="Rp %d"),
            "bulan_kode": "Bulan",
            "tanggal": "Tanggal",
            "status": "Status",
        },
    )

    with st.expander("Lihat Permintaan Pendampingan Agen RW (Tabel Terpisah)"):
        st.dataframe(df_pendampingan, use_container_width=True, hide_index=True)

    # 5. Khusus Admin: Unggah CSV/XLSX untuk Memperbarui Katalog
    if auth_user.get("can_upload_csv"):
        st.divider()
        st.subheader("Panel Admin: Perbarui Katalog Pelatihan / Lowongan (CSV / XLSX)")
        target_katalog = st.radio(
            "Pilih katalog yang akan diperbarui:",
            ["Katalog Pelatihan", "Katalog Lowongan Kerja Formal"],
            horizontal=True,
        )

        if target_katalog == "Katalog Pelatihan":
            required_cols = {"id", "nama", "bidang", "durasi", "biaya", "kuota", "lokasi"}
            target_path = PELATIHAN_CSV
            current_df = load_pelatihan()
        else:
            required_cols = {"id", "posisi", "perusahaan", "bidang", "pendidikan_min", "lokasi", "gaji", "status"}
            target_path = LOWONGAN_CSV
            current_df = load_lowongan()

        st.caption(f"Kolom wajib: `{', '.join(sorted(required_cols))}`")
        uploaded = st.file_uploader("Unggah file CSV atau XLSX", type=["csv", "xlsx"])

        if uploaded is not None:
            try:
                if uploaded.name.lower().endswith(".csv"):
                    new_df = pd.read_csv(uploaded)
                else:
                    new_df = pd.read_excel(uploaded)

                missing_cols = required_cols - set(new_df.columns)
                if missing_cols:
                    st.error(f"Validasi gagal. Kolom berikut tidak ditemukan: {', '.join(sorted(missing_cols))}")
                elif new_df.empty:
                    st.error("Validasi gagal. File unggahan kosong.")
                else:
                    st.success(f"Validasi kolom berhasil ({len(new_df)} baris). Pratinjau data:")
                    st.dataframe(new_df, use_container_width=True, hide_index=True)
                    if st.button("Simpan Pembaruan Katalog", type="primary"):
                        new_df.to_csv(target_path, index=False)
                        st.success(f"{target_katalog} berhasil diperbarui dan disimpan ke {target_path.name}!")
                        st.rerun()
            except Exception as exc:
                st.error(f"Gagal membaca file: {exc}")
        else:
            with st.expander(f"Pratinjau {target_katalog} Saat Ini"):
                st.dataframe(current_df, use_container_width=True, hide_index=True)
