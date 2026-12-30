import streamlit as st
import pandas as pd
from datetime import date, timedelta
from supabase import create_client

START, END, HENS, PRICE, INVESTOR, FARMER = date(2026,12,21), date(2027,3,20), 6, 4000, .60, .40
st.set_page_config(page_title="Monitoring Investasi Paket 2", page_icon="🥚", layout="wide")

def secret(k, default=""):
    try: return st.secrets.get(k, default)
    except Exception: return default

password = secret("APP_PASSWORD")
if not password:
    st.error("Atur APP_PASSWORD pada Streamlit Cloud → App settings → Secrets.")
    st.stop()
if not st.session_state.get("login"):
    st.title("🥚 Monitoring Investasi Paket 2")
    with st.form("login"):
        p = st.text_input("Password aplikasi", type="password")
        if st.form_submit_button("Masuk", type="primary"):
            if p == password:
                st.session_state.login = True
                st.rerun()
            else: st.error("Password salah.")
    st.stop()

@st.cache_resource
def dbconn():
    u, k = secret("SUPABASE_URL"), secret("SUPABASE_KEY")
    return create_client(u,k) if u and k else None

db = dbconn()
def load(table):
    if db: return db.table(table).select("*").execute().data or []
    return st.session_state.get("local_"+table, [])
def save(table, item, conflict):
    if db: db.table(table).upsert(item, on_conflict=conflict).execute()
    else:
        a=st.session_state.setdefault("local_"+table, [])
        if table=="produksi_harian": a[:]=[x for x in a if x["tanggal"]!=item["tanggal"]]
        a.append(item)
def money(x): return "Rp"+f"{int(x):,}".replace(",",".")
def periods():
    a=[]; s=START; n=1
    while s<=END:
        e=min(s+timedelta(days=9),END); a.append((n,s,e)); s=e+timedelta(days=1); n+=1
    return a

st.title("🥚 Monitoring Investasi Ayam Petelur — Paket 2")
st.caption("Periode 21 Desember 2026 – 20 Maret 2027 | Panen setiap 10 hari")
if db: st.sidebar.success("Database cloud terhubung")
else: st.sidebar.warning("Mode lokal sementara; data belum permanen.")
if st.sidebar.button("Keluar"):
    st.session_state.login=False; st.rerun()

try:
    raw=load("produksi_harian"); txraw=load("transaksi_investasi")
except Exception as e:
    st.error(f"Database belum siap: {e}"); st.stop()

d=pd.DataFrame(raw)
if d.empty:
    d=pd.DataFrame(columns=["tanggal","telur_dihasilkan","telur_rusak","telur_hilang","ayam_mati","ayam_hilang","catatan"])
else:
    d["tanggal"]=pd.to_datetime(d["tanggal"]).dt.date
    for c in ["telur_dihasilkan","telur_rusak","telur_hilang","ayam_mati","ayam_hilang"]: d[c]=pd.to_numeric(d[c],errors="coerce").fillna(0).astype(int)
    d=d.sort_values("tanggal").reset_index(drop=True)
    d["minus_telur"]=d.telur_rusak+d.telur_hilang
    d["telur_bersih"]=d.telur_dihasilkan-d.minus_telur
    d["ayam_keluar"]=d.ayam_mati+d.ayam_hilang
    d["ayam_aktif"]=HENS-d.ayam_keluar.cumsum()
    d["omzet"]=d.telur_bersih*PRICE
    d["hak_investor"]=d.omzet*INVESTOR
    d["hak_peternak"]=d.omzet*FARMER

tx=pd.DataFrame(txraw)
if tx.empty: tx=pd.DataFrame(columns=["id","tanggal","jenis","jumlah_ayam","harga_per_ekor","jumlah_uang","catatan"])
else:
    tx["tanggal"]=pd.to_datetime(tx.tanggal).dt.date
    tx["jumlah_uang"]=pd.to_numeric(tx.jumlah_uang,errors="coerce").fillna(0)

