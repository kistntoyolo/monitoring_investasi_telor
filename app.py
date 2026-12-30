
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from supabase import create_client

# =========================================================
# 1. KONFIGURASI APLIKASI
# =========================================================

st.set_page_config(
    page_title="Monitoring Investasi Ayam Petelur",
    page_icon="🥚",
    layout="wide",
    initial_sidebar_state="expanded"
)

START = date(2026, 12, 21)
END = date(2027, 3, 20)

HENS = 6
PRICE = 4000
INVESTOR = 0.60
FARMER = 0.40

# =========================================================
# 2. DESAIN CSS
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* FONT DAN WARNA DASAR */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    color: #000000;
}

.stApp {
    background: #ECFEFF;
    color: #000000;
}

/* SIDEBAR TETAP HIJAU */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #123c2b, #1d5b3d);
}

[data-testid="stSidebar"] * {
    color: #ECFEFF !important;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,.2);
}

/* AREA KONTEN */
.main .block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* HERO */
.hero {
    background: linear-gradient(110deg, #123c2b, #28734c);
    padding: 30px;
    border-radius: 20px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 8px 24px rgba(18,60,43,.15);
}

.hero h1 {
    color: #ECFEFF;
    font-size: 30px;
    font-weight: 800;
    margin-bottom: 8px;
}

.hero p {
    color: #ECFEFF;
    margin-bottom: 0;
}

/* KARTU METRIK */
.metric-card {
    background: #ECFEFF;
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #a5dfe3;
    box-shadow: 0 4px 15px rgba(0,0,0,.06);
    min-height: 125px;
}

.metric-label {
    color: #000000;
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 12px;
}

.metric-value {
    color: #000000;
    font-size: 25px;
    font-weight: 800;
}

.metric-note {
    color: #333333;
    font-size: 12px;
    margin-top: 7px;
}

/* JUDUL BAGIAN */
.section-title {
    color: #000000;
    font-size: 21px;
    font-weight: 800;
    margin-top: 20px;
    margin-bottom: 15px;
}

/* KOTAK INFORMASI */
.info-box {
    background: #BFF7F5;
    color: #000000;
    padding: 18px;
    border-radius: 14px;
    border-left: 5px solid #2e8b57;
    margin-bottom: 12px;
}

.info-box * {
    color: #000000;
}

/* TOMBOL TETAP HIJAU */
.stButton > button {
    background: #28734c;
    color: #FFFFFF;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 9px 18px;
}

.stButton > button:hover {
    background: #174d33;
    color: #FFFFFF;
    border: none;
}

/* TAB */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    background: #BFF7F5;
    color: #000000;
    border-radius: 9px;
    padding: 12px 18px;
    font-weight: 700;
}

.stTabs [data-baseweb="tab"] p {
    color: #000000;
}

.stTabs [aria-selected="true"] {
    background: #A5EDEB !important;
    color: #000000 !important;
}

