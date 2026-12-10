# IDX Stock Analytics

An exploratory quantitative-finance project for analyzing Indonesian equities using Python. The project currently studies BBCA.JK (Bank Central Asia) against the Jakarta Composite Index and turns historical price data into risk, performance, and strategy insights.

> **Project status:** Active exploration — the current analysis is implemented in a Jupyter Notebook, with a reusable analytics pipeline and dashboard planned next.

## Why this project matters

Stock-price analysis is more useful when it answers practical questions, not only when it produces charts. This project investigates:

- How did a large Indonesian bank perform over time?
- How much risk was required to achieve that return?
- How closely did BBCA move with the broader market?
- Could a simple trend-following strategy compete with buy-and-hold after transaction costs?

The workflow emphasizes reproducible data preparation, explicit assumptions, risk-aware metrics, and interpretation of results.

## Current analysis

The notebook `01_belajar_return.ipynb` covers:

1. Historical adjusted-close price retrieval for BBCA.JK using `yfinance`
2. Data-quality checks, including date coverage and missing values
3. Daily-return calculation
4. Cumulative growth of an initial investment of Rp1
5. Maximum drawdown analysis
6. Annualized return and volatility
7. Sharpe Ratio using an explicit risk-free-rate assumption
8. Beta and correlation versus the Jakarta Composite Index (`^JKSE`)
9. A simple SMA 20/50 crossover backtest
10. Transaction-cost modeling and a one-day signal shift to reduce look-ahead bias

## Key takeaways from the current prototype

The initial BBCA analysis demonstrates that positive long-term growth does not automatically mean attractive risk-adjusted performance. It also uses the comparison with IHSG and drawdown analysis to put a single-stock result into market context.

The notebook is intentionally exploratory: the results are not investment advice, and the strategy prototype should be extended with broader universe testing, benchmark comparisons, and stronger validation before being used for decision-making.

## Interactive dashboard

Explore the interactive Tableau dashboard for the IDX LQ45 risk and trend-following analysis:

[![View on Tableau Public](https://img.shields.io/badge/View%20on-Tableau%20Public-E97627?logo=tableau&logoColor=white)](https://public.tableau.com/app/profile/rianto.agustinu/viz/IDXLQ45RiskTrend-FollowingBacktestAnalytics/Dashboard1?publish=yes)

[Open the dashboard on Tableau Public](https://public.tableau.com/app/profile/rianto.agustinu/viz/IDXLQ45RiskTrend-FollowingBacktestAnalytics/Dashboard1?publish=yes)

## Technical stack

| Area | Tools |
|---|---|
| Language | Python |
| Data analysis | pandas, NumPy |
| Market data | yfinance |
| Visualization | Matplotlib |
| Environment | Jupyter Notebook / JupyterLab |
| Project structure | `notebooks/`, `src/`, `data/`, `sql/`, `dashboard/` |

## Repository structure

```text
idx-stock-analytics/
├── notebooks/
│   └── 01_belajar_return.ipynb   # Exploratory return, risk, and backtest analysis
├── src/
│   └── __init__.py                # Python package scaffold
├── data/                          # Local datasets (planned)
├── sql/                           # SQL scripts (planned)
├── dashboard/                     # Analytics dashboard (planned)
├── requirements.txt               # Reproducible Python dependencies
└── README.md
```

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/idx-stock-analytics.git
cd idx-stock-analytics
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate       # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the notebook

```bash
jupyter lab
```

Open `notebooks/01_belajar_return.ipynb` and run the cells from top to bottom. An internet connection is required because the notebook downloads market data through `yfinance`.

## Analytical considerations

- Historical performance is not a guarantee of future returns.
- The analysis depends on the availability and quality of data supplied by `yfinance`.
- Annualized metrics use 252 trading days.
- The Sharpe Ratio uses a configurable risk-free-rate assumption.
- The backtest shifts signals by one trading day to avoid using same-day information.
- Transaction costs are modeled as an assumption and should be calibrated for the actual execution context.

## Roadmap

- Refactor notebook logic into reusable modules under `src/`
- Add a broader IDX/LQ45 stock universe
- Compare buy-and-hold with multiple strategy baselines
- Add benchmark and sector-level analysis
- Add walk-forward validation and sensitivity analysis
- Build an interactive dashboard for portfolio and risk exploration
- Add automated tests and data-pipeline documentation

## Skills demonstrated

This project showcases practical skills in:

- Exploratory data analysis
- Financial time-series processing
- Feature engineering with rolling windows
- Risk and performance measurement
- Benchmark comparison
- Backtesting fundamentals
- Communicating analytical findings and limitations

## Author

**Rianto Agustinu**  
Data Analytics & Data Science Portfolio  

If you find this project useful or have feedback on the methodology, feel free to open an issue or start a discussion.
