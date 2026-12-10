import sqlite3
import pandas as pd

DB_PATH = "data/lq45.db"
SQL_PATH = "sql/01_daily_returns.sql"


def jalankan_transformasi_sql():
    # 1. Baca isi file query SQL
    with open(SQL_PATH, "r", encoding="utf-8") as f:
        query_sql = f.read()

    # 2. Eksekusi query di dalam database SQLite
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(query_sql)

    # 3. Cek hasil tabel baru 'daily_returns'
    df_cek = pd.read_sql("SELECT COUNT(*) AS total_baris, COUNT(DISTINCT ticker) AS total_ticker FROM daily_returns;", conn)
    contoh = pd.read_sql("SELECT date, ticker, adj_close, ROUND(daily_return * 100, 2) AS return_persen, ROUND(sma_20, 2) AS sma_20 FROM daily_returns WHERE ticker = 'BBCA.JK' LIMIT 5;", conn)
    conn.close()

    print("--- LAYER 3: TRANSFORMASI SQL BERHASIL ---")
    print(f"Total baris di 'daily_returns' : {df_cek['total_baris'].iloc[0]:,}")
    print(f"Jumlah ticker diproses         : {df_cek['total_ticker'].iloc[0]} ticker\n")
    print("Contoh 5 baris pertama BBCA.JK:")
    print(contoh.to_string(index=False))


if __name__ == "__main__":
    jalankan_transformasi_sql()