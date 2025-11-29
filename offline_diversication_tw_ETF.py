import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from tqdm import tqdm
import warnings

warnings.filterwarnings("ignore", category=RuntimeWarning)
warnings.filterwarnings("ignore", category=UserWarning)


# ======================================================
# Taiwan Equity ETF List
# ======================================================
ETF_LIST = [
    "0050", "0051", "0052", "0053", "0055", "0056", "0057", "0061", "00625K", "00631L",
    "00632R", "00633L", "00634R", "00635U", "00636K", "00636", "00637L", "00638R", "00639",
    "00640L", "00641R", "00642U", "00643K", "00643", "00645", "00646", "00647L", "00648R",
    "00650L", "00651R", "00652", "00653L", "00654R", "00655L", "00656R", "00657", "00657K",
    "00660", "00661", "00662", "00663L", "00664R", "00665L", "00666R", "00668K", "00668",
    "00669R", "00670L", "00671R", "00673R", "00674R", "00675L", "00676R", "00678", "00679B",
    "00680L", "00681R", "00682U", "00683L", "00684R", "00685L", "00686R", "00687B", "00687C",
    "00688L", "00689R", "00690", "00692", "00693U", "00694B", "00695B", "00696B", "00697B",
    "00700", "00701", "00702", "00703", "00706L", "00707R", "00708L", "00709", "00710B",
    "00711B", "00712", "00713", "00714", "00715L", "00717", "00719B", "00720B", "00722B",
    "00723B", "00724B", "00725B", "00726B", "00727B", "00728", "00730", "00731", "00733",
    "00734B", "00735", "00736", "00737", "00738U", "00739", "00740B", "00741B", "00746B",
    "00749B", "00750B", "00751B", "00752", "00753L", "00754B", "00755B", "00756B", "00757",
    "00758B", "00759B", "00760B", "00761B", "00762", "00763U", "00764B", "00768B", "00770",
    "00771", "00772B", "00773B", "00775B", "00777B", "00778B", "00779B", "00780B", "00781B",
    "00782B", "00783", "00785B", "00786B", "00787B", "00788B", "00789B", "00791B", "00792B",
    "00793B", "00795B", "00799B", "00830", "00834B", "00836B", "00840B", "00841B", "00842B",
    "00844B", "00845B", "00846B", "00847B", "00848B", "00849B", "00850", "00851", "00852L",
    "00853B", "00856B", "00857B", "00858", "00859B", "00860B", "00861", "00862B", "00863B",
    "00864B", "00865B", "00867B", "00870B", "00875", "00876", "00877", "00878", "00881",
    "00882", "00883B", "00884B", "00885", "00886", "00887", "00888", "00890B", "00891",
    "00892", "00893", "00894", "00895", "00896", "00897", "00898", "00899", "00900",
    "00901", "00902", "00903", "00904", "00905", "00907", "00908", "00909", "00910",
    "00911", "00912", "00913", "00915", "00916", "00917", "00918", "00919", "00920",
    "00921", "00922", "00923", "00924", "00926", "00927", "00928", "00929", "00930",
    "00931B", "00932", "00933B", "00934", "00935", "00936", "00937B", "00938", "00939",
    "00940", "00941", "00942B", "00943", "00944", "00945B", "00946", "00947", "00948B",
    "00949", "00950B", "00951", "00952", "00953B", "00954", "00955", "00956", "00957B",
    "00958B", "00959B", "00960", "00961", "00962"
]

ETF_LIST = [e for e in ETF_LIST if e.isalnum()]


# ======================================================
# Load ETF Prices
# ======================================================

DATA_FOLDER = "data/tw_prices"

# Ensure output figure folder exists
os.makedirs("figures", exist_ok=True)


def load_etf_from_list(folder, etf_list, min_days=300):
    price_data = {}
    debug = []
    
    # Check if folder exists
    if not os.path.exists(folder):
        print(f"Error: Folder '{folder}' does not exist.")
        return pd.DataFrame()

    for symbol in etf_list:
        path = os.path.join(folder, f"{symbol}.csv")
        if not os.path.exists(path):
            debug.append((symbol, "File not found"))
            continue

        df = None
        for enc in ["utf-8", "big5", "cp950"]:
            try:
                df = pd.read_csv(path, encoding=enc)
                break
            except:
                continue

        if df is None:
            debug.append((symbol, "Read failed"))
            continue

        df.columns = df.columns.str.lower().str.strip()

        if "date" not in df.columns or "close" not in df.columns:
            debug.append((symbol, "Missing columns"))
            continue

        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["close"] = (
            df["close"].astype(str)
                .str.replace(",", "")
                .str.replace("-", "")
                .str.replace(" ", "")
                .str.strip()
        )

        df["close"] = pd.to_numeric(df["close"], errors="coerce")
        df = df.dropna(subset=["date", "close"])
        df = df.sort_values("date").set_index("date")

        if len(df) < min_days:
            debug.append((symbol, f"Insufficient history {len(df)}"))
            continue

        price_data[symbol] = df["close"]

    prices = pd.DataFrame(price_data).sort_index()

    print(f"\nSuccessfully loaded ETFs: {len(price_data)}")
    print("prices shape =", prices.shape)

    print("\n===== DEBUG (Excluded) =====")
    for item in debug:
        print(item)
    print("========================================\n")

    return prices


# ======================================================
# Monte Carlo Diversification
# ======================================================
def monte_carlo_curve(prices, max_n=50, runs=3000):

    returns = prices.pct_change(fill_method=None)

    returns = returns.replace([np.inf, -np.inf], np.nan)

    returns = returns.dropna(how="all", axis=0)

    returns = returns.dropna(how="all", axis=1)

    tickers = list(returns.columns)
    print("Available ETFs =", len(tickers))

    mc_vols = []

    for N in tqdm(range(1, max_n+1)):
        N = min(N, len(tickers))
        vol_list = []

        for _ in range(runs):
            chosen = np.random.choice(tickers, N, replace=False)
            r = returns[chosen].mean(axis=1, skipna=True).dropna()

            if len(r) < 150:
                continue

            vol = r.std(ddof=1) * np.sqrt(252)
            vol_list.append(vol)

        mc_vols.append(np.nan if len(vol_list)==0 else np.mean(vol_list))

    return np.array(mc_vols), returns


# ======================================================
# Execute
# ======================================================
prices = load_etf_from_list(DATA_FOLDER, ETF_LIST)
mc_curve, returns = monte_carlo_curve(prices)

# Calculate Market Average Risk
returns_clean = returns.replace([np.inf, -np.inf], np.nan)
returns_clean = returns_clean.dropna(how="all", axis=0)
market_ret = returns_clean.mean(axis=1).dropna()
market_vol = market_ret.std(ddof=1) * np.sqrt(252)

print("\n===== Systematic Risk (annualized) =====")
print(market_vol)


# ======================================================
# Plot
# ======================================================
plt.figure(figsize=(14,7))
plt.plot(range(1, len(mc_curve)+1), mc_curve, lw=2, label="Monte Carlo (3000 runs)")
plt.axhline(market_vol, color="green", linestyle="--",
            label=f"Systematic Risk ≈ {market_vol:.3f}")

plt.xlabel("Number of ETFs (N)")
plt.ylabel("Annualized Volatility")
plt.title("Taiwan Diversification Curve ETF (Equal Weight, Monte Carlo 3000×)")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()

# Save figure
plt.savefig("figures/tw_diversification_mc_3000_ETF.png", dpi=300)
print("\nSaved figures/tw_diversification_mc_3000_ETF.png")

plt.show()