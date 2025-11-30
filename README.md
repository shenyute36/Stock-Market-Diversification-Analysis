# Stock-Market-Diversification-Analysis

## Project Overview
This project presents an empirical analysis of **Modern Portfolio Theory (MPT)**, validating the relationship between portfolio size and risk reduction. Using historical price data from the **US (NASDAQ, NYSE...)** and **Taiwan (TWSE)** stock markets, the study constructs diversification curves via **Monte Carlo simulations**.

The results confirm that unsystematic risk decreases asymptotically as the number of assets increases, identifying distinct "systematic risk floors" for different markets.

## Methodology Summary
* **Data Acquisition**:
    * **US Market**: By batch price downloading via `yfinance` API.
    * **Taiwan Market**: Retrieved adjusted closing prices for all listed stocks and ETFs using the `FinMind` API.
* **Monte Carlo Simulation**:
    * Implemented a simulation engine executing **3,000 runs** for each portfolio size ($N=1$ to $100$).
    * Calculated annualized volatility for equal-weighted portfolios to construct the diversification curve.
* **Risk Analysis**:
    * Quantified the **Systematic Risk** (non-diversifiable risk) for different market indices.
    * Analyzed the "Quality Factor" by comparing S&P 500 constituents vs. the broader market.

## Key Findings
Based on the [Full Analysis Report](Stock-Market-Diversification-Analysis.pdf):

1.  **Optimal Portfolio Size**: The marginal benefit of diversification diminishes significantly after **20-30 stocks**. This aligns with the classic findings of Evans and Archer (1968).
2.  **Systematic Risk Floors**:
    * **US S&P 500**: **13.1%** (Lowest risk, high-quality large-caps)
    * **US Dow Jones 30**: **18.3%**
    * **US Broad Market**: **18.3%**
    * **TWSE ETFs**: **16.8%**
    * **Taiwan Broad Market**: **19.3%** (Higher volatility due to tech-sector dominance)
3.  **ETF Anomaly**: Single ETFs ($N=1$) start at a much lower volatility compared to single stocks, reflecting their inherent pre-diversified nature.

## Repository Structure

```text
Stock-Market-Diversification-Analysis/
│
├── README.md                                   # Project Documentation
├── Stock-Market-Diversification-Analysis.pdf   # Full Research Report (PDF)
├── requirements.txt                            # Python dependencies
│
├── data/                                       # [Output] Folder for downloaded CSV data
├── figures/                                    # [Output] Folder for generated plots
│
├── us_code_scrawer.py                          # Scrapes US stock codes from TradingView
├── download_us_price_all.py                    # Downloads all US stock prices
├── download_us_price_sp500.py                  # Downloads S&P 500 prices
├── download_tw_price_all.py                    # Downloads Taiwan stock prices
│
├── offline_diversication_us.py                 # Analysis: US Broad Market
├── offline_diversication_us_DJ30.py            # Analysis: Dow Jones 30
├── offline_diversication_tw.py                 # Analysis: Taiwan Broad Market
└── offline_diversication_tw_0050.py            # Analysis: Taiwan ETFs
