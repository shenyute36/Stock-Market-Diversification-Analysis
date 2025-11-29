import os
import time
import random
from FinMind.data import DataLoader

# =======================================
# STEP 0 — Login by Token
# =======================================
token = "YOUR_TOKEN_HERE"  # <- Insert your FinMind API Token
dl = DataLoader()
dl.login_by_token(api_token=token)

# =======================================
# STEP 1 — Stock List
# =======================================
print("Getting Taiwan stock list from FinMind")
info = dl.taiwan_stock_info()
tickers = sorted(info["stock_id"].unique().tolist())
print(f"Total number from TWSE: {len(tickers)}")

# =======================================
# STEP 2 — Setup Output Folder
# =======================================
output_folder = "data/tw_prices"
os.makedirs(output_folder, exist_ok=True)
downloaded = set(f.replace(".csv", "") for f in os.listdir(output_folder))

# =======================================
# SAFE REQUEST LIMIT <- limit: 600 req/hr
# =======================================
REQ_LIMIT_PER_HOUR = 580
BATCH_SIZE = 10
SLEEP_BETWEEN_BATCH = 65

print(f"Every {BATCH_SIZE} stocks per batch, sleep {SLEEP_BETWEEN_BATCH} seconds (<=580 req/hr)")

# =======================================
# STEP 3 — Download Function
# =======================================
def download_one(stock_id):
    try:
        df = dl.taiwan_stock_daily(
            stock_id=stock_id,
            start_date="1994-10-01",
            end_date="2024-12-31"
        )
        if df.empty:
            print(f"{stock_id} No data")
            return None
        return df
    except Exception as e:
        print(f"{stock_id} error：{e}")
        return None

# =======================================
# STEP 4 — Main Loop
# =======================================
remaining = [t for t in tickers if t not in downloaded]
print(f"Haven't downloaded stocks: {len(remaining)}")

for i in range(0, len(remaining), BATCH_SIZE):

    batch = remaining[i : i + BATCH_SIZE]
    print(f"\n Download {i+1}~{i+len(batch)} / {len(remaining)}")

    for sid in batch:

        df = download_one(sid)
        if df is not None:
            out = f"{output_folder}/{sid}.csv"
            df.to_csv(out, index=False, encoding="utf-8-sig")
            print(f"Saved {sid}.csv")


        time.sleep(random.uniform(0.4, 0.8))

    time.sleep(SLEEP_BETWEEN_BATCH)

print("Download completed.")
