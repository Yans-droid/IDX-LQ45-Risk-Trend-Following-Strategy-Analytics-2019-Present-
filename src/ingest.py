import sqlite3
from datetime import datetime, timezone
import pandas as pd
import yfinance as yf

# 1. Daftar perwakilan saham LQ45 + IHSG (^JKSE)
# 10 saham LQ45 yang dipilih mewakili sektor-sektor utama di Indonesia, ditambah IHSG sebagai benchmark.
TICKERS = [
    "^JKSE",    # Indeks Harga Saham Gabungan (Benchmark)
    "BBCA.JK",  # Perbankan
    "BBRI.JK",  # Perbankan
    "BMRI.JK",  # Perbankan
    "TLKM.JK",  # Telekomunikasi
    "ASII.JK",  # Otomotif & Konglomerasi
    "UNVR.JK",  # Barang Konsumer
    "ICBP.JK",  # Makanan & Minuman
    "ADRO.JK",  # Energi & Batu Bara
    "ANTM.JK",  # Tambang Mineral
    "AMRT.JK",  # Ritel
]

DB_PATH = "data/lq45.db"
START_DATE = "2019-01-01"


def tarik_data_mentah():
    waktu_tarik = datetime.now(timezone.utc).isoformat()
    kumpulan_data = []

    print(f"Mulai menarik {len(TICKERS)} ticker dari {START_DATE}...")

    for ticker in TICKERS:
        print(f"  -> Downloading {ticker}...")
        # auto_adjust=False supaya kita simpan harga asli & harga penyesuaian secara utuh
        df = yf.download(ticker, start=START_DATE, auto_adjust=False, progress=False)

        if df.empty:
            print(f"  [PERINGATAN] Data kosong untuk {ticker}")
            continue

        # Rapikan nama kolom jika yfinance mengembalikan MultiIndex
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.reset_index()
        df["ticker"] = ticker
        df["ingested_at"] = waktu_tarik

        # Standarisasi nama kolom jadi huruf kecil semua
        df = df.rename(columns={
            "Date": "date",
            "Open": "open",
            "High": "high",
            "Low": "low",
            "Close": "close",
            "Adj Close": "adj_close",
            "Volume": "volume",
        })

        # Format tanggal ke string YYYY-MM-DD agar rapi di SQLite
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")

        kolom_wajib = ["date", "ticker", "open", "high", "low", "close", "adj_close", "volume", "ingested_at"]
        kumpulan_data.append(df[kolom_wajib])

    # Gabungkan semua saham menjadi satu tabel besar
    df_final = pd.concat(kumpulan_data, ignore_index=True)

    # Simpan ke database SQLite di tabel 'raw_prices'
    conn = sqlite3.connect(DB_PATH)
    df_final.to_sql("raw_prices", conn, if_exists="append", index=False)
    conn.close()

    print(f"\nSelesai! Total {len(df_final):,} baris disimpan ke tabel 'raw_prices' ({DB_PATH}).")


if __name__ == "__main__":
    tarik_data_mentah()