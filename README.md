# AI Stock Analyst — V4 deployment package

A Streamlit research dashboard for India and US stocks/ETFs. It combines price history, basic technical indicators, available fundamentals, explainable upside/downside factors, third-party headlines, US SEC filing links, India NSE/BSE announcement portal links, and a session-based portfolio worksheet.

## What's included
- India NSE/BSE and US ticker input; stocks and ETFs.
- Fundamentals where the data provider supplies them.
- SMA, RSI, MACD, historical volatility, 52-week range and 1-year return.
- Transparent heuristic screening score and clearly labeled watch/avoid signals.
- Metric-based upside and downside catalyst explanations.
- Third-party market headlines with publisher, date and original link, kept separate from official filings.
- US SEC EDGAR filing metadata, provided the app is configured with a valid SEC User-Agent.
- Direct official NSE/BSE corporate announcement portal links. India disclosures are not automatically scraped or verified in this version.
- Session-only portfolio worksheet.

## Important source and accuracy notes
- Yahoo Finance through `yfinance` is unofficial and is not a guaranteed real-time or exchange-certified feed.
- A one-minute UI refresh does not guarantee a fresh quote every minute; provider delays and rate limits apply.
- News headline sentiment is a basic keyword screen, not fact-checking or an AI causal model.
- SEC EDGAR links are official SEC documents. Automated SEC access requires a descriptive User-Agent with a real contact email.
- India exchange links lead to official NSE/BSE portals; the app does not yet ingest each Indian filing automatically.
- No DCF intrinsic valuation or guaranteed price target is generated. Analyst targets, where present, are third-party estimates.
- ETF-specific expense ratio, tracking error and holdings analytics are not yet included.
- Portfolio data is session-only; INR and USD are not converted and must not be added together.
- This is an educational research tool, not investment advice. Verify every material claim at the original source.

## Deploy to Streamlit Community Cloud
1. Extract this ZIP.
2. Create a **new public GitHub repository** (suggested name: `ai-stock-analyst`).
3. Upload the contents of this folder to the repository root. `app.py` and `requirements.txt` must be at the root.
4. Open https://share.streamlit.io/ and sign in with GitHub.
5. Choose **Create app** → select your repository → branch `main` → entrypoint `app.py` → **Deploy**.
6. In the deployed app's settings, add a Streamlit Secret named `SEC_USER_AGENT` with a value such as:
   `AIStockAnalyst contact your-real-email@example.com`
   Replace the example with an email address you control. Do not paste credentials or secrets into source code.
7. Open the generated `*.streamlit.app` URL on iPad Safari. Use Share → Add to Home Screen.

Official deployment documentation:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies

## Local run
```bash
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
streamlit run app.py
```

## What is not yet production-grade
- No authenticated user accounts or durable portfolio database.
- No licensed real-time market data.
- No automatic NSE/BSE filing ingestion.
- No full-text news verification, duplicate detection or source triangulation.
- No tax lots, corporate-action reconciliation, FX conversion, broker integration or order execution.
