# AI Stock Analyst V6

Streamlit research dashboard for India/US equities, ETFs and selected crypto assets.

## V6 changes
- Company-name and ticker search suggestions via Yahoo Finance search results (provider availability may vary).
- Indian NSE/BSE suffixes remain internal when users type plain symbols.
- MACD momentum and analyst-target upside are shown as separate signals, with a warning when they disagree.
- Technical pullback watch zone uses SMA20/SMA50 and ATR, with support/resistance references; no zone is shown when data is insufficient.
- Debt/equity from Yahoo Finance is normalized from its percentage-style field to a conventional ratio (x), and is clearly labelled.
- Revised explainable weighted score with component coverage count; missing data is excluded rather than treated as zero.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
Push `app.py`, `requirements.txt`, `README.md`, `.streamlit/config.toml`, and `.gitignore` to GitHub. In Streamlit Community Cloud select the repository, `main` branch and `app.py`.

## Data and limitations
Yahoo Finance through yfinance is unofficial and may be delayed, incomplete, revised, rate-limited or unavailable. Company search suggestions depend on provider search coverage. Debt/equity is not comparable across all sectors; banks and financial institutions require sector-specific analysis. The score and entry zone are heuristic screening aids, not investment recommendations, intrinsic value estimates, or guarantees. Buy zones are historical technical references only. News keyword screens are not fact-checking.
