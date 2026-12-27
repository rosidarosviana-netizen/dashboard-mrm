import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="Dashboard Keuangan MRM",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS untuk tampilan estetik & profesional
st.markdown("""
<style>
    .stApp {
        background-color: #F4F6F9;
    }
    .metric-card {
        background-color: #FFFFFF;
        padding: 18px 20px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        border-left: 5px solid #1E3A8A;
        margin-bottom: 12px;
    }
    .metric-title {
        font-size: 13px;
        color: #64748B;
        font-weight: 600;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 20px;
        color: #0F172A;
        font-weight: 700;
        white-space: nowrap;
    }
    .metric-sub {
        font-size: 12px;
        color: #64748B;
        margin-top: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# SISTEM LOGIN (EMAIL & PASSWORD)
# ==========================================
AKUN_VALID = {
    "mridwanmustofa@gmail.com": "MRM2026!",
    "rosvianarosida21@gmail.com": "AdminRina2026!"
}

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    col_kiri, col_tengah, col_kanan = st.columns([1, 1.3, 1])
    with col_tengah:
        st.markdown("<div style='height: 60px;'></div>", unsafe_allow_html=True)
        st.markdown("### 🔐 Login Dashboard Keuangan MRM")
        st.caption("Masukkan email dan password terdaftar untuk mengakses laporan keuangan.")
        with st.form("form_login"):
            email_input = st.text_input("Email", placeholder="nama@email.com")
            pass_input = st.text_input("Password", type="password", placeholder="Masukkan password")
            tombol_masuk = st.form_submit_button("Masuk", use_container_width=True)
            if tombol_masuk:
                email_bersih = email_input.strip().lower()
                if email_bersih in AKUN_VALID and AKUN_VALID[email_bersih] == pass_input:
                    st.session_state.logged_in = True
                    st.session_state.user_email = email_bersih
                    st.rerun()
                else:
                    st.error("Email atau password salah. Silakan coba lagi.")
    st.stop()

# ==========================================
# DATA AWAL SESUAI NERACA_27122026.XLSX
# ==========================================
# 1. Neraca (Kurs Acuan USD @ IDR 18.423)
if "df_aktiva" not in st.session_state or not all(col in st.session_state.df_aktiva.columns for col in ["Kelompok", "Subkelompok", "Akun", "Nilai (Rp)"]):
    st.session_state.df_aktiva = pd.DataFrame([
        {"Kelompok": "Aset Lancar", "Subkelompok": "Kas & Setara Kas", "Akun": "SDB @ 215+100+25 = 340 USD", "Nilai (Rp)": 6263820},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Saham & Investasi", "Akun": "Saham Margin", "Nilai (Rp)": 650000},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Saham & Investasi", "Akun": "Saham Reguler", "Nilai (Rp)": 150000},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Saham & Investasi", "Akun": "Investasi - RF", "Nilai (Rp)": 570000},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Saham & Investasi", "Akun": "Investasi - AH", "Nilai (Rp)": 500000},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Saham & Investasi", "Akun": "Investasi - Bogor", "Nilai (Rp)": 2000000},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Saham & Investasi", "Akun": "Investasi - Fay", "Nilai (Rp)": 152791},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Saham & Investasi", "Akun": "Investasi - Rivo", "Nilai (Rp)": 500000},
        {"Kelompok": "Aset Lancar", "Subkelompok": "Piutang Bagi Hasil (< 1 Thn)", "Akun": "Piutang Bagi Hasil - Rivo", "Nilai (Rp)": 50000},
        {"Kelompok": "Aset Tetap", "Subkelompok": "Properti & Aset Tetap", "Akun": "Big Four Property", "Nilai (Rp)": 10000000},
        {"Kelompok": "Aset Tetap", "Subkelompok": "Properti & Aset Tetap", "Akun": "Cluster - AW", "Nilai (Rp)": 1000000},
        {"Kelompok": "Aset Tetap", "Subkelompok": "Properti & Aset Tetap", "Akun": "Kuda", "Nilai (Rp)": 400000},
        {"Kelompok": "Aset Tetap", "Subkelompok": "Properti & Aset Tetap", "Akun": "Akumulasi Penyusutan Kuda (-11.500 x 8)", "Nilai (Rp)": -92000},
    ])

if "df_pasiva" not in st.session_state or not all(col in st.session_state.df_pasiva.columns for col in ["Kelompok", "Akun", "Nilai (Rp)"]):
    st.session_state.df_pasiva = pd.DataFrame([
        {"Kelompok": "Kewajiban Lancar", "Akun": "Hutang Lain-lain - AX", "Nilai (Rp)": 500000},
        {"Kelompok": "Kewajiban Jangka Panjang", "Akun": "Hutang Bank", "Nilai (Rp)": 0},
        {"Kelompok": "Ekuitas (Kekayaan Bersih)", "Akun": "Kekayaan Bersih (Net Worth)", "Nilai (Rp)": 21644611},
    ])

# 2. Piutang Bagi Hasil
if "df_piutang" not in st.session_state or not all(col in st.session_state.df_piutang.columns for col in ["Nama / Investasi", "Keterangan", "Nilai (Rp)", "Status"]):
    st.session_state.df_piutang = pd.DataFrame([
        {"Nama / Investasi": "Piutang Bagi Hasil - Rivo", "Keterangan": "Jatuh Tempo < 1 Tahun", "Nilai (Rp)": 50000, "Status": "Belum Cair"},
    ])

# 3. Pendapatan Bulanan (Nilai Penuh Rupiah)
if "df_pendapatan" not in st.session_state or not all(col in st.session_state.df_pendapatan.columns for col in ["Sumber Pendapatan", "Nominal (Rp)", "Status Kas"]):
    st.session_state.df_pendapatan = pd.DataFrame([
        {"Sumber Pendapatan": "Trading Saqura", "Nominal (Rp)": 6000000, "Status Kas": "Aktif / Rutin"},
        {"Sumber Pendapatan": "Sign", "Nominal (Rp)": 34000000, "Status Kas": "Aktif / Rutin"},
        {"Sumber Pendapatan": "Yunita (Bintang)", "Nominal (Rp)": 110000000, "Status Kas": "Aktif / Rutin"},
        {"Sumber Pendapatan": "Kos", "Nominal (Rp)": 15000000, "Status Kas": "Aktif / Rutin"},
    ])

# 4. Pengeluaran Bulanan (Nilai Penuh Rupiah)
if "df_pengeluaran" not in st.session_state or not all(col in st.session_state.df_pengeluaran.columns for col in ["Kategori", "Pos Pengeluaran", "Nominal (Rp)"]):
    st.session_state.df_pengeluaran = pd.DataFrame([
        # 1. Rumah Tangga Utama & Keluarga
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Ibu", "Nominal (Rp)": 3000000},
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Darurat", "Nominal (Rp)": 1000000},
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Pasar", "Nominal (Rp)": 500000},
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Makan (75.000 x 30 hari)", "Nominal (Rp)": 2250000},
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Internet", "Nominal (Rp)": 300000},
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Satpam", "Nominal (Rp)": 250000},
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Adek (750.000 x 4 minggu)", "Nominal (Rp)": 3000000},
        {"Kategori": "1. Rumah Tangga Utama & Keluarga", "Pos Pengeluaran": "Ponakan", "Nominal (Rp)": 1000000},
        # 2. Bima Sena
        {"Kategori": "2. Bima Sena", "Pos Pengeluaran": "Uang Sekolah", "Nominal (Rp)": 2600000},
        {"Kategori": "2. Bima Sena", "Pos Pengeluaran": "Uang Jajan (4 x 500.000)", "Nominal (Rp)": 2000000},
        {"Kategori": "2. Bima Sena", "Pos Pengeluaran": "Bulanan", "Nominal (Rp)": 1000000},
        {"Kategori": "2. Bima Sena", "Pos Pengeluaran": "Les", "Nominal (Rp)": 2000000},
        {"Kategori": "2. Bima Sena", "Pos Pengeluaran": "Transfer Ibunya", "Nominal (Rp)": 10000000},
        {"Kategori": "2. Bima Sena", "Pos Pengeluaran": "Les EF per Bulan", "Nominal (Rp)": 1650000},
        {"Kategori": "2. Bima Sena", "Pos Pengeluaran": "Boxing", "Nominal (Rp)": 1000000},
        # 3. Galaxy
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Sekolah", "Nominal (Rp)": 2600000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Uang Jajan (4 x 500.000)", "Nominal (Rp)": 2000000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Transport", "Nominal (Rp)": 2000000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Token Listrik", "Nominal (Rp)": 2000000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "ART", "Nominal (Rp)": 4000000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Pasar", "Nominal (Rp)": 2000000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Weekend (4 x 1.000.000)", "Nominal (Rp)": 4000000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Internet", "Nominal (Rp)": 500000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "IPL", "Nominal (Rp)": 400000},
        {"Kategori": "3. Galaxy", "Pos Pengeluaran": "Taman dll", "Nominal (Rp)": 500000},
        # 4. Operasional & Kesehatan
        {"Kategori": "4. Operasional & Kesehatan", "Pos Pengeluaran": "Bensin (4 x 500.000)", "Nominal (Rp)": 2000000},
        {"Kategori": "4. Operasional & Kesehatan", "Pos Pengeluaran": "Tol (4 x 400.000)", "Nominal (Rp)": 1600000},
        {"Kategori": "4. Operasional & Kesehatan", "Pos Pengeluaran": "Telepon", "Nominal (Rp)": 400000},
        {"Kategori": "4. Operasional & Kesehatan", "Pos Pengeluaran": "Obat", "Nominal (Rp)": 1000000},
    ])

def format_rp(angka):
    return f"Rp {angka:,.0f}".replace(",", ".")

def format_angka(angka):
    return f"{angka:,.0f}".replace(",", ".")

# ==========================================
# SIDEBAR NAVIGASI
# ==========================================
st.sidebar.markdown("## 📊 Keuangan MRM")
st.sidebar.caption(f"Login sebagai:\n**{st.session_state.get('user_email', '')}**")
st.sidebar.caption("Kurs Acuan: **USD @ IDR 18.423**")
st.sidebar.divider()

menu = st.sidebar.radio(
    "Pilih Menu:",
    [
        "Ringkasan Eksekutif",
        "Neraca",
        "Piutang Bagi Hasil",
        "Arus Kas Bulanan",
        "Rincian Pengeluaran"
    ]
)

st.sidebar.divider()
if st.sidebar.button("🚪 Keluar (Logout)", use_container_width=True):
    st.session_state.logged_in = False
    st.rerun()

# ==========================================
# HITUNGAN UTAMA
# ==========================================
total_aset = st.session_state.df_aktiva["Nilai (Rp)"].sum()
aset_lancar = st.session_state.df_aktiva[st.session_state.df_aktiva["Kelompok"] == "Aset Lancar"]["Nilai (Rp)"].sum()
aset_tetap = st.session_state.df_aktiva[st.session_state.df_aktiva["Kelompok"] == "Aset Tetap"]["Nilai (Rp)"].sum()

total_kewajiban = st.session_state.df_pasiva[st.session_state.df_pasiva["Kelompok"].str.contains("Kewajiban")]["Nilai (Rp)"].sum()
total_ekuitas = st.session_state.df_pasiva[st.session_state.df_pasiva["Kelompok"].str.contains("Ekuitas")]["Nilai (Rp)"].sum()

total_pendapatan = st.session_state.df_pendapatan["Nominal (Rp)"].sum()
total_pengeluaran = st.session_state.df_pengeluaran["Nominal (Rp)"].sum()
surplus_bulanan = total_pendapatan - total_pengeluaran

# ==========================================
# HALAMAN: RINGKASAN EKSEKUTIF
# ==========================================
if menu == "Ringkasan Eksekutif":
    st.title("Ringkasan Eksekutif Keuangan MRM")
    st.caption("Sumber Data: Neraca_27122026.xlsx | Status Neraca: SEIMBANG (BALANCE)")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class='metric-card'><div class='metric-title'>TOTAL ASET (AKTIVA)</div><div class='metric-value'>{format_rp(total_aset)}</div><div class='metric-sub'>Lancar: {format_rp(aset_lancar)}</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='metric-card' style='border-left-color:#10B981;'><div class='metric-title'>KEKAYAAN BERSIH (NET WORTH)</div><div class='metric-value'>{format_rp(total_ekuitas)}</div><div class='metric-sub'>Hutang: {format_rp(total_kewajiban)}</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class='metric-card' style='border-left-color:#3B82F6;'><div class='metric-title'>PENDAPATAN RUTIN / BULAN</div><div class='metric-value'>{format_rp(total_pendapatan)}</div><div class='metric-sub'>{len(st.session_state.df_pendapatan)} sumber aktif</div></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class='metric-card' style='border-left-color:#F59E0B;'><div class='metric-title'>SURPLUS KAS / BULAN</div><div class='metric-value'>{format_rp(surplus_bulanan)}</div><div class='metric-sub'>Pengeluaran: {format_rp(total_pengeluaran)}</div></div>""", unsafe_allow_html=True)

    st.markdown("### ")
    col_g1, col_g2 = st.columns(2, gap="large")

    with col_g1:
        st.markdown("#### Komposisi Aset (Aktiva)")
        df_sub = st.session_state.df_aktiva.groupby("Subkelompok", as_index=False)["Nilai (Rp)"].sum()
        fig_aset = px.pie(df_sub, values="Nilai (Rp)", names="Subkelompok", hole=0.45, color_discrete_sequence=["#1E3A8A", "#3B82F6", "#10B981", "#F59E0B"])
        fig_aset.update_layout(height=340, margin=dict(l=20, r=20, t=20, b=20), paper_bgcolor="white")
        st.plotly_chart(fig_aset, use_container_width=True)

    with col_g2:
        st.markdown("#### Porsi Pengeluaran Bulanan per Kategori")
        df_kat = st.session_state.df_pengeluaran.groupby("Kategori", as_index=False)["Nominal (Rp)"].sum()
        fig_exp = px.bar(df_kat, x="Kategori", y="Nominal (Rp)", color="Kategori", text_auto=".2s", color_discrete_sequence=["#1E3A8A", "#EF4444", "#F59E0B", "#10B981"])
        fig_exp.update_layout(height=340, showlegend=False, margin=dict(l=20, r=20, t=20, b=20), paper_bgcolor="white", plot_bgcolor="white")
        st.plotly_chart(fig_exp, use_container_width=True)