eggs=int(d.telur_dihasilkan.sum()) if not d.empty else 0
minus=int((d.telur_rusak.sum()+d.telur_hilang.sum())) if not d.empty else 0
net=eggs-minus; omzet=net*PRICE; due=omzet*INVESTOR; farmer=omzet*FARMER
paid=tx.loc[tx.jenis=="Pembayaran bagi hasil","jumlah_uang"].sum() if not tx.empty else 0
buyback=tx.loc[tx.jenis=="Buyback ayam","jumlah_uang"].sum() if not tx.empty else 0
out=int((d.ayam_mati.sum()+d.ayam_hilang.sum())) if not d.empty else 0
alive=max(0,HENS-out)

t=st.tabs(["Dashboard","Input harian","Rekap panen","Monitoring ayam","Keuangan & buyback","Laporan"])
with t[0]:
    st.subheader("Ringkasan investasi")
    a,b,c=st.columns(3); a.metric("Ayam awal",f"{HENS} ekor"); b.metric("Estimasi ayam tersisa",f"{alive} ekor"); c.metric("Telur bersih",f"{net:,} butir".replace(",",".")) 
    a,b,c=st.columns(3); a.metric("Omzet telur bersih",money(omzet)); b.metric("Hak investor 60%",money(due)); c.metric("Hak belum dibayar",money(due-paid))
    a,b,c,d1=st.columns(4); a.metric("Telur dihasilkan",eggs); b.metric("Minus telur",minus); c.metric("Pembayaran diterima",money(paid)); d1.metric("Buyback tercatat",money(buyback))
    if not d.empty: st.line_chart(d.set_index(pd.to_datetime(d.tanggal))[["telur_dihasilkan","telur_bersih"]])
    else: st.info("Belum ada data. Mulai dari menu Input harian.")
    st.caption("Hak investor = (telur bersih × Rp4.000) × 60%. Piutang = hak investor dikurangi pembayaran bagi hasil yang sudah dicatat.")

with t[1]:
    st.subheader("Input produksi harian")
    st.write("Input jumlah telur TOTAL dari seluruh ayam pada hari tersebut, bukan angka per ekor.")
    with st.form("input",clear_on_submit=True):
        a,b=st.columns(2)
        day=a.date_input("Tanggal",value=max(START,min(date.today(),END)),min_value=START,max_value=END)
        produced=b.number_input("Telur dihasilkan (butir)",min_value=0,step=1)
        a,b=st.columns(2)
        broken=a.number_input("Telur rusak/pecah",min_value=0,step=1)
        lostegg=b.number_input("Telur hilang/tidak terhitung",min_value=0,step=1)
        a,b=st.columns(2)
        dead=a.number_input("Ayam mati hari ini",min_value=0,max_value=HENS,step=1)
        losthen=b.number_input("Ayam hilang hari ini",min_value=0,max_value=HENS,step=1)
        note=st.text_area("Catatan")
        if st.form_submit_button("Simpan data",type="primary",use_container_width=True):
            prior=d[d.tanggal<day] if not d.empty else pd.DataFrame()
            prev=int((prior.ayam_mati+prior.ayam_hilang).sum()) if not prior.empty else 0
            if broken+lostegg>produced: st.error("Telur rusak dan hilang tidak boleh melebihi telur dihasilkan.")
            elif prev+dead+losthen>HENS: st.error("Jumlah ayam mati/hilang kumulatif melebihi 6 ekor.")
            else:
                save("produksi_harian",{"tanggal":day.isoformat(),"telur_dihasilkan":int(produced),"telur_rusak":int(broken),"telur_hilang":int(lostegg),"ayam_mati":int(dead),"ayam_hilang":int(losthen),"catatan":note},"tanggal")
                st.success("Data tersimpan."); st.rerun()
    st.info("Indikator target: 1–2 telur per ayam aktif per hari. Jumlah telur aktual tetap diinput sebagai total seluruh ayam.")

