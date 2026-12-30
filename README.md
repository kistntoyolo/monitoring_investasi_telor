# Monitoring Investasi Ayam Petelur Paket 2

Parameter awal: 6 ayam, harga telur Rp4.000/butir, investor 60%, peternak 40%, buyback Rp40.000–Rp50.000/ekor, tanggal 21 Desember 2026–20 Maret 2027, panen setiap 10 hari.

## Jalankan lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Database online
1. Buat project di https://supabase.com/
2. Jalankan seluruh isi `schema.sql` di SQL Editor.
3. Salin Project URL dan anon/public key dari Project Settings → API.
4. Di Streamlit Community Cloud → App settings → Secrets, isi:
```toml
SUPABASE_URL = "https://PROJECT_ID.supabase.co"
SUPABASE_KEY = "SUPABASE_ANON_KEY"
APP_PASSWORD = "PASSWORD_LOGIN_APLIKASI_YANG_KUAT"
```
5. Jangan unggah key atau secrets ke GitHub.

## Deploy HP
Upload file repository ini ke GitHub, buka https://share.streamlit.io/, pilih repository dan `app.py`, masukkan Secrets, lalu Deploy.

## Rumus
Minus telur = telur rusak + telur hilang.
Telur bersih = telur dihasilkan - minus telur.
Omzet = telur bersih × Rp4.000.
Hak investor = omzet × 60%.
Hak peternak = omzet × 40%.
Piutang = hak investor - pembayaran bagi hasil yang sudah dicatat.
Ayam tersisa = 6 - kumulatif ayam mati - kumulatif ayam hilang.

Catatan: input produksi adalah total telur seluruh ayam per hari. Angka produksi dihitung berdasarkan data yang dimasukkan dan bukan verifikasi independen atas laporan peternak. Buyback dicatat terpisah dari bagi hasil.