# ==========================================
# HALAMAN: NERACA (RAPI & PROFESIONAL)
# ==========================================
elif menu == "Neraca":
    st.title("Neraca Keuangan (Balance Sheet)")
    st.caption("Akrual Basis • Kurs Acuan: USD @ IDR 18.423")

    t_aktiva = st.session_state.df_aktiva["Nilai (Rp)"].sum()
    t_pasiva = st.session_state.df_pasiva["Nilai (Rp)"].sum()
    selisih = t_aktiva - t_pasiva

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Aktiva (Aset)", format_rp(t_aktiva))
    k2.metric("Total Pasiva (Kewajiban & Ekuitas)", format_rp(t_pasiva))
    k3.metric("Status Keseimbangan", "SEIMBANG (BALANCE)" if selisih == 0 else f"Selisih {format_rp(selisih)}")

    tab_lihat, tab_edit = st.tabs(["📄 Tampilan Laporan Rapi", "✏️ Edit Data / Nominal"])

    with tab_lihat:
        col_a, col_p = st.columns(2, gap="large")

        with col_a:
            st.markdown("#### AKTIVA (ASET)")
            df_show_a = st.session_state.df_aktiva.copy()
            df_show_a["Nilai (Rp)"] = df_show_a["Nilai (Rp)"].apply(format_angka)
            st.dataframe(
                df_show_a[["Subkelompok", "Akun", "Nilai (Rp)"]],
                hide_index=True,
                use_container_width=True,
                height=500,
                column_config={
                    "Subkelompok": st.column_config.TextColumn("Kategori", width="medium"),
                    "Akun": st.column_config.TextColumn("Nama Akun", width="medium"),
                    "Nilai (Rp)": st.column_config.TextColumn("Nilai (Rp)", width="small"),
                }
            )

        with col_p:
            st.markdown("#### PASIVA (KEWAJIBAN & EKUITAS)")
            df_show_p = st.session_state.df_pasiva.copy()
            df_show_p["Nilai (Rp)"] = df_show_p["Nilai (Rp)"].apply(format_angka)
            st.dataframe(
                df_show_p[["Kelompok", "Akun", "Nilai (Rp)"]],
                hide_index=True,
                use_container_width=True,
                column_config={
                    "Kelompok": st.column_config.TextColumn("Kategori", width="medium"),
                    "Akun": st.column_config.TextColumn("Nama Akun", width="medium"),
                    "Nilai (Rp)": st.column_config.TextColumn("Nilai (Rp)", width="small"),
                }
            )
            if selisih == 0:
                st.success("✅ Neraca **SEIMBANG (BALANCE)** — Total Aktiva = Total Pasiva.")
            else:
                st.warning(f"⚠️ Ada selisih sebesar **{format_rp(selisih)}**. Cek kembali di tab Edit.")

    with tab_edit:
        st.info("Ubah nominal langsung di tabel bawah ini. Semua kolom ditampilkan penuh agar mudah diedit.")
        st.markdown("**1. Edit Aktiva (Aset)**")
        st.session_state.df_aktiva = st.data_editor(
            st.session_state.df_aktiva,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True
        )
        st.markdown("**2. Edit Pasiva (Kewajiban & Ekuitas)**")
        st.session_state.df_pasiva = st.data_editor(
            st.session_state.df_pasiva,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True
        )

