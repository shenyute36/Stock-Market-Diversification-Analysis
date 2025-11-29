import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm

import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=UserWarning) # <- In order to avoid matplotlib warnings


DATA_FOLDER = "data/tw_prices"

os.makedirs("figures", exist_ok=True)


# ======================================================
# Read TWSE CSVs
# ======================================================
def load_tw_prices(folder, min_days=800):
    price_data = {}
    
    # If the folder does not exist
    if not os.path.exists(folder):
        print(f"Error: Folder '{folder}' does not exist.")
        return pd.DataFrame()

    for fname in os.listdir(folder):
        if not fname.endswith(".csv"):
            continue

        symbol = fname.replace(".csv", "")
        path = os.path.join(folder, fname)

        # Try different encodings
        df = None
        for enc in ["utf-8", "big5", "cp950"]:
            try:
                df = pd.read_csv(path, encoding=enc)
                break
            except:
                continue

        if df is None:
            continue

        if "date" not in df.columns or "close" not in df.columns:
            continue

        # Date format
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["date"])
        df = df.sort_values("date").set_index("date")

        # To numeric, coercing errors to NaN
        px = pd.to_numeric(df["close"], errors="coerce")

        # Fix: 0 price leads to division by zero → inf
        px = px.replace(0, np.nan).dropna()

        if len(px) >= min_days:
            price_data[symbol] = px

    prices = pd.DataFrame(price_data).sort_index()

    print(f"Successfully loaded {len(price_data)} TWSE stocks")
    print("prices shape =", prices.shape)
    return prices


# load data
prices = load_tw_prices(DATA_FOLDER, min_days=800)

# ======================================================
# Monte Carlo diversification curve
# ======================================================
def monte_carlo_curve(prices, max_n=100, runs=3000):

    # Calc returns
    prices = prices.replace(0, np.nan)
    returns = prices.pct_change(fill_method=None).astype(float)

    # Remove inf
    returns = returns.replace([np.inf, -np.inf], np.nan)

    # Remove stocks with all NaN
    returns = returns.dropna(axis=1, how="all")

    print("\n===== RETURNS (clean) HEAD =====")
    print(returns.head())
    print("\n===== RETURNS (clean) TAIL =====")
    print(returns.tail())

    # NaN ratio per column
    print("\n===== NaN Ratio per Column (sorted) =====")
    print(returns.isna().mean().sort_values())

    print("\nreturns shape (raw) =", returns.shape)

    # Remove dates with all NaN
    returns = returns.dropna(axis=0, how="all")

    print("Shape after removing all-NaN dates =", returns.shape)

    tickers = list(returns.columns)
    print("Usable stocks number =", len(tickers))

    # Debug: Find all inf columns
    inf_cols = returns.columns[returns.isin([np.inf, -np.inf]).any()]
    if len(inf_cols) > 0:
        print("\nStocks with inf values:", inf_cols.tolist())
    else:
        print("Stocks with inf values: None")

    mc_vols = []

    for N in tqdm(range(1, max_n + 1)):
        vol_list = []

        for _ in range(runs):
            chosen = np.random.choice(tickers, N, replace=False)
            sub = returns[chosen]

            # skipna=True -> at least one stock has value on that day
            r = sub.mean(axis=1, skipna=True).dropna()

            # At least 200 days to compute volatility
            if len(r) < 200:
                continue

            vol = r.std(ddof=1) * np.sqrt(252)
            vol_list.append(vol)

        mc_vols.append(np.nan if len(vol_list) == 0 else np.mean(vol_list))

    return np.array(mc_vols), returns


# Calculate Monte Carlo diversification curve
mc_curve, returns_clean = monte_carlo_curve(prices, max_n=100, runs=3000)

# ======================================================
# Systematic Risk (Market Average)
# ======================================================
market_ret = returns_clean.mean(axis=1, skipna=True).dropna()

print("\n===== Market Average Returns (First 5 rows) =====")
print(market_ret.head())
print("\n===== Market Average Returns (Last 5 rows) =====")
print(market_ret.tail())

market_vol = market_ret.std(ddof=1) * np.sqrt(252) # <- Annualized, usually 252 trading days
print("\n===== Systematic risk (annualized) =====")
print(market_vol)

# ======================================================
# Plot
# ======================================================
plt.figure(figsize=(14, 7))
plt.plot(range(1, len(mc_curve) + 1), mc_curve, lw=2,
         label="Monte Carlo (3000 runs)")
plt.axhline(market_vol, color="green", linestyle="--",
            label=f"Systematic Risk ≈ {market_vol:.3f}")

plt.xlabel("Number of Stocks (N)")
plt.ylabel("Annualized Volatility")
plt.title("Taiwan Diversification Curve All (Equal Weight, Monte Carlo 3000×)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

# Save figure
plt.savefig("figures/tw_diversification_mc_3000_all.png", dpi=300)
print("\n📈 Saved figures/tw_diversification_mc_3000_all.png")
plt.show()