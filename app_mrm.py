import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="Dashboard Keuangan MRM",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS (TAMPILAN ESTETIK & MODERN)
# ==========================================
st.markdown("""
<style>
    /* Latar belakang utama yang bersih */
    .stApp {
        background-color: #F4F6F9;
    }

    /* Styling Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0F172A;
    }
    [data-testid="stSidebar"] * {
        color: #E2E8F0 !important;
    }
    [data-testid="stSidebar"] .stRadio > div {
        gap: 6px;
    }

    /* Header Banner Eksekutif */
    .hero-banner {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A5F 60%, #0D9488 100%);
        padding: 24px 28px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.12);
    }
    .hero-title {
        font-size: 28px;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-subtitle {
        font-size: 14px;
        color: #CBD5E1;
        margin-top: 6px;
        margin-bottom: 0;
    }

    /* Kartu KPI Estetik */
    .kpi-card {
        background: #FFFFFF;
        padding: 20px 22px;
        border-radius: 14px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
        border: 1px solid #E2E8F0;
        border-left: 5px solid #0D9488;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        margin-bottom: 12px;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
    }
    .kpi-card.navy { border-left-color: #1E3A5F; }
    .kpi-card.amber { border-left-color: #D97706; }
    .kpi-card.teal { border-left-color: #0D9488; }
    .kpi-card.rose { border-left-color: #E11D48; }

    .kpi-label {
        font-size: 13px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 24px;
        font-weight: 700;
        color: #0F172A;
        margin: 0;
    }
    .kpi-badge {
        display: inline-block;
        margin-top: 8px;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }
    .badge-green { background-color: #CCFBF1; color: #0F766E; }
    .badge-amber { background-color: #FEF3C7; color: #B45309; }
    .badge-blue  { background-color: #E0F2FE; color: #0369A1; }

    /* Card Wrapper untuk Grafik & Tabel */
    .section-card {
        background: #FFFFFF;
        padding: 20px 22px;
        border-radius: 14px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
        margin-bottom: 18px;
    }
    .section-title {
        font-size: 17px;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 14px;
    }
</style>
""", unsafe_allow_html=True)

# Helper untuk membuat KPI Card
def render_kpi(label, value, badge_text, badge_class="badge-green", accent="teal"):
    st.markdown(f"""
    <div class="kpi-card {accent}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <span class="kpi-badge {badge_class}">{badge_text}</span>
    </div>
    """, unsafe_allow_html=True)