# ==========================================
# HALAMAN: PIUTANG BAGI HASIL (RAPI)
# ==========================================
elif menu == "Piutang Bagi Hasil":
    st.title("Kontrol Piutang Bagi Hasil Investasi")

    total_belum_cair = st.session_state.df_piutang[st.session_state.df_piutang["Status"] != "Cair / Lunas"]["Nilai (Rp)"].sum()
    c1, c2 = st.columns(2)
    c1.metric("Total Piutang Belum Cair", format_rp(total_belum_cair))
    c2.metric("Jumlah Data Piutang", f"{len(st.session_state.df_piutang)} item")

    tab_lihat, tab_edit = st.tabs(["📄 Tampilan Laporan Rapi", "✏️ Edit Piutang"])

    with tab_lihat:
        df_show_piutang = st.session_state.df_piutang.copy()
        df_show_piutang["Nilai (Rp)"] = df_show_piutang["Nilai (Rp)"].apply(format_angka)
        st.dataframe(
            df_show_piutang,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Nama / Investasi": st.column_config.TextColumn("Nama / Investasi", width="medium"),
                "Keterangan": st.column_config.TextColumn("Keterangan", width="medium"),
                "Nilai (Rp)": st.column_config.TextColumn("Nilai (Rp)", width="small"),
                "Status": st.column_config.TextColumn("Status", width="small"),
            }
        )

    with tab_edit:
        st.session_state.df_piutang = st.data_editor(
            st.session_state.df_piutang,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Status": st.column_config.SelectboxColumn("Status", options=["Belum Cair", "Proses", "Cair / Lunas"])
            }
        )

