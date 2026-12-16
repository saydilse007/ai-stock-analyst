# AI Stock Analyst V5

Streamlit research dashboard for India and US stocks/ETFs plus selected cryptocurrencies.

## Features
- Stock/ETF analysis using Yahoo Finance via `yfinance`
- India NSE/BSE ticker suffix auto-resolution in Auto detect mode; enter plain symbols such as `RELIANCE` or `TCS` without `.NS`
- US symbols such as `AAPL`, `MSFT`, `SPY`
- Crypto price/technical screen for BTC, ETH, SOL, XRP, DOGE, BNB, ADA, AVAX, LINK and custom Yahoo Finance symbols such as `BTC-USD`
- RSI, moving averages, MACD, historical returns and volatility
- Third-party headline discovery and official filing/announcement links for supported stocks
- Session-only portfolio worksheet with India, US and crypto holdings
- Auto-refresh defaults to Off

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
Push the contents of this folder to the root of a GitHub repository, then deploy `app.py` with Streamlit Community Cloud.

## Data and limitations
- Market data uses Yahoo Finance through `yfinance`, an unofficial integration; quotes may be delayed, incomplete, rate-limited or unavailable. It is not a guaranteed real-time or exchange-certified feed.
- In Auto detect mode, plain symbols are tested as entered first, then with `.NS` and `.BO`. Explicit India market selection applies the relevant suffix internally.
- Crypto data is based on Yahoo Finance crypto pairs (usually `SYMBOL-USD`). Crypto analysis is technical/historical only; it does not assess on-chain activity, tokenomics, token unlocks, custody/exchange risk, smart-contract security or proof-of-reserves.
- Crypto headlines, when available, are third-party headlines and keyword-screened, not fact-checked sentiment.
- Rule-based scores and technical signals are educational heuristics, not personalised investment recommendations or guaranteed forecasts.
- Portfolio entries are session-only; no permanent database, tax-lot accounting or FX conversion is included.
- India exchange announcements link to official portals rather than being automatically ingested. SEC filing retrieval requires a valid identifying `SEC_USER_AGENT` secret with a contact email.

For research and education only. Not financial advice.


### Crypto INR display (V5 update)
Crypto analysis displays both USD and indicative INR prices using the latest available Yahoo Finance USD/INR reference rate. The crypto history chart can be switched between INR and USD. INR conversions are indicative and are not exchange execution prices; quote timestamps may differ.
