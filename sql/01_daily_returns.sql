-- Hapus tabel lama jika skrip dijalankan ulang (biar selalu fresh)
DROP TABLE IF EXISTS daily_returns;

-- Buat tabel analitik baru langsung dari clean_prices
CREATE TABLE daily_returns AS
WITH harga_kemarin AS (
    SELECT
        date,
        ticker,
        close,
        adj_close,
        volume,
        -- Ambil harga adj_close 1 hari bursa sebelumnya per masing-masing saham
        LAG(adj_close, 1) OVER (
            PARTITION BY ticker
            ORDER BY date ASC
        ) AS prev_adj_close,
        -- Hitung rata-rata harga 20 hari (SMA 20) langsung di SQL
        AVG(adj_close) OVER (
            PARTITION BY ticker
            ORDER BY date ASC
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) AS sma_20,
        -- Hitung rata-rata harga 50 hari (SMA 50) langsung di SQL
        AVG(adj_close) OVER (
            PARTITION BY ticker
            ORDER BY date ASC
            ROWS BETWEEN 49 PRECEDING AND CURRENT ROW
        ) AS sma_50
    FROM clean_prices
)
SELECT
    date,
    ticker,
    close,
    adj_close,
    prev_adj_close,
    volume,
    -- Rumus Daily Return: (Harga Hari Ini - Harga Kemarin) / Harga Kemarin
    (adj_close - prev_adj_close) / prev_adj_close AS daily_return,
    sma_20,
    sma_50
FROM harga_kemarin
-- Buang hari pertama tiap saham karena belum punya harga kemarin (prev_adj_close IS NULL)
WHERE prev_adj_close IS NOT NULL;