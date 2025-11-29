# ============================================================
#   Download US prices only and save to CSV
# ============================================================

import yfinance as yf
import pandas as pd
from tqdm import tqdm
import os

output_folder = "data/us_prices"
os.makedirs(output_folder, exist_ok=True)


US_TICKERS = pd.read_csv("data/us_stock_codes.csv")["symbol"].tolist() # Load from previously saved list from us_code_scrawer.py
print("Valid ticker count =", len(US_TICKERS))


def download_price_matrix(symbols,
                          start="1970-01-01",
                          end="2024-12-31",
                          min_len=300):

    price_data = {}

    for sym in tqdm(symbols):
        try:
            df = yf.download(sym, start=start, end=end,
                             auto_adjust=True, progress=False)

            if df.empty:
                continue

            px = df["Close"].dropna()

            if len(px) < min_len:
                continue

            price_data[sym] = px

        except:
            continue

    print(f"Tried {len(symbols)}, kept {len(price_data)} valid tickers")

    if not price_data:
        raise RuntimeError("No usable stocks downloaded.")

    # Combine into Date x Ticker DataFrame
    prices = pd.concat(price_data, axis=1)
    
    try:
        prices.columns = prices.columns.droplevel(1)
    except:
        pass
        
    prices = prices.sort_index()
    prices = prices.dropna(axis=1, how="all")

    print(f"Final price matrix shape = {prices.shape}")

    return prices


# Run & save
prices = download_price_matrix(US_TICKERS)

prices.to_csv(f"{output_folder}/us_prices_all.csv")

print("Saved: us_prices_all.csv")