import sqlite3
from datetime import datetime, timezone
import pandas as pd

Db_path = "data/lq45.db"

def clean_data():
    conn = sqlite3.connect(Db_path)

    # 1.Baca Data Mentah dari Layer 1(ingest.py)
    df =pd.read_sql_query("SELECT * FROM raw_prices", conn)
    jumlah_awal = len(df)
    print(f'Membaca {jumlah_awal:,} baris data mentah dari tabel raw_prices')

    #2. Hapus baris duplikat (jika ada)
    df = df.drop_duplicates(subset=["date", "ticker"], keep="last")
    setelah_dedup= len(df)
    buang_duplikat = jumlah_awal - setelah_dedup

    #3. Hapus baris Nan pada kolom harga utama
    kolom_harga = ["open", "high", "low", "close", "adj_close"]
    df = df.dropna(subset=kolom_harga)
    setelah_dropna = len(df)
    buang_nan = setelah_dedup - setelah_dropna

    #4. Hapus baris dengan harga nol atau negatif
    kondis_valid = (df[kolom_harga] > 0).all(axis=1)
    df = df[kondis_valid].copy()
    setelah_valid = len(df)
    buang_invalid = setelah_dropna - setelah_valid

    # Urutkan data berdasarkan ticker dan tanggal secara rapi
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

    # 5. Cek lonjakan harian ekstrem (> 35% dalam sehari di adj_close)
    df["pct_change_cek"] = df.groupby("ticker")["adj_close"].pct_change()
    anomali = df[df["pct_change_cek"].abs() > 0.35]
    if len(anomali) > 0:
        print(f"[PERINGATAN] Ditemukan {len(anomali)} baris dengan lonjakan > 35%:")
        print(anomali[["date", "ticker", "adj_close", "pct_change_cek"]])
    else:
        print("Cek anomali lonjakan harga (>35%): AMAN (0 temuan).")

    # Hapus kolom bantu sementara sebelum disimpan
    df_clean = df.drop(columns=["pct_change_cek"])

    # 6. Satpam Otomatis (Assertions) - Wajib lolos 100% sebelum simpan!
    assert df_clean.duplicated(subset=["ticker", "date"]).sum() == 0, "ERROR: Masih ada tanggal duplikat!"
    assert df_clean[kolom_harga].isna().sum().sum() == 0, "ERROR: Masih ada data kosong (NaN)!"
    assert (df_clean[kolom_harga] <= 0).sum().sum() == 0, "ERROR: Masih ada harga nol/negatif!"

    # 7. Simpan data bersih ke tabel 'clean_prices'
    df_clean.to_sql("clean_prices", conn, if_exists="replace", index=False)

    # 8. Catat laporan pembersihan ke tabel 'cleaning_audit_log'
    audit_log = pd.DataFrame([{
        "cleaned_at": datetime.now(timezone.utc).isoformat(),
        "rows_raw": jumlah_awal,
        "rows_dropped_duplicate": buang_duplikat,
        "rows_dropped_null": buang_nan,
        "rows_dropped_invalid_price": buang_invalid,
        "rows_clean": len(df_clean),
    }])
    audit_log.to_sql("cleaning_audit_log", conn, if_exists="append", index=False)
    conn.close()

    print("\n--- RINGKASAN CLEANING (AUDIT LOG) ---")
    print(f"Baris awal (raw_prices)   : {jumlah_awal:,}")
    print(f"Dibuang (duplikat)        : {buang_duplikat:,}")
    print(f"Dibuang (data kosong)     : {buang_nan:,}")
    print(f"Dibuang (harga <= 0)      : {buang_invalid:,}")
    print(f"Baris akhir (clean_prices): {len(df_clean):,}")


if __name__ == "__main__":
    clean_data()