# ==========================================
# HEADER BANNER
# ==========================================
st.markdown("""
<div class="hero-banner">
    <p class="hero-title">📊 Dashboard Monitoring Keuangan MRM</p>
    <p class="hero-subtitle">Laporan Eksekutif Terpadu • Basis Data: NERACA_08122026.xlsx • Akrual & Arus Kas</p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR NAVIGASI
# ==========================================
st.sidebar.markdown("### 🗂️ Menu Navigasi")
menu = st.sidebar.radio(
    "Pilih Halaman:",
    [
        "Ringkasan Eksekutif",
        "Neraca Keuangan (Balance)",
        "Kontrol Piutang & Bagi Hasil",
        "Arus Kas Bulanan",
        "Monitoring Petty Cash"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📂 Upload Excel Terbaru")
uploaded_file = st.sidebar.file_uploader("NERACA_08122026.xlsx", type=["xlsx"])
st.sidebar.caption("Status: **Online Lokal** • Port 8501")

# ==========================================
# DATA UTAMA (Dari NERACA_08122026.xlsx)
# ==========================================
TOTAL_ASET = 22_131_351        # dalam ribuan (Rp 22,13 M)
KAS_SDB = 6_250_560            # 340 USD @ Rp 18.384
KEWAJIBAN = 500_000            # Hutang Lain-lain - AX
EKUITAS = 21_631_351           # Kekayaan Bersih
PENDAPATAN_RUTIN = 165_000_000 # Rp penuh / bulan
PENGELUARAN_BULANAN = 56_550_000 # Rp penuh / bulan
SURPLUS_RUTIN = PENDAPATAN_RUTIN - PENGELUARAN_BULANAN

if "df_piutang" not in st.session_state:
    st.session_state.df_piutang = pd.DataFrame([
        {"Proyek": "Rivo v1", "Pokok (rb)": 300_000, "Bagi Hasil (rb)": 30_000, "Status": "Belum Cair"},
        {"Proyek": "Fay (Pak Romi)", "Pokok (rb)": 152_791, "Bagi Hasil (rb)": 33_868, "Status": "Belum Cair"},
        {"Proyek": "Rivo v2", "Pokok (rb)": 500_000, "Bagi Hasil (rb)": 50_000, "Status": "Belum Cair"},
        {"Proyek": "Bogor", "Pokok (rb)": 2_000_000, "Bagi Hasil (rb)": 880_000, "Status": "Belum Cair"},
    ])

df_pendapatan = pd.DataFrame([
    {"Sumber": "Trading Saqura", "Nominal": 6_000_000, "Jenis": "Rutin"},
    {"Sumber": "Sign", "Nominal": 34_000_000, "Jenis": "Rutin"},
    {"Sumber": "Yunita (Bintang)", "Nominal": 110_000_000, "Jenis": "Rutin"},
    {"Sumber": "Kos", "Nominal": 15_000_000, "Jenis": "Rutin"},
    {"Sumber": "Proyek Pak Rivo (v1)", "Nominal": 39_000_000, "Jenis": "Piutang"},
    {"Sumber": "Proyek Pak Romi / Fay", "Nominal": 33_868_800, "Jenis": "Piutang"},
])

df_pengeluaran = pd.DataFrame([
    {"Kelompok": "1. Rumah Tangga Utama", "Nominal": 11_300_000},
    {"Kelompok": "2. Bima Sena", "Nominal": 20_250_000},
    {"Kelompok": "3. Galaxy", "Nominal": 20_000_000},
    {"Kelompok": "4. Operasional & Kesehatan", "Nominal": 5_000_000},
])

if "df_petty" not in st.session_state:
    st.session_state.df_petty = pd.DataFrame([
        {"Tanggal": "2026-11-25", "Keterangan": "Top-up / Dana Masuk Petty Cash", "Kategori": "Pendanaan", "Masuk": 1_127_350, "Keluar": 0},
        {"Tanggal": "2026-11-28", "Keterangan": "Konsumsi Rapat & Operasional", "Kategori": "Konsumsi", "Masuk": 0, "Keluar": 120_000},
        {"Tanggal": "2026-12-05", "Keterangan": "Minuman & Snack Kantor", "Kategori": "Konsumsi", "Masuk": 0, "Keluar": 65_470},
        {"Tanggal": "2026-12-12", "Keterangan": "Air Galon & Keperluan Harian", "Kategori": "Konsumsi", "Masuk": 0, "Keluar": 40_000},
    ])

# ==========================================
# HALAMAN 1: RINGKASAN EKSEKUTIF
# ==========================================
if menu == "Ringkasan Eksekutif":
    piutang_belum_cair = st.session_state.df_piutang.loc[
        st.session_state.df_piutang["Status"] == "Belum Cair", "Bagi Hasil (rb)"
    ].sum()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi("Total Aset (Aktiva)", f"Rp {TOTAL_ASET/1_000_000:,.2f} M", "● Neraca Balance", "badge-green", "navy")
    with c2:
        render_kpi("Kas & SDB (340 USD)", f"Rp {KAS_SDB/1_000_000:,.2f} M", "Kurs @ Rp 18.384", "badge-blue", "teal")
    with c3:
        render_kpi("Piutang Bagi Hasil", f"Rp {piutang_belum_cair:,.0f} rb", "Menunggu Pencairan", "badge-amber", "amber")
    with c4:
        render_kpi("Surplus Kas Rutin / Bln", f"Rp {SURPLUS_RUTIN/1_000_000:,.2f} jt", "● Likuiditas Aman", "badge-green", "teal")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    col_kiri, col_kanan = st.columns([1.2, 1])
    with col_kiri:
        st.markdown('<div class="section-card"><div class="section-title">📈 Perbandingan Arus Kas Rutin Bulanan</div>', unsafe_allow_html=True)
        fig_arus = go.Figure(data=[
            go.Bar(
                x=["Pendapatan Rutin", "Pengeluaran", "Surplus Bersih"],
                y=[PENDAPATAN_RUTIN, PENGELUARAN_BULANAN, SURPLUS_RUTIN],
                text=[f"Rp {v/1_000_000:,.1f} jt" for v in [PENDAPATAN_RUTIN, PENGELUARAN_BULANAN, SURPLUS_RUTIN]],
                textposition="outside",
                marker_color=["#0D9488", "#E11D48", "#1E3A5F"],
                width=[0.5, 0.5, 0.5]
            )
        ])
        fig_arus.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, b=20, l=10, r=10),
            yaxis=dict(showgrid=True, gridcolor="#E2E8F0", title=""),
            xaxis=dict(title=""),
            height=340
        )
        st.plotly_chart(fig_arus, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_kanan:
        st.markdown('<div class="section-card"><div class="section-title">🍩 Komposisi Pengeluaran (Rp 56,55 jt)</div>', unsafe_allow_html=True)
        fig_pos = px.pie(
            df_pengeluaran,
            names="Kelompok",
            values="Nominal",
            hole=0.58,
            color_discrete_sequence=["#1E3A5F", "#0D9488", "#3B82F6", "#94A3B8"]
        )
        fig_pos.update_traces(textinfo="percent", textfont_size=13)
        fig_pos.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=10, b=10, l=10, r=10),
            legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
            height=340
        )
        st.plotly_chart(fig_pos, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# HALAMAN 2: NERACA KEUANGAN
# ==========================================
elif menu == "Neraca Keuangan (Balance)":
    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi("Total Aktiva (Aset)", f"Rp {TOTAL_ASET:,.0f} rb", "Basis Akrual", "badge-blue", "navy")
    with c2:
        render_kpi("Total Kewajiban", f"Rp {KEWAJIBAN:,.0f} rb", "Hutang Lain-lain", "badge-amber", "amber")
    with c3:
        render_kpi("Kekayaan Bersih (Ekuitas)", f"Rp {EKUITAS:,.0f} rb", "97,74% dari Aset", "badge-green", "teal")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="section-card"><div class="section-title">🏛️ AKTIVA (ASET) — Ribuan Rp</div>', unsafe_allow_html=True)
        df_aset = pd.DataFrame([
            ("Kas & SDB (340 USD)", 6_250_560),
            ("Saham Margin", 650_000),
            ("Saham Reguler", 150_000),
            ("Investasi - RF", 570_000),
            ("Investasi - AH", 500_000),
            ("Investasi - Bogor", 2_000_000),
            ("Investasi - Fay", 152_791),
            ("Investasi - Rivo", 500_000),
            ("Piutang Bagi Hasil - Rivo", 50_000),
            ("Big Four Property", 10_000_000),
            ("Cluster - AW", 1_000_000),
            ("Kuda (Neto setelah penyusutan)", 308_000),
            ("TOTAL AKTIVA", 22_131_351),
        ], columns=["Pos Aset", "Nilai (rb)"])
        st.dataframe(df_aset.style.format({"Nilai (rb)": "Rp {:,.0f}"}), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_b:
        st.markdown('<div class="section-card"><div class="section-title">⚖️ PASIVA (KEWAJIBAN & EKUITAS) — Ribuan Rp</div>', unsafe_allow_html=True)
        df_pasiva = pd.DataFrame([
            ("Hutang Lain-lain - AX", 500_000),
            ("Hutang Bank", 0),
            ("Kekayaan Bersih (Net Worth)", 21_631_351),
            ("TOTAL PASIVA", 22_131_351),
        ], columns=["Pos Pasiva", "Nilai (rb)"])
        st.dataframe(df_pasiva.style.format({"Nilai (rb)": "Rp {:,.0f}"}), use_container_width=True, hide_index=True)
        st.success("✅ **Status Keseimbangan Neraca:** SEIMBANG (BALANCE)")
        st.info("📌 **Rasio Keuangan Utama**\n• Current Ratio: **21,65x**\n• Cash Ratio: **12,50x**\n• Porsi Ekuitas thd Aset: **97,74%**")
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# HALAMAN 3: KONTROL PIUTANG & BAGI HASIL
# ==========================================
elif menu == "Kontrol Piutang & Bagi Hasil":
    st.markdown('<div class="section-card"><div class="section-title">🤝 Kontrol Pencairan Piutang & Bagi Hasil</div>', unsafe_allow_html=True)
    st.caption("Klik kolom **Status Pencairan** untuk mengubah status menjadi *Sudah Cair* — angka ringkasan akan otomatis terhitung ulang.")

    edited_df = st.data_editor(
        st.session_state.df_piutang,
        column_config={
            "Status": st.column_config.SelectboxColumn(
                "Status Pencairan",
                options=["Belum Cair", "Sudah Cair", "Ditunda / Pending"],
                required=True
            )
        },
        use_container_width=True,
        hide_index=True
    )
    st.session_state.df_piutang = edited_df
    st.markdown('</div>', unsafe_allow_html=True)

    total_bh = edited_df["Bagi Hasil (rb)"].sum()
    sudah_cair = edited_df.loc[edited_df["Status"] == "Sudah Cair", "Bagi Hasil (rb)"].sum()
    belum_cair = edited_df.loc[edited_df["Status"] == "Belum Cair", "Bagi Hasil (rb)"].sum()

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi("Total Bagi Hasil", f"Rp {total_bh:,.0f} rb", "4 Proyek Aktif", "badge-blue", "navy")
    with c2:
        render_kpi("Sudah Cair (Masuk Kas)", f"Rp {sudah_cair:,.0f} rb", "Terealisasi", "badge-green", "teal")
    with c3:
        render_kpi("Sisa Piutang (Belum Cair)", f"Rp {belum_cair:,.0f} rb", "Dalam Pemantauan", "badge-amber", "amber")

# ==========================================
# HALAMAN 4: ARUS KAS BULANAN
# ==========================================
elif menu == "Arus Kas Bulanan":
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-card"><div class="section-title">💰 Sumber Pendapatan Bulanan</div>', unsafe_allow_html=True)
        st.dataframe(df_pendapatan.style.format({"Nominal": "Rp {:,.0f}"}), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<div class="section-card"><div class="section-title">🧾 Pos Pengeluaran Bulanan</div>', unsafe_allow_html=True)
        st.dataframe(df_pengeluaran.style.format({"Nominal": "Rp {:,.0f}"}), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ==========================================
# HALAMAN 5: MONITORING PETTY CASH
# ==========================================
elif menu == "Monitoring Petty Cash":
    SALDO_AWAL = 311_970
    total_masuk = st.session_state.df_petty["Masuk"].sum()
    total_keluar = st.session_state.df_petty["Keluar"].sum()
    sisa = SALDO_AWAL + total_masuk - total_keluar

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi("Saldo Awal", f"Rp {SALDO_AWAL:,.0f}", "Kas Kecil", "badge-blue", "navy")
    with c2:
        render_kpi("Dana Masuk", f"Rp {total_masuk:,.0f}", "Top-up", "badge-green", "teal")
    with c3:
        render_kpi("Dana Keluar", f"Rp {total_keluar:,.0f}", "Pengeluaran", "badge-amber", "rose")
    with c4:
        render_kpi("Sisa Saldo", f"Rp {sisa:,.0f}", "Siap Pakai", "badge-green", "teal")

    with st.expander("➕ Tambah Transaksi Petty Cash Baru"):
        with st.form("form_petty", clear_on_submit=True):
            col_f1, col_f2 = st.columns(2)
            with col_f1:
                tgl = st.date_input("Tanggal")
                ket = st.text_input("Keterangan")
            with col_f2:
                kat = st.selectbox("Kategori", ["Konsumsi", "Logistik", "Listrik & Air", "Pemeliharaan", "Pendanaan"])
                nom = st.number_input("Nominal (Rp)", min_value=0, step=1000)
            jenis = st.radio("Jenis Transaksi", ["Keluar", "Masuk"], horizontal=True)
            submit = st.form_submit_button("💾 Simpan Transaksi")
            if submit and ket and nom > 0:
                baru = {
                    "Tanggal": str(tgl),
                    "Keterangan": ket,
                    "Kategori": kat,
                    "Masuk": nom if jenis == "Masuk" else 0,
                    "Keluar": nom if jenis == "Keluar" else 0
                }
                st.session_state.df_petty = pd.concat(
                    [st.session_state.df_petty, pd.DataFrame([baru])],
                    ignore_index=True
                )
                st.success("Transaksi berhasil ditambahkan!")
                st.rerun()

    st.markdown('<div class="section-card"><div class="section-title">📋 Riwayat Transaksi Petty Cash</div>', unsafe_allow_html=True)
    st.dataframe(
        st.session_state.df_petty.style.format({"Masuk": "Rp {:,.0f}", "Keluar": "Rp {:,.0f}"}),
        use_container_width=True,
        hide_index=True
    )
    st.markdown('</div>', unsafe_allow_html=True)