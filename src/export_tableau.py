import os
import sqlite3
import pandas as pd

DB_PATH = "data/lq45.db"
EXPORT_DIR = "data/tableau_export"


def ekspor_untuk_tableau():
    os.makedirs(EXPORT_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    # 3 tabel matang yang siap divisualisasikan di Tableau
    tabel_ekspor = ["daily_returns", "stock_metrics", "backtest_results"]

    for nama_tabel in tabel_ekspor:
        df = pd.read_sql(f"SELECT * FROM {nama_tabel}", conn)
        jalur_csv = os.path.join(EXPORT_DIR, f"{nama_tabel}.csv")
        df.to_csv(jalur_csv, index=False)
        print(f"Berhasil ekspor {len(df):,} baris -> {jalur_csv}")

    conn.close()
    print("\nSiap! Buka Tableau dan hubungkan ke 3 file CSV di folder 'data/tableau_export/'.")


if __name__ == "__main__":
    ekspor_untuk_tableau()