/* TABEL */
div[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

/* INPUT DAN FORM */
.stTextInput label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stTextArea label,
.stRadio label,
.stCheckbox label {
    color: #000000 !important;
    font-weight: 600;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    color: #000000 !important;
}

/* TEKS UMUM DI KONTEN */
.main .block-container p,
.main .block-container label,
.main .block-container li,
.main .block-container span {
    color: #000000;
}

/* FOOTER */
footer {
    visibility: hidden;
}
</style>

""", unsafe_allow_html=True)

if __name__ == "__main__":
    try:
        st.image(
            "assets/ayam-petelur.jpg",
            caption="Monitoring Peternakan Ayam Petelur",
            use_container_width=True
        )
    except Exception:
        pass


# =========================================================
# 3. KONEKSI SUPABASE
# =========================================================

@st.cache_resource
def dbconn():
    url = st.secrets["SUPABASE_URL"].strip()
    key = st.secrets["SUPABASE_KEY"].strip()
    return create_client(url, key)


try:
    db = dbconn()
    db.table("produksi_harian").select("tanggal").limit(1).execute()
    DB_OK = True
    DB_ERROR = ""
except Exception as e:
    db = None
    DB_OK = False
    DB_ERROR = str(e)


# =========================================================
# 4. FUNGSI DATABASE
# =========================================================

def load_data(table):
    if not DB_OK:
        return []

    try:
        result = db.table(table).select("*").execute()
        return result.data or []
    except Exception as e:
        st.error(f"Gagal membaca {table}: {e}")
        return []


def save_production(item):
    try:
        db.table("produksi_harian").upsert(
            item,
            on_conflict="tanggal"
        ).execute()
        return True, "Data produksi berhasil disimpan."
    except Exception as e:
        return False, str(e)


def save_transaction(item):
    try:
        db.table("transaksi_investasi").insert(item).execute()
        return True, "Transaksi berhasil disimpan."
    except Exception as e:
        return False, str(e)


# =========================================================
# 5. FUNGSI BANTUAN
# =========================================================

def rupiah(value):
    return "Rp " + f"{int(value or 0):,}".replace(",", ".")


def periods():
    result = []
    current = START
    number = 1

    while current <= END:
        next_date = min(current + timedelta(days=9), END)
        result.append({
            "Periode": f"Panen {number}",
            "Mulai": current,
            "Selesai": next_date
        })
        current = next_date + timedelta(days=1)
        number += 1

    return result


def metric_card(label, value, note="", icon="📊"):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{icon} {label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# 6. MEMUAT DATA
# =========================================================

if not DB_OK:
    st.error("Database belum siap: " + DB_ERROR)
    st.info("Periksa koneksi Supabase dan izin akses tabel.")
    st.stop()

production = load_data("produksi_harian")
transactions = load_data("transaksi_investasi")

df = pd.DataFrame(production)

if df.empty:
    df = pd.DataFrame(columns=[
        "tanggal", "telur_dihasilkan", "telur_rusak",
        "telur_hilang", "ayam_mati", "ayam_hilang", "catatan"
    ])

if not df.empty:
    df["tanggal"] = pd.to_datetime(df["tanggal"]).dt.date

    numeric_cols = [
        "telur_dihasilkan", "telur_rusak", "telur_hilang",
        "ayam_mati", "ayam_hilang"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df = df.sort_values("tanggal")

tx = pd.DataFrame(transactions)

if tx.empty:
    tx = pd.DataFrame(columns=[
        "id", "tanggal", "jenis", "jumlah_ayam",
        "harga_per_ekor", "jumlah_uang", "catatan"
    ])

if not tx.empty:
    tx["tanggal"] = pd.to_datetime(tx["tanggal"]).dt.date
    for col in ["jumlah_ayam", "harga_per_ekor", "jumlah_uang"]:
        tx[col] = pd.to_numeric(tx[col], errors="coerce").fillna(0)

# =========================================================
# 7. PERHITUNGAN UTAMA
# =========================================================

for col in ["telur_dihasilkan", "telur_rusak", "telur_hilang",
            "ayam_mati", "ayam_hilang"]:
    if col not in df.columns:
        df[col] = 0

df["telur_bersih"] = (
    df["telur_dihasilkan"]
    - df["telur_rusak"]
    - df["telur_hilang"]
).clip(lower=0)

total_produksi = int(df["telur_dihasilkan"].sum())
total_rusak = int(df["telur_rusak"].sum())
total_hilang = int(df["telur_hilang"].sum())
total_bersih = int(df["telur_bersih"].sum())

omzet = total_bersih * PRICE
hak_investor = omzet * INVESTOR
hak_peternak = omzet * FARMER

total_mati = int(df["ayam_mati"].sum())
total_ayam_hilang = int(df["ayam_hilang"].sum())

ayam_aktif = max(0, HENS - total_mati - total_ayam_hilang)

pembayaran = 0
buyback_uang = 0
buyback_ayam = 0

if not tx.empty:
    tx["jenis"] = tx["jenis"].astype(str).str.lower().str.strip()

    pembayaran = tx.loc[
        tx["jenis"].isin(["pembayaran", "bayar", "pencairan"]),
        "jumlah_uang"
    ].sum()

    buyback_uang = tx.loc[
        tx["jenis"].isin(["buyback", "pembelian kembali"]),
        "jumlah_uang"
    ].sum()

    buyback_ayam = tx.loc[
        tx["jenis"].isin(["buyback", "pembelian kembali"]),
        "jumlah_ayam"
    ].sum()

sisa_pembayaran = hak_investor - pembayaran


# =========================================================
# 8. SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown("# 🥚 FARM MONITOR")
    st.caption("MONITORING INVESTASI PAKET 2")

    st.divider()

    menu = st.radio(
        "NAVIGASI MENU",
        [
            "🏠 Dashboard",
            "📝 Input Harian",
            "📅 Rekap Panen",
            "🐔 Monitoring Ayam",
            "💰 Keuangan & Buyback",
            "📊 Laporan"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.markdown("### INFORMASI INVESTASI")
    st.write("🐔 Jumlah awal:", HENS, "ekor")
    st.write("🥚 Harga telur:", rupiah(PRICE))
    st.write("👤 Investor:", "60%")
    st.write("🏡 Peternak:", "40%")

    st.divider()
    st.caption("Periode monitoring")
    st.write("21 Desember 2026")
    st.write("s.d. 20 Maret 2027")


# =========================================================
# 9. HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h1>🥚 Monitoring Investasi Ayam Petelur</h1>
    <p>Dashboard pemantauan produksi telur, kondisi ayam, panen dan keuangan investasi Paket 2.</p>
</div>
""", unsafe_allow_html=True)

