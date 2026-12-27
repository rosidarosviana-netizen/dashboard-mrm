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
        font-size: 22px;
        color: #0F172A;
        font-weight: 700;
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
# DATA AWAL (SESSION STATE + AUTO-RESET AMAN)
# ==========================================
if "df_neraca" not in st.session_state or not all(col in st.session_state.df_neraca.columns for col in ["Kategori", "Akun", "Nominal"]):
    st.session_state.df_neraca = pd.DataFrame([
        {"Kategori": "Aset Lancar", "Akun": "Kas & Bank Operasional", "Nominal": 145000000},
        {"Kategori": "Aset Lancar", "Akun": "Petty Cash", "Nominal": 12500000},
        {"Kategori": "Aset Lancar", "Akun": "Piutang Usaha", "Nominal": 85000000},
        {"Kategori": "Aset Tetap", "Akun": "Peralatan & Kendaraan", "Nominal": 210000000},
        {"Kategori": "Liabilitas", "Akun": "Utang Vendor / Operasional", "Nominal": 42000000},
        {"Kategori": "Ekuitas", "Akun": "Modal Disetor", "Nominal": 350000000},
        {"Kategori": "Ekuitas", "Akun": "Laba Ditahan / Berjalan", "Nominal": 60500000},
    ])

if "df_piutang" not in st.session_state or not all(col in st.session_state.df_piutang.columns for col in ["Nama / Klien", "Deskripsi", "Nominal", "Jatuh Tempo", "Status"]):
    st.session_state.df_piutang = pd.DataFrame([
        {"Nama / Klien": "PT Mitra Nusantara", "Deskripsi": "Termin 2 Proyek", "Nominal": 45000000, "Jatuh Tempo": "2027-01-10", "Status": "Belum Lunas"},
        {"Nama / Klien": "CV Karya Mandiri", "Deskripsi": "Jasa Konsultasi", "Nominal": 25000000, "Jatuh Tempo": "2027-01-05", "Status": "Belum Lunas"},
        {"Nama / Klien": "Reimbursement Operasional", "Deskripsi": "Talangan Lapangan", "Nominal": 15000000, "Jatuh Tempo": "2026-12-30", "Status": "Proses"},
    ])

if "df_aruskas" not in st.session_state or not all(col in st.session_state.df_aruskas.columns for col in ["Bulan", "Pemasukan", "Pengeluaran"]):
    st.session_state.df_aruskas = pd.DataFrame([
        {"Bulan": "Okt 2026", "Pemasukan": 120000000, "Pengeluaran": 85000000},
        {"Bulan": "Nov 2026", "Pemasukan": 135000000, "Pengeluaran": 92000000},
        {"Bulan": "Des 2026", "Pemasukan": 150000000, "Pengeluaran": 98000000},
    ])

if "df_petty" not in st.session_state or not all(col in st.session_state.df_petty.columns for col in ["Tanggal", "Keterangan", "Jenis", "Nominal"]):
    st.session_state.df_petty = pd.DataFrame([
        {"Tanggal": "2026-12-20", "Keterangan": "Pengisian Saldo Awal", "Jenis": "Masuk", "Nominal": 15000000},
        {"Tanggal": "2026-12-22", "Keterangan": "ATK & Cetak Dokumen", "Jenis": "Keluar", "Nominal": 850000},
        {"Tanggal": "2026-12-24", "Keterangan": "Transport & Kurir", "Jenis": "Keluar", "Nominal": 650000},
        {"Tanggal": "2026-12-26", "Keterangan": "Konsumsi Rapat", "Jenis": "Keluar", "Nominal": 1000000},
    ])

def format_rp(angka):
    return f"Rp {angka:,.0f}".replace(",", ".")

# ==========================================
# SIDEBAR NAVIGASI
# ==========================================
st.sidebar.markdown("## 📊 Keuangan MRM")
st.sidebar.caption(f"Login sebagai:\n**{st.session_state.get('user_email', '')}**")
st.sidebar.divider()

