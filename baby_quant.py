import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------
# SETTINGS
# ---------------------------
tickers = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS"]
start_date = "2020-01-01"
end_date = "2021-01-01"
SMA_WINDOW = 20

print("Downloading data...")

# ---------------------------
# 1) Download NSE tickers individually
# ---------------------------
all_data = {}

for t in tickers:
    print(f"Downloading {t}...")
    df = yf.download(t, start=start_date, end=end_date)
    
    if df.empty:
        print(f"❌ WARNING: {t} returned no data. Skipping.")
        continue
    
    all_data[t] = df

valid_tickers = list(all_data.keys())
print("\nValid tickers:", valid_tickers)

if len(valid_tickers) == 0:
    raise SystemExit("No valid tickers downloaded.")

# ---------------------------
# 2) Define metric functions
# ---------------------------

def CAGR(equity_curve):
    total_return = equity_curve.iloc[-1]
    years = (equity_curve.index[-1] - equity_curve.index[0]).days / 365
    return (total_return ** (1/years)) - 1 if years > 0 else 0

def volatility(daily_returns):
    return daily_returns.std() * np.sqrt(252)

def sharpe_ratio(daily_returns, rf=0.0):
    return (daily_returns.mean() - rf) / daily_returns.std() * np.sqrt(252)

def max_drawdown(equity_curve):
    rolling_max = equity_curve.cummax()
    drawdowns = (equity_curve - rolling_max) / rolling_max
    return drawdowns.min()

def win_rate(daily_returns):
    return (daily_returns > 0).sum() / len(daily_returns)

# ---------------------------
# 3) Apply strategy to each stock
# ---------------------------

results = {}
signals_export = {}

for t, df in all_data.items():
    data = pd.DataFrame()
    data["Close"] = df["Close"]
    data["Open"] = df["Open"]

    data["SMA20"] = data["Close"].rolling(SMA_WINDOW).mean()

    data["Signal"] = 0
    data.loc[data["Close"] > data["SMA20"], "Signal"] = 1
    data["Position"] = data["Signal"].shift(1).fillna(0)

    data["Market_Return"] = data["Close"].pct_change()
    data["Strategy_Return"] = data["Position"] * data["Market_Return"]

    data["Market_Equity"] = (1 + data["Market_Return"]).cumprod()
    data["Strategy_Equity"] = (1 + data["Strategy_Return"]).cumprod()

    results[t] = data
    signals_export[t] = data["Signal"]

# ---------------------------
# 4) Build Portfolio Equity
# ---------------------------

portfolio_equity = pd.DataFrame()

for t in results:
    portfolio_equity[f"{t}_Strategy"] = results[t]["Strategy_Equity"]

portfolio_equity["Portfolio_Equity"] = portfolio_equity.mean(axis=1)

# Portfolio Daily Returns
portfolio_daily_returns = portfolio_equity["Portfolio_Equity"].pct_change().dropna()

# ---------------------------
# 5) Compute Metrics
# ---------------------------

portfolio_metrics = {
    "CAGR": CAGR(portfolio_equity["Portfolio_Equity"]),
    "Sharpe Ratio": sharpe_ratio(portfolio_daily_returns),
    "Max Drawdown": max_drawdown(portfolio_equity["Portfolio_Equity"]),
    "Volatility": volatility(portfolio_daily_returns),
    "Final Portfolio Value": portfolio_equity["Portfolio_Equity"].iloc[-1],
    "Total Return %": (portfolio_equity["Portfolio_Equity"].iloc[-1] - 1) * 100,
    "Daily Win Rate": win_rate(portfolio_daily_returns),
}

individual_metrics = {}

for t in results:
    eq = results[t]["Strategy_Equity"]
    daily_ret = results[t]["Strategy_Return"].dropna()

    individual_metrics[t] = {
        "CAGR": CAGR(eq),
        "Sharpe Ratio": sharpe_ratio(daily_ret),
        "Max Drawdown": max_drawdown(eq),
        "Volatility": volatility(daily_ret),
        "Final Value": eq.iloc[-1],
        "Total Return %": (eq.iloc[-1] - 1) * 100,
        "Daily Win Rate": win_rate(daily_ret),
    }

# ---------------------------
# 6) Export Excel Report
# ---------------------------

with pd.ExcelWriter("Quant_Report.xlsx") as writer:
    pd.DataFrame([portfolio_metrics]).to_excel(writer, sheet_name="Portfolio Metrics", index=False)
    pd.DataFrame(individual_metrics).T.to_excel(writer, sheet_name="Stock Metrics")
    portfolio_equity.to_excel(writer, sheet_name="Portfolio Equity")
    pd.DataFrame(signals_export).to_excel(writer, sheet_name="Signals")

print("\n📄 Quant_Report.xlsx generated successfully!")

# ---------------------------
# 7) Plot Equity Curves
# ---------------------------

plt.figure(figsize=(12, 8))
plt.plot(portfolio_equity["Portfolio_Equity"], label="Portfolio Equity", linewidth=2)

for t in results:
    plt.plot(portfolio_equity[f"{t}_Strategy"], label=f"{t} Strategy", alpha=0.7)

plt.title("Portfolio Strategy Equity Curve")
plt.legend()
plt.tight_layout()
plt.show()
