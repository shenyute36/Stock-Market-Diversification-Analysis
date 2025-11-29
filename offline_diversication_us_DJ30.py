import pandas as pd
import numpy as np
import itertools
import math
import matplotlib.pyplot as plt
from tqdm import tqdm
import os

# Ensure output folder exists
os.makedirs("figures", exist_ok=True)

# ================================================
# Load CSV (Stock Prices)
# ================================================
csv_path = "data/us_prices/us_prices_all.csv"

if not os.path.exists(csv_path):
    print(f"Error: {csv_path} not found. Please run the download script first.")
    exit()

df = pd.read_csv(csv_path)

df.columns = df.columns.str.strip()
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df = df.dropna(subset=["Date"]).set_index("Date")
df = df.dropna(axis=1, how="all")

print("Data shape:", df.shape)

# ================================================
# Calculate Daily Returns
# ================================================
# Avoid future warning: fill_method=None
returns = df.pct_change(fill_method=None).dropna(how="all")

# ================================================
# Filter for Dow Jones 30 Components
# ================================================
DJ30 = [
    "AAPL","AMGN","AXP","BA","CAT","CRM","CSCO","CVX","DIS","DOW",
    "GS","HD","HON","IBM","INTC","JNJ","JPM","KO","MCD","MMM",
    "MRK","MSFT","NKE","PG","TRV","UNH","V","VZ","WBA","WMT"
]

# Check which DJ30 stocks exist in our CSV
DJ30_use = [s for s in DJ30 if s in returns.columns]

print(f"🔎 Dow Jones 30: Valid stocks found = {len(DJ30_use)}")
print("Stocks used:", DJ30_use)

# Drop non-DJ30 stocks
returns = returns[DJ30_use]
tickers = DJ30_use
n = len(tickers)

# ================================================
# Define Portfolio Volatility Function (Equal Weight)
# ================================================
def portfolio_vol(assets):
    """
    assets: list of ticker symbols
    """
    r = returns[assets].mean(axis=1)
    return r.std() * np.sqrt(252)   # Annualized Volatility, usually 252 trading days

MAX_COMBINATIONS = 3000 # <- Due to my limited compute power, set a max limit, can adjust
SAMPLE_SIZE = 3000

div_curve = []

# ================================================
# Compute Diversification Curve
# ================================================
for k in range(1, min(n, 30) + 1):

    total_combos = math.comb(n, k)
    print(f"\n=== N={k}, Combinations = {total_combos:,} ===")

    vol_list = []

    if total_combos > MAX_COMBINATIONS:
        print(f"Too many combinations, sampling {SAMPLE_SIZE} random portfolios")

        for _ in range(SAMPLE_SIZE):
            subset = np.random.choice(tickers, k, replace=False)
            vol_list.append(portfolio_vol(subset))

    else:
        print("Calculating all combinations")

        for subset in itertools.combinations(tickers, k):
            subset = list(subset)    # tuple -> list conversion
            vol_list.append(portfolio_vol(subset))

    div_curve.append(np.mean(vol_list))

div_curve = np.array(div_curve)

# ================================================
# Calculate Systematic Risk (Market Equal Weight)
# ================================================
market_ret = returns.mean(axis=1)
systematic_risk = market_ret.std() * np.sqrt(252)

print("\n===== Systematic Risk =====")
print(systematic_risk)

# ================================================
# Plotting
# ================================================
plt.figure(figsize=(14, 7))
plt.plot(range(1, len(div_curve) + 1), div_curve, lw=2, label="Average Portfolio Volatility")
plt.axhline(systematic_risk, color="green", linestyle="--",
            label=f"Systematic Risk ≈ {systematic_risk:.3f}")

plt.title("Diversification Curve (Dow Jones 30)")
plt.xlabel("Number of Stocks (N)")
plt.ylabel("Annualized Volatility")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

# Save figure
plt.savefig("figures/diversification_curve_DJ30.png", dpi=300)

print("\n📈 Saved figures/diversification_curve_DJ30.png")
plt.show()