if menu == "🏠 Dashboard":

    st.markdown('<div class="section-title">Ringkasan Performa Peternakan</div>',
                unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Telur Bersih", f"{total_bersih:,} butir",
                    "Setelah dikurangi telur rusak dan hilang", "🥚")

    with c2:
        metric_card("Total Omzet", rupiah(omzet),
                    "Berdasarkan telur bersih", "💵")

    with c3:
        metric_card("Hak Investor", rupiah(hak_investor),
                    "Pembagian hasil 60%", "👤")

    with c4:
        metric_card("Ayam Aktif", f"{ayam_aktif} ekor",
                    f"Dari {HENS} ekor awal", "🐔")

    st.markdown('<div class="section-title">Grafik Produksi Telur</div>',
                unsafe_allow_html=True)

    if not df.empty and total_produksi > 0:
        chart_df = df.copy()
        chart_df["tanggal"] = chart_df["tanggal"].astype(str)

        fig = px.bar(
            chart_df,
            x="tanggal",
            y="telur_bersih",
            title="Produksi Telur Bersih Harian",
            labels={
                "tanggal": "Tanggal",
                "telur_bersih": "Jumlah Telur"
            },
            color_discrete_sequence=["#2e8b57"]
        )

        fig.update_layout(
            plot_bgcolor="white",
            paper_bgcolor="white",
            font_color="#173e2b",
            margin=dict(l=10, r=10, t=50, b=10)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Belum ada data produksi. Silakan masukkan data melalui menu Input Harian.")

    st.markdown('<div class="section-title">Ringkasan Keuangan</div>',
                unsafe_allow_html=True)

    a, b, c = st.columns(3)

    with a:
        metric_card("Hak Investor", rupiah(hak_investor),
                    "60% dari omzet telur bersih", "👤")

    with b:
        metric_card("Sudah Dibayar", rupiah(pembayaran),
                    "Total transaksi pembayaran", "✅")

    with c:
        metric_card("Sisa Pembayaran", rupiah(sisa_pembayaran),
                    "Hak investor dikurangi pembayaran", "⏳")

    st.markdown('<div class="section-title">Kondisi Produksi</div>',
                unsafe_allow_html=True)

    x, y, z = st.columns(3)

    with x:
        metric_card("Telur Rusak", f"{total_rusak:,} butir", "", "⚠️")

    with y:
        metric_card("Telur Hilang", f"{total_hilang:,} butir", "", "📦")

    with z:
        metric_card("Ayam Mati / Hilang",
                    f"{total_mati + total_ayam_hilang} ekor",
                    "Akumulasi laporan", "🐔")


# =========================================================
# 10. INPUT HARIAN
# =========================================================

elif menu == "📝 Input Harian":

    st.markdown('<div class="section-title">📝 Input Produksi Harian</div>',
                unsafe_allow_html=True)

    st.write("Masukkan data produksi telur dan kondisi ayam setiap hari.")

    with st.form("form_produksi", clear_on_submit=True):

        tanggal = st.date_input(
            "Tanggal pencatatan",
            value=date.today(),
            min_value=START,
            max_value=END
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            telur = st.number_input(
                "🥚 Telur dihasilkan",
                min_value=0,
                step=1
            )

        with c2:
            rusak = st.number_input(
                "⚠️ Telur rusak",
                min_value=0,
                step=1
            )

        with c3:
            hilang = st.number_input(
                "📦 Telur hilang",
                min_value=0,
                step=1
            )

        st.markdown("### 🐔 Kondisi Ayam")

        a, b = st.columns(2)

        with a:
            mati = st.number_input(
                "Ayam mati",
                min_value=0,
                step=1
            )

        with b:
            ayam_hilang = st.number_input(
                "Ayam hilang",
                min_value=0,
                step=1
            )

        catatan = st.text_area(
            "Catatan tambahan",
            placeholder="Contoh: produksi menurun, ayam sakit, atau kondisi kandang..."
        )

        submit = st.form_submit_button(
            "💾 SIMPAN DATA PRODUKSI",
            use_container_width=True
        )

        if submit:
            if rusak + hilang > telur:
                st.error("Jumlah telur rusak dan hilang tidak boleh melebihi telur dihasilkan.")
            elif mati + ayam_hilang > HENS:
                st.error("Jumlah ayam mati dan hilang melebihi jumlah ayam awal.")
            else:
                item = {
                    "tanggal": tanggal.isoformat(),
                    "telur_dihasilkan": int(telur),
                    "telur_rusak": int(rusak),
                    "telur_hilang": int(hilang),
                    "ayam_mati": int(mati),
                    "ayam_hilang": int(ayam_hilang),
                    "catatan": catatan
                }

                ok, message = save_production(item)

                if ok:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)

    st.markdown("### Riwayat Input Terakhir")

    if not df.empty:
        st.dataframe(
            df.sort_values("tanggal", ascending=False),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Belum ada data input.")


# =========================================================
# 11. REKAP PANEN 10 HARI
# =========================================================

elif menu == "📅 Rekap Panen":

    st.markdown('<div class="section-title">📅 Rekap Panen Setiap 10 Hari</div>',
                unsafe_allow_html=True)

    summary = []

    for p in periods():

        start_date = p["Mulai"]
        end_date = p["Selesai"]

        part = df[
            (df["tanggal"] >= start_date) &
            (df["tanggal"] <= end_date)
        ]

        eggs = int(part["telur_dihasilkan"].sum())
        broken = int(part["telur_rusak"].sum())
        missing = int(part["telur_hilang"].sum())
        clean = max(0, eggs - broken - missing)

        sales = clean * PRICE

        summary.append({
            "Periode": p["Periode"],
            "Tanggal": f"{start_date:%d/%m/%Y} - {end_date:%d/%m/%Y}",
            "Telur Dihasilkan": eggs,
            "Telur Rusak": broken,
            "Telur Hilang": missing,
            "Telur Bersih": clean,
            "Omzet": sales,
            "Investor 60%": sales * INVESTOR,
            "Peternak 40%": sales * FARMER
        })

    recap = pd.DataFrame(summary)

    st.dataframe(
        recap,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Grafik Panen")

    fig = px.bar(
        recap,
        x="Periode",
        y="Telur Bersih",
        color_discrete_sequence=["#2e8b57"],
        title="Hasil Panen Bersih per Periode"
    )

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    st.plotly_chart(fig, use_container_width=True)


# =========================================================
# 12. MONITORING AYAM
# =========================================================

elif menu == "🐔 Monitoring Ayam":

    st.markdown('<div class="section-title">🐔 Monitoring Populasi Ayam</div>',
                unsafe_allow_html=True)

    a, b, c = st.columns(3)

    with a:
        metric_card("Populasi Awal", f"{HENS} ekor", "", "🐔")

    with b:
        metric_card("Ayam Mati", f"{total_mati} ekor", "", "⚠️")

    with c:
        metric_card("Ayam Aktif", f"{ayam_aktif} ekor", "", "✅")

    st.markdown("### Riwayat Kondisi Ayam")

    if not df.empty:
        chicken_df = df[[
            "tanggal", "ayam_mati", "ayam_hilang", "catatan"
        ]].copy()

        st.dataframe(
            chicken_df.sort_values("tanggal", ascending=False),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Belum ada laporan kondisi ayam.")

    if HENS > 0:
        survival = ayam_aktif / HENS * 100

        st.markdown("### Persentase Ayam Aktif")
        st.progress(min(survival / 100, 1.0))
        st.write(f"**{survival:.1f}%** populasi awal masih aktif.")


# =========================================================
# 13. KEUANGAN DAN BUYBACK
# =========================================================

elif menu == "💰 Keuangan & Buyback":

    st.markdown('<div class="section-title">💰 Keuangan dan Buyback</div>',
                unsafe_allow_html=True)

    a, b, c = st.columns(3)

    with a:
        metric_card("Hak Investor", rupiah(hak_investor), "", "👤")

    with b:
        metric_card("Sudah Dibayar", rupiah(pembayaran), "", "✅")

    with c:
        metric_card("Sisa Hak Investor", rupiah(sisa_pembayaran), "", "⏳")

    st.markdown("### Catat Transaksi")

    with st.form("form_transaksi", clear_on_submit=True):

        tanggal_tx = st.date_input(
            "Tanggal transaksi",
            value=date.today(),
            key="tanggal_tx"
        )

        jenis = st.selectbox(
            "Jenis transaksi",
            ["pembayaran", "buyback"]
        )

        col1, col2 = st.columns(2)

        with col1:
            jumlah_ayam = st.number_input(
                "Jumlah ayam (ekor)",
                min_value=0,
                step=1
            )

        with col2:
            harga_ekor = st.number_input(
                "Harga per ekor (Rp)",
                min_value=0,
                step=1000
            )

        jumlah_uang = st.number_input(
            "Jumlah uang (Rp)",
            min_value=0,
            step=10000
        )

        catatan_tx = st.text_area(
            "Catatan transaksi",
            key="catatan_tx"
        )

        simpan_tx = st.form_submit_button(
            "💾 SIMPAN TRANSAKSI",
            use_container_width=True
        )

        if simpan_tx:

            item = {
                "tanggal": tanggal_tx.isoformat(),
                "jenis": jenis,
                "jumlah_ayam": int(jumlah_ayam),
                "harga_per_ekor": int(harga_ekor),
                "jumlah_uang": int(jumlah_uang),
                "catatan": catatan_tx
            }

            ok, message = save_transaction(item)

            if ok:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.markdown("### Riwayat Transaksi")

    if not tx.empty:
        st.dataframe(
            tx.sort_values("tanggal", ascending=False),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Belum ada transaksi.")


# =========================================================
# 14. LAPORAN
# =========================================================

elif menu == "📊 Laporan":

    st.markdown('<div class="section-title">📊 Laporan Investasi</div>',
                unsafe_allow_html=True)

    st.markdown("### Ringkasan Produksi")

    report = df.copy()

    if not report.empty:
        report["tanggal"] = report["tanggal"].astype(str)

        st.dataframe(
            report,
            use_container_width=True,
            hide_index=True
        )

        csv_production = report.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "⬇️ Download Laporan Produksi CSV",
            data=csv_production,
            file_name="laporan_produksi_ayam.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info("Belum ada laporan produksi.")

    st.markdown("### Laporan Transaksi")

    if not tx.empty:

        tx_report = tx.copy()
        tx_report["tanggal"] = tx_report["tanggal"].astype(str)

        st.dataframe(
            tx_report,
            use_container_width=True,
            hide_index=True
        )

        csv_tx = tx_report.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "⬇️ Download Laporan Transaksi CSV",
            data=csv_tx,
            file_name="laporan_transaksi_ayam.csv",
            mime="text/csv",
            use_container_width=True
        )

    else:
        st.info("Belum ada transaksi.")

    st.markdown("### Ringkasan Keuangan")

    finance = pd.DataFrame([
        ["Total Telur Bersih", total_bersih],
        ["Omzet", omzet],
        ["Hak Investor 60%", hak_investor],
        ["Hak Peternak 40%", hak_peternak],
        ["Sudah Dibayar", pembayaran],
        ["Sisa Pembayaran", sisa_pembayaran],
        ["Nilai Buyback", buyback_uang]
    ], columns=["Keterangan", "Nilai"])

    st.dataframe(finance, use_container_width=True, hide_index=True)

    st.download_button(
        "⬇️ Download Ringkasan Keuangan CSV",
        data=finance.to_csv(index=False).encode("utf-8-sig"),
        file_name="ringkasan_keuangan.csv",
        mime="text/csv",
        use_container_width=True
    )


# =========================================================
# 15. FOOTER
# =========================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; color:#829087; padding:15px;">
    <b>🥚 FARM MONITOR — PAKET 2</b><br>
    Monitoring Investasi Ayam Petelur<br>
    <small>Data produksi dan keuangan tersimpan di Supabase.</small>
</div>
""", unsafe_allow_html=True)