menu = st.sidebar.radio(
    "Pilih Menu:",
    [
        "Ringkasan Eksekutif",
        "Neraca",
        "Piutang",
        "Arus Kas",
        "Petty Cash"
    ]
)

st.sidebar.divider()
if st.sidebar.button("🚪 Keluar (Logout)", use_container_width=True):
    st.session_state.logged_in = False
    st.rerun()

# ==========================================
# HITUNGAN UTAMA
# ==========================================
total_aset = st.session_state.df_neraca[st.session_state.df_neraca["Kategori"].isin(["Aset Lancar", "Aset Tetap"])]["Nominal"].sum()
total_liabilitas = st.session_state.df_neraca[st.session_state.df_neraca["Kategori"] == "Liabilitas"]["Nominal"].sum()
total_ekuitas = st.session_state.df_neraca[st.session_state.df_neraca["Kategori"] == "Ekuitas"]["Nominal"].sum()

total_piutang_aktif = st.session_state.df_piutang[st.session_state.df_piutang["Status"] != "Lunas"]["Nominal"].sum()

petty_masuk = st.session_state.df_petty[st.session_state.df_petty["Jenis"] == "Masuk"]["Nominal"].sum()
petty_keluar = st.session_state.df_petty[st.session_state.df_petty["Jenis"] == "Keluar"]["Nominal"].sum()
saldo_petty = petty_masuk - petty_keluar

