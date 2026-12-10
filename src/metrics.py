import sqlite3
from datetime import datetime, timezone
import numpy as np
import pandas as pd

# --- ASUMSI EKSPLISIT (Wajib dicatat untuk transparansi analisis) ---
DB_PATH = "data/lq45.db"
BENCHMARK_TICKER = "^JKSE"
TRADING_DAYS = 252
RISK_FREE_RATE = 0.06  # Asumsi yield SBN / BI Rate 6.0% per tahun


def hitung_drawdown_dan_recovery(seri_return: pd.Series):
    """Menghitung penurunan terdalam (max drawdown) dan durasi balik modal (hari)."""
    kumulatif = (1 + seri_return).cumprod()
    puncak = kumulatif.cummax()
    drawdown = kumulatif / puncak - 1

    max_dd = drawdown.min()
    tgl_lembah = drawdown.idxmin()
    tgl_puncak = kumulatif[:tgl_lembah].idxmax()

    # Cari kapan drawdown kembali menyentuh 0 setelah titik lembah
    setelah_lembah = drawdown[tgl_lembah:]
    sudah_pulih = setelah_lembah[setelah_lembah == 0]

    if len(sudah_pulih) > 0:
        tgl_pulih = sudah_pulih.index[0]
        recovery_days = (tgl_pulih - tgl_puncak).days
    else:
        recovery_days = None  # Belum pulih sampai tanggal data terakhir

    return max_dd, str(tgl_lembah.date()), recovery_days


def jalankan_analisis_metrik():
    conn = sqlite3.connect(DB_PATH)

    # 1. Ambil data matang dari Layer 3 (Single Source of Truth)
    df = pd.read_sql("SELECT date, ticker, daily_return FROM daily_returns", conn)
    df["date"] = pd.to_datetime(df["date"])

    # Pisahkan return IHSG sebagai patokan (benchmark)
    df_bench = (
        df[df["ticker"] == BENCHMARK_TICKER]
        .set_index("date")["daily_return"]
        .rename("benchmark_return")
    )

    hasil_metrik = []
    waktu_hitung = datetime.now(timezone.utc).isoformat()

    # 2. Loop setiap ticker untuk menghitung seluruh metrik risiko & imbal hasil
    for ticker, grup in df.groupby("ticker"):
        grup = grup.sort_values("date").set_index("date")
        ret = grup["daily_return"]

        # Return & Volatilitas Tahunan
        ann_return = ret.mean() * TRADING_DAYS
        ann_vol = ret.std() * np.sqrt(TRADING_DAYS)
        sharpe = (ann_return - RISK_FREE_RATE) / ann_vol

        # Drawdown & Recovery
        max_dd, tgl_lembah, rec_days = hitung_drawdown_dan_recovery(ret)

        # Korelasi & Beta terhadap IHSG (inner join tanggal agar akurat)
        gabung = pd.concat([ret, df_bench], axis=1).dropna()
        korelasi = gabung["daily_return"].corr(gabung["benchmark_return"])
        beta = gabung.cov().loc["daily_return", "benchmark_return"] / gabung["benchmark_return"].var()

        hasil_metrik.append({
            "ticker": ticker,
            "jumlah_hari": len(ret),
            "annual_return": round(ann_return, 4),
            "annual_volatility": round(ann_vol, 4),
            "sharpe_ratio": round(sharpe, 2),
            "max_drawdown": round(max_dd, 4),
            "max_dd_date": tgl_lembah,
            "recovery_days": rec_days,
            "corr_vs_ihsg": round(korelasi, 2),
            "beta_vs_ihsg": round(beta, 2),
            "risk_free_rate_used": RISK_FREE_RATE,
            "calculated_at": waktu_hitung,
        })

    df_metrik = pd.DataFrame(hasil_metrik).sort_values("sharpe_ratio", ascending=False)

    # 3. Simpan ke tabel 'stock_metrics' di SQLite
    df_metrik.to_sql("stock_metrics", conn, if_exists="replace", index=False)
    conn.close()

    # 4. Tampilkan papan peringkat yang mudah dibaca di terminal
    tampil = df_metrik[[
        "ticker", "annual_return", "annual_volatility",
        "sharpe_ratio", "max_drawdown", "recovery_days", "beta_vs_ihsg"
    ]].copy()
    tampil["annual_return"] = tampil["annual_return"].map("{:.1%}".format)
    tampil["annual_volatility"] = tampil["annual_volatility"].map("{:.1%}".format)
    tampil["max_drawdown"] = tampil["max_drawdown"].map("{:.1%}".format)

    print("--- LAYER 4: RINGKASAN METRIK RISIKO & RETURN (DIURUTKAN DARI SHARPE TERTINGGI) ---")
    print(tampil.to_string(index=False))


if __name__ == "__main__":
    jalankan_analisis_metrik()