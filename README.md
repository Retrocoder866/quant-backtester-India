Quant Backtester (Indian Stocks):-

A simple but powerful Python backtesting engine that:

downloads stock market data using yFinance

generates SMA-based trading signals

backtests multiple stocks (RELIANCE, TCS, HDFCBANK)

calculates portfolio performance

exports clean Excel reports

plots equity curves and strategy performance

Features

✔ Multi-stock backtesting
✔ Automatic data download
✔ SMA trend-following strategy
✔ Portfolio equity curve
✔ Individual stock metrics
✔ CSV + Excel report generation
✔ Charts using matplotlib

Project Structure
├── baby_quant.py # Main backtest script
├── portfolio_equity.csv # Portfolio equity values
├── strategy_signals.csv # Buy/sell signals
├── RELIANCE.NS_results.csv # Stock-specific results
├── TCS.NS_results.csv
├── HDFCBANK.NS_results.csv
├── Quant_Report.xlsx # Full Excel report with metrics
└── README.md

🔧 Requirements

Install dependencies:

pip install pandas numpy matplotlib yfinance openpyxl

▶️ How to Run
python baby_quant.py

The script will:

download price data

compute SMA signals

run a backtest

generate CSV files

export a master Excel report

display equity curve graphs

Example Output :

Equity curve comparing:

Portfolio

Reliance strategy

TCS strategy

HDFC Bank strategy

Excel report includes:

CAGR

Sharpe Ratio

Drawdown

Volatility

Total return

Win rate

📬 Contact

Made by Ranveer Sinha
