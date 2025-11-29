# ============================================================
#   Download S&P 500 prices and save to CSV
# ============================================================

import yfinance as yf
import pandas as pd
from tqdm import tqdm
import os

output_folder = "data/us_prices"
os.makedirs(output_folder, exist_ok=True)

# S&P 500 Ticker List (from Wikipedia)
sp500 = [
"MMM","AOS","ABT","ABBV","ACN","ATVI","ADM","ADBE","ADP","AAP","AES","AFL",
"A","AIG","APD","ALK","ALB","ARE","ALGN","ALLE","LNT","ALL","GOOGL","GOOG",
"MO","AMZN","AMCR","AEE","AAL","AEP","AXP","AIG","AMT","AWK","AMP","AME",
"AMGN","APH","ADI","ANSS","AON","APA","AAPL","AMAT","APTV","ACGL","ADM",
"ANET","AJG","AIZ","T","ATO","ADSK","AZO","AVB","AVY","AXON","BKR","BALL",
"BBWI","BAX","BDX","BRK.B","BBY","BIO","TECH","BIIB","BLK","BK","BA","BKNG",
"BWA","BXP","BSX","BMY","AVGO","BR","BRO","BF.B","CHRW","COG","CDNS","CPB",
"COF","CAH","KMX","CCL","CARR","CTLT","CAT","CBOE","CBRE","CDW","CE","COR",
"CNC","CNP","CDAY","CF","CRL","SCHW","CHTR","CVX","CMG","CB","CHD","CI",
"CINF","CTAS","CSCO","C","CFG","CLX","CME","CMS","KO","CTSH","CL","CMCSA",
"CMA","CAG","COP","CTVA","CSGP","COST","CTRA","CCI","CSX","CMI","CVS","DHI",
"DHR","DRI","DVA","DE","DECK","DELL","DAL","DVN","DXCM","FANG","DLR","DFS",
"DIS","DISCA","DISCK","DISH","DG","DLTR","D","DPZ","DOV","DOW","DTE","DUK",
"DD","DXC","EMN","ETN","EBAY","ECL","EIX","EW","EA","ELV","LLY","EMR","ENPH",
"ETR","EOG","EFX","EQIX","EQR","ESS","EL","ETSY","EVRG","ES","EXC","EXPE",
"EXPD","EXR","XOM","FFIV","FDS","FDX","FITB","FRC","FE","FIS","FISV","FLT",
"FMC","F","FTNT","FTV","FOXA","FOX","BEN","FCX","GRMN","IT","GE","GPC","GILD",
"GPN","GM","GNRC","GD","GEHC","GIS","GL","GDDY","GS","HIG","HAS","HCA","PEAK",
"HSIC","HSY","HES","HPE","HIG","HLT","HOLX","HD","HON","HRL","HST","HUM","HBAN",
"HII","IBM","IEX","IDXX","ITW","ILMN","INCY","IR","INTC","ICE","IFF","IP",
"IPG","INTU","ISRG","IVZ","IQV","IRM","JBHT","JKHY","J","SJM","JNJ","JCI",
"JPM","JNPR","K","KEY","KEYS","KMB","KIM","KMI","KLAC","KHC","KR","LHX","LH",
"LRCX","LW","LVS","LDOS","LEN","LLY","LNC","LIN","LYV","LKQ","LMT","L","LOW",
"LULU","LUV","LVS","LYB","MTB","MRO","MPC","MKTX","MAR","MMC","MLM","MAS",
"MA","MTCH","MKC","MCD","MCK","MDT","MRK","META","MET","MTD","MGM","MCHP",
"MU","MSFT","MAA","MRNA","MHK","MOH","TAP","MDLZ","MPWR","MNST","MCO","MSI",
"MS","MOS","MSCI","NDAQ","NTAP","NFLX","NEM","NWSA","NWS","NEE","NKE","NI",
"NDSN","NSC","NTRS","NOC","NCLH","NOV","NRG","NUE","NVDA","NVR","NXPI","ORLY",
"OXY","ODFL","OMC","ON","OKE","ORCL","OTIS","PCAR","PARA","PAYX","PAYC","PYPL",
"PENN","PNR","PEP","PKI","PFE","PM","PSX","PNW","PXD","PNC","POOL","PPG","PPL",
"PFG","PG","PGR","PLD","PRU","PEG","PTC","PSA","PH","PGRE","PVH","QRVO","PWR",
"QCOM","DGX","RL","RJF","RTX","O","REG","REGN","RF","RSG","RHI","ROK","ROL",
"ROP","ROST","RCL","SPGI","CRM","SBAC","SLB","STX","SEE","SRE","NOW","SHW",
"SPG","SWKS","SJM","SNA","SEDG","SO","LUV","SWK","SBUX","STT","STLD","STE",
"SYK","SNPS","SYY","TMUS","TROW","TTWO","TPR","TGT","TEL","TDY","TFX","TER",
"TSLA","TXN","TXT","TMO","TJX","TSCO","TT","TDG","TRV","TRMB","TFC","TWTR",
"TYL","TSN","USB","UDR","ULTA","UNP","UAL","UPS","URI","UNH","UHS","VLO","VTR",
"VRSN","VRSK","VZ","VRTX","VFC","VTRS","VICI","V","VMC","WAB","WBA","WMT","WBD",
"WM","WAT","WEC","WFC","WELL","WST","WDC","WRK","WY","WHR","WMB","WTW","WYNN",
"XEL","XYL","YUM","ZBRA","ZBH","ZION","ZTS"
]

print("Valid Ticker count =", len(sp500))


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
prices = download_price_matrix(sp500)

prices.to_csv(f"{output_folder}/us_prices_sp500.csv")

print("Saved: us_prices_sp500.csv")