# ==========================================
# HALAMAN: ARUS KAS BULANAN (RAPI)
# ==========================================
elif menu == "Arus Kas Bulanan":
    st.title("Rekapitulasi Arus Kas Bulanan")
    st.caption("Satuan: Nilai Penuh Rupiah")

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Pendapatan Rutin", format_rp(total_pendapatan))
    c2.metric("Total Pengeluaran Bulanan", format_rp(total_pengeluaran))
    c3.metric("Surplus Bersih Bulanan", format_rp(surplus_bulanan))

    tab_lihat, tab_edit = st.tabs(["📊 Grafik & Ringkasan", "✏️ Edit Sumber Pendapatan"])

    with tab_lihat:
        col_in, col_out = st.columns([1.05, 1.15], gap="large")
        with col_in:
            st.markdown("#### Sumber Pendapatan Rutin")
            df_show_pend = st.session_state.df_pendapatan.copy()
            df_show_pend["Nominal (Rp)"] = df_show_pend["Nominal (Rp)"].apply(format_angka)
            st.dataframe(
                df_show_pend,
                hide_index=True,
                use_container_width=True,
                column_config={
                    "Sumber Pendapatan": st.column_config.TextColumn("Sumber", width="medium"),
                    "Nominal (Rp)": st.column_config.TextColumn("Nominal (Rp)", width="small"),
                    "Status Kas": st.column_config.TextColumn("Status", width="small"),
                }
            )

        with col_out:
            st.markdown("#### Pendapatan vs Pengeluaran")
            df_vs = pd.DataFrame({
                "Kategori": ["Pendapatan Rutin", "Pengeluaran", "Surplus"],
                "Nominal (Rp)": [total_pendapatan, total_pengeluaran, surplus_bulanan]
            })
            fig_vs = px.bar(
                df_vs,
                x="Kategori",
                y="Nominal (Rp)",
                color="Kategori",
                text_auto=".2s",
                color_discrete_sequence=["#1E3A8A", "#EF4444", "#10B981"]
            )
            fig_vs.update_layout(
                showlegend=False,
                height=320,
                margin=dict(l=10, r=10, t=20, b=10),
                paper_bgcolor="white",
                plot_bgcolor="white"
            )
            st.plotly_chart(fig_vs, use_container_width=True)

    with tab_edit:
        st.info("Ubah nominal sumber pendapatan langsung di tabel bawah ini.")
        st.session_state.df_pendapatan = st.data_editor(
            st.session_state.df_pendapatan,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True
        )