# ==========================================
# HALAMAN: RINGKASAN EKSEKUTIF
# ==========================================
if menu == "Ringkasan Eksekutif":
    st.title("Ringkasan Eksekutif Keuangan MRM")
    st.caption(f"Diperbarui: {datetime.now().strftime('%d %B %Y')}")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class='metric-card'><div class='metric-title'>TOTAL ASET</div><div class='metric-value'>{format_rp(total_aset)}</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='metric-card' style='border-left-color:#EF4444;'><div class='metric-title'>TOTAL LIABILITAS</div><div class='metric-value'>{format_rp(total_liabilitas)}</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class='metric-card' style='border-left-color:#F59E0B;'><div class='metric-title'>PIUTANG AKTIF</div><div class='metric-value'>{format_rp(total_piutang_aktif)}</div></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class='metric-card' style='border-left-color:#10B981;'><div class='metric-title'>SALDO PETTY CASH</div><div class='metric-value'>{format_rp(saldo_petty)}</div></div>""", unsafe_allow_html=True)

    st.markdown("### ")
    col_g1, col_g2 = st.columns([1.4, 1])

    with col_g1:
        st.subheader("Tren Arus Kas Bulanan")
        fig_kas = go.Figure()
        fig_kas.add_trace(go.Bar(x=st.session_state.df_aruskas["Bulan"], y=st.session_state.df_aruskas["Pemasukan"], name="Pemasukan", marker_color="#1E3A8A"))
        fig_kas.add_trace(go.Bar(x=st.session_state.df_aruskas["Bulan"], y=st.session_state.df_aruskas["Pengeluaran"], name="Pengeluaran", marker_color="#EF4444"))
        fig_kas.update_layout(barmode="group", height=340, margin=dict(l=20, r=20, t=20, b=20), paper_bgcolor="white", plot_bgcolor="white")
        st.plotly_chart(fig_kas, use_container_width=True)

    with col_g2:
        st.subheader("Komposisi Neraca")
        df_komp = pd.DataFrame({
            "Posisi": ["Aset", "Liabilitas", "Ekuitas"],
            "Nominal": [total_aset, total_liabilitas, total_ekuitas]
        })
        fig_pie = px.pie(df_komp, values="Nominal", names="Posisi", hole=0.45, color_discrete_sequence=["#1E3A8A", "#EF4444", "#10B981"])
        fig_pie.update_layout(height=340, margin=dict(l=20, r=20, t=20, b=20), paper_bgcolor="white")
        st.plotly_chart(fig_pie, use_container_width=True)

# ==========================================
# HALAMAN: NERACA
# ==========================================
elif menu == "Neraca":
    st.title("Laporan Neraca")
    st.caption("Kamu bisa mengubah nominal langsung di tabel di bawah ini (perubahan sementara selama sesi).")
    edited_neraca = st.data_editor(st.session_state.df_neraca, num_rows="dynamic", use_container_width=True)
    st.session_state.df_neraca = edited_neraca

    t_aset = edited_neraca[edited_neraca["Kategori"].isin(["Aset Lancar", "Aset Tetap"])]["Nominal"].sum()
    t_pasiva = edited_neraca[edited_neraca["Kategori"].isin(["Liabilitas", "Ekuitas"])]["Nominal"].sum()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Aset", format_rp(t_aset))
    col2.metric("Total Liabilitas + Ekuitas", format_rp(t_pasiva))
    selisih = t_aset - t_pasiva
    col3.metric("Status Balance", "SEIMBANG" if selisih == 0 else f"Selisih {format_rp(selisih)}")

# ==========================================
# HALAMAN: PIUTANG
# ==========================================
elif menu == "Piutang":
    st.title("Monitoring Piutang")
    edited_piutang = st.data_editor(
        st.session_state.df_piutang,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Status": st.column_config.SelectboxColumn("Status", options=["Belum Lunas", "Proses", "Lunas"])
        }
    )
    st.session_state.df_piutang = edited_piutang
    aktif = edited_piutang[edited_piutang["Status"] != "Lunas"]["Nominal"].sum()
    st.info(f"**Total Piutang Belum Lunas / Proses:** {format_rp(aktif)}")

# ==========================================
# HALAMAN: ARUS KAS
# ==========================================
elif menu == "Arus Kas":
    st.title("Monitoring Arus Kas")
    edited_kas = st.data_editor(st.session_state.df_aruskas, num_rows="dynamic", use_container_width=True)
    st.session_state.df_aruskas = edited_kas
    edited_kas_chart = edited_kas.copy()
    edited_kas_chart["Surplus/Defisit"] = edited_kas_chart["Pemasukan"] - edited_kas_chart["Pengeluaran"]
    fig = px.bar(edited_kas_chart, x="Bulan", y=["Pemasukan", "Pengeluaran", "Surplus/Defisit"], barmode="group", color_discrete_sequence=["#1E3A8A", "#EF4444", "#10B981"])
    fig.update_layout(paper_bgcolor="white", plot_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# HALAMAN: PETTY CASH
# ==========================================
elif menu == "Petty Cash":
    st.title("Catatan Petty Cash")
    with st.expander("➕ Tambah Transaksi Baru"):
        with st.form("form_petty"):
            c1, c2, c3, c4 = st.columns(4)
            tgl = c1.date_input("Tanggal", value=datetime.now())
            ket = c2.text_input("Keterangan")
            jenis = c3.selectbox("Jenis", ["Keluar", "Masuk"])
            nom = c4.number_input("Nominal (Rp)", min_value=0, step=50000)
            if st.form_submit_button("Simpan Transaksi"):
                baru = pd.DataFrame([{"Tanggal": tgl.strftime("%Y-%m-%d"), "Keterangan": ket, "Jenis": jenis, "Nominal": nom}])
                st.session_state.df_petty = pd.concat([st.session_state.df_petty, baru], ignore_index=True)
                st.success("Transaksi berhasil ditambahkan!")
                st.rerun()

    st.dataframe(st.session_state.df_petty, use_container_width=True)
    m = st.session_state.df_petty[st.session_state.df_petty["Jenis"] == "Masuk"]["Nominal"].sum()
    k = st.session_state.df_petty[st.session_state.df_petty["Jenis"] == "Keluar"]["Nominal"].sum()
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Masuk", format_rp(m))
    col2.metric("Total Keluar", format_rp(k))
    col3.metric("Saldo Akhir", format_rp(m - k))
