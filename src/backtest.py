import sqlite3
from datetime import datetime, timezone
import numpy as np
import pandas as pd

# --- ASUMSI EKSPLISIT BACKTEST ---
DB_PATH = "data/lq45.db"
FEE_TRANSAKSI = 0.002  # 0.20% per transaksi beli atau jual (standar broker + pajak BEI)


def jalankan_backtest():
    conn = sqlite3.connect(DB_PATH)

    # 1. Ambil data & indikator teknikal matang dari Layer 3 (SQL)
    query = """
    SELECT date, ticker, daily_return, sma_20, sma_50
    FROM daily_returns
    ORDER BY ticker, date ASC
    """
    df = pd.read_sql(query, conn)

    hasil_backtest = []
    waktu_run = datetime.now(timezone.utc).isoformat()

    # 2. Jalankan simulasi untuk setiap ticker secara terpisah
    for ticker, grup in df.groupby("ticker"):
        grup = grup.sort_values("date").copy()

        # Buang 50 hari pertama agar perbandingan adil (SMA 50 mulai valid di hari ke-50)
        grup = grup.iloc[49:].copy()

        # Sinyal: 1 = tren naik (pegang saham), 0 = tren turun (pegang cash)
        grup["sinyal"] = np.where(grup["sma_20"] > grup["sma_50"], 1, 0)

        # WAJIB: Geser 1 hari ke depan agar tidak ada lookahead bias!
        grup["posisi"] = grup["sinyal"].shift(1).fillna(0)

        # Hitung kapan terjadi perpindahan posisi (beli atau jual)
        grup["transaksi"] = grup["posisi"].diff().abs().fillna(0)

        # Return harian setelah dipotong fee transaksi
        grup["ret_strategi"] = (grup["posisi"] * grup["daily_return"]) - (grup["transaksi"] * FEE_TRANSAKSI)

        # Hitung pertumbuhan modal awal Rp 1
        akhir_bh = (1 + grup["daily_return"]).prod()
        akhir_strategi = (1 + grup["ret_strategi"]).prod()
        selisih = akhir_strategi - akhir_bh

        hasil_backtest.append({
            "ticker": ticker,
            "total_transaksi": int(grup["transaksi"].sum()),
            "akhir_rp1_buy_hold": round(akhir_bh, 2),
            "akhir_rp1_strategi": round(akhir_strategi, 2),
            "selisih_strategi_vs_bh": round(selisih, 2),
            "pemenang": "Strategi SMA" if akhir_strategi > akhir_bh else "Buy & Hold",
            "fee_used": FEE_TRANSAKSI,
            "tested_at": waktu_run,
        })

    df_hasil = pd.DataFrame(hasil_backtest).sort_values("selisih_strategi_vs_bh", ascending=False)

    # 3. Simpan hasil backtest ke database SQLite
    df_hasil.to_sql("backtest_results", conn, if_exists="replace", index=False)
    conn.close()

    # 4. Tampilkan papan skor adu strategi di terminal
    print("--- LAYER 5: ADU STRATEGI SMA 20/50 VS BUY & HOLD (MODAL AWAL RP 1, FEE 0.2%) ---")
    tampil = df_hasil[[
        "ticker", "total_transaksi", "akhir_rp1_buy_hold",
        "akhir_rp1_strategi", "selisih_strategi_vs_bh", "pemenang"
    ]]
    print(tampil.to_string(index=False))


if __name__ == "__main__":
    jalankan_backtest()