# ==========================================
# HALAMAN: RINCIAN PENGELUARAN (RAPI)
# ==========================================
elif menu == "Rincian Pengeluaran":
    st.title("Rincian Pos Pengeluaran Bulanan")
    st.caption("Satuan: Nilai Penuh Rupiah")

    df_exp = st.session_state.df_pengeluaran.copy()
    tot_exp = df_exp["Nominal (Rp)"].sum()
    df_exp["Porsi (%)"] = (df_exp["Nominal (Rp)"] / tot_exp * 100) if tot_exp > 0 else 0

    kategori_filter = st.multiselect(
        "Filter Kategori:",
        options=df_exp["Kategori"].unique().tolist(),
        default=df_exp["Kategori"].unique().tolist()
    )
    df_filtered = df_exp[df_exp["Kategori"].isin(kategori_filter)].copy()
    total_filter = df_filtered["Nominal (Rp)"].sum()

    k1, k2, k3 = st.columns(3)
    k1.metric("Total Pengeluaran (Filter Aktif)", format_rp(total_filter))
    k2.metric("Jumlah Pos Aktif", f"{len(df_filtered)} pos")
    k3.metric("Porsi dari Total", f"{(total_filter / tot_exp * 100):.2f}%" if tot_exp > 0 else "0.00%")

    tab_lihat, tab_edit = st.tabs(["📄 Tampilan Laporan Rapi", "✏️ Edit Pengeluaran"])

    with tab_lihat:
        df_show = df_filtered[["Kategori", "Pos Pengeluaran", "Nominal (Rp)", "Porsi (%)"]].copy()
        df_show["Nominal (Rp)"] = df_show["Nominal (Rp)"].apply(format_angka)
        df_show["Porsi (%)"] = df_show["Porsi (%)"].apply(lambda x: f"{x:.2f}%")
        st.dataframe(
            df_show,
            hide_index=True,
            use_container_width=True,
            height=480,
            column_config={
                "Kategori": st.column_config.TextColumn("Kategori", width="medium"),
                "Pos Pengeluaran": st.column_config.TextColumn("Pos Pengeluaran", width="medium"),
                "Nominal (Rp)": st.column_config.TextColumn("Nominal (Rp)", width="small"),
                "Porsi (%)": st.column_config.TextColumn("Porsi (%)", width="small"),
            }
        )

    with tab_edit:
        st.info("Ubah, tambah, atau hapus pos pengeluaran langsung di tabel bawah ini.")
        st.session_state.df_pengeluaran = st.data_editor(
            st.session_state.df_pengeluaran,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            height=480
        )
