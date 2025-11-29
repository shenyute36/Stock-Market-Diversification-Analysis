import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from tqdm import tqdm
import os

# Ensure output folder exists
os.makedirs("figures", exist_ok=True)

# ============================================================
# Load offline price data (all stocks or S&P 500)
# ============================================================
csv_path = "data/us_prices/us_prices_all.csv"
# csv_path = "data/us_prices/us_prices_sp500.csv"

if not os.path.exists(csv_path):
    print(f"Error: {csv_path} not found. Please run download script first.")
    exit()

prices = pd.read_csv(csv_path, index_col=0, parse_dates=True)
returns = prices.pct_change().dropna()

print("Loaded returns:", returns.shape)

# ============================================================
# Systematic Risk (Equal weight, full period volatility)
# ============================================================
market_port = returns.mean(axis=1)
systematic_risk = market_port.std() * np.sqrt(252)

print("Systematic Risk =", systematic_risk)


# ============================================================
# Monte Carlo sampling: portfolio volatility (equal weight)
# ============================================================
def sample_portfolio_vol(returns, N):
    tickers = returns.columns
    chosen = np.random.choice(tickers, N, replace=False)

    ret = returns[chosen]
    w = np.ones(N) / N

    port_ret = ret @ w
    vol = port_ret.std() * np.sqrt(252)

    return vol


# ============================================================
# Compute diversification curve: N = 1~100, each repeated 3000 times
# ============================================================
def monte_carlo_curve(returns, N_max=100, repeats=3000):

    curve = []

    for N in tqdm(range(1, N_max + 1)):
        vols = []

        for _ in range(repeats):
            vols.append(sample_portfolio_vol(returns, N))

        curve.append(np.mean(vols))

    return np.array(curve)


# Run Monte Carlo (3000 samples each)
mc_curve = monte_carlo_curve(returns, N_max=100, repeats=3000)


# ============================================================
# Plot curve
# ============================================================
plt.figure(figsize=(12,6))
plt.plot(range(1, 101), mc_curve, lw=2.2, label="Monte Carlo (3000 runs)")

plt.axhline(systematic_risk, color="green", linestyle="--",
            label=f"Systematic Risk ≈ {systematic_risk:.3f}")

plt.xlabel("Number of Stocks (N)")
plt.ylabel("Annualized Volatility")
plt.title("US Diversification Curve All (Equal Weight, Monte Carlo 3000x)")
# plt.title("US Diversification Curve SP500 (Equal Weight, Monte Carlo 3000x)")
plt.grid(alpha=0.3)
plt.legend()

# Save figure
plt.savefig("figures/us_diversification_curve_mc_3000_all.png", dpi=300)
print("Saved: figures/us_diversification_curve_mc_3000_all.png")

# plt.savefig("figures/us_diversification_curve_mc_3000_sp500.png", dpi=300)
# print("Saved: figures/us_diversification_curve_mc_3000_sp500.png")