with t[2]:
    st.subheader("Rekap panen 10 hari")
    rows=[]
    for n,s,e in periods():
        q=d[(d.tanggal>=s)&(d.tanggal<=e)] if not d.empty else pd.DataFrame()
        prod=int(q.telur_dihasilkan.sum()) if not q.empty else 0
        mi=int(q.telur_rusak.sum()+q.telur_hilang.sum()) if not q.empty else 0
        clean=prod-mi; sales=clean*PRICE
        rows.append({"Panen":n,"Tanggal":f"{s:%d-%m-%Y} s/d {e:%d-%m-%Y}","Hari tercatat":q.tanggal.nunique() if not q.empty else 0,"Telur kotor":prod,"Minus":mi,"Telur bersih":clean,"Omzet":money(sales),"Investor 60%":money(sales*INVESTOR),"Peternak 40%":money(sales*FARMER)})
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    st.caption("Tanggal panen mengikuti blok 10 hari mulai 21 Desember 2026. Periode terakhir 11–20 Maret 2027.")

with t[3]:
    st.subheader("Monitoring aset ayam")
    a,b,c=st.columns(3)
    a.metric("Ayam awal",HENS); b.metric("Mati",int(d.ayam_mati.sum()) if not d.empty else 0); c.metric("Hilang",int(d.ayam_hilang.sum()) if not d.empty else 0)
    st.metric("Estimasi ayam tersisa",f"{alive} ekor")
    if not d.empty: st.dataframe(d[["tanggal","ayam_mati","ayam_hilang","ayam_aktif","catatan"]],use_container_width=True,hide_index=True)
    else: st.info("Belum ada laporan ayam mati/hilang.")

with t[4]:
    st.subheader("Keuangan dan buyback")
    a,b,c=st.columns(3); a.metric("Hak investor",money(due)); b.metric("Sudah dibayar",money(paid)); c.metric("Piutang bagi hasil",money(due-paid))
    st.markdown("**Catat pembayaran bagi hasil**")
    with st.form("payout",clear_on_submit=True):
        pdte=st.date_input("Tanggal menerima pembayaran",value=date.today(),key="pd")
        amount=st.number_input("Jumlah diterima (Rp)",min_value=0,step=10000)
        desc=st.text_input("Keterangan pembayaran",placeholder="Contoh: panen periode 1")
        if st.form_submit_button("Simpan pembayaran") and amount>0:
            save("transaksi_investasi",{"tanggal":pdte.isoformat(),"jenis":"Pembayaran bagi hasil","jumlah_ayam":0,"harga_per_ekor":0,"jumlah_uang":int(amount),"catatan":desc},"id")
            st.success("Pembayaran dicatat."); st.rerun()
    st.divider(); st.markdown("**Catat buyback ayam**")
    st.caption("Acuan kesepakatan: Rp40.000–Rp50.000/ekor. Masukkan harga aktual yang disepakati.")
    with st.form("buy",clear_on_submit=True):
        bd=st.date_input("Tanggal buyback",value=date.today(),key="bd")
        qty=st.number_input("Jumlah ayam dibuyback",min_value=1,max_value=HENS,step=1)
        price=st.number_input("Harga buyback per ekor (Rp)",min_value=0,step=1000,value=45000)
        memo=st.text_input("Catatan / bukti")
        if st.form_submit_button("Simpan buyback") and price>0:
            save("transaksi_investasi",{"tanggal":bd.isoformat(),"jenis":"Buyback ayam","jumlah_ayam":int(qty),"harga_per_ekor":int(price),"jumlah_uang":int(qty*price),"catatan":memo},"id")
            st.success(f"Buyback tercatat: {money(qty*price)}"); st.rerun()
    if not tx.empty: st.dataframe(tx[["tanggal","jenis","jumlah_ayam","harga_per_ekor","jumlah_uang","catatan"]],use_container_width=True,hide_index=True)

with t[5]:
    st.subheader("Unduh laporan")
    if not d.empty:
        cols=["tanggal","telur_dihasilkan","telur_rusak","telur_hilang","minus_telur","telur_bersih","omzet","hak_investor","hak_peternak","ayam_mati","ayam_hilang","ayam_aktif","catatan"]
        st.download_button("Download laporan produksi CSV",d[cols].to_csv(index=False).encode("utf-8-sig"),"laporan_produksi_paket2.csv","text/csv")
    else: st.info("Belum ada data produksi.")
    if not tx.empty: st.download_button("Download transaksi CSV",tx.to_csv(index=False).encode("utf-8-sig"),"transaksi_paket2.csv","text/csv")
