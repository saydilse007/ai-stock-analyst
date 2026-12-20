# AI Stock Analyst V12 — UI & Signal Display Update

Streamlit research dashboard for India and US stocks/ETFs plus crypto.

## What's updated
- Cleaner dashboard styling and more readable metric cards.
- Explicit screening decision card with BUY SETUP WATCH / WAIT / HOLD / SELL-REDUCE WATCH labels.
- Separate fundamental upside, MACD momentum and indicative buy-zone cards so conflicting signals are not merged.
- Missing values are displayed as `N/A` / `Not available`; blank or `None` values are filtered from score and catalyst lists.
- Buy-zone display is withheld when price history / ATR is insufficient rather than inventing a range.
- SELL / REDUCE is a risk-screening flag, not an instruction to place an order.

## Deploy
Replace `app.py`, `requirements.txt`, and `README.md` in the existing GitHub repository, commit to `main`, and let Streamlit Community Cloud rebuild.

## Limitations
Market data is obtained through Yahoo Finance via yfinance (unofficial access; not exchange-certified real-time). Scores and signals are heuristic screens, not trained AI predictions or personalised investment advice. Validate outputs against official filings and exchange data before making decisions.

## Search update
- Live company/ticker autocomplete starts after 2 characters, with a short debounce to limit repeated provider requests.
- Suggestions show the company/instrument name, symbol, and instrument type; select a suggestion before analysis.
- Suggestions are supplied by Yahoo Finance search and may be incomplete or unavailable for some listings.
