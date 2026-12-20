
import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import requests
import os
from datetime import datetime, timezone
from urllib.parse import quote

st.set_page_config(page_title="AI Stock Analyst | Investor Desk", page_icon="📈", layout="wide")
st.markdown("""
<style>
:root {--forest:#073d32;--forest2:#0b5544;--lime:#9be45b;--lime2:#c5f28b;--ink:#18332c;--muted:#71847b;--line:#e4eae5;--canvas:#f5f7f4}
.block-container{padding-top:1.05rem;padding-bottom:3rem;max-width:1600px}
[data-testid="stAppViewContainer"]{background:#f5f7f4;color:#18332c}
[data-testid="stHeader"]{background:rgba(245,247,244,.96)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#073d32,#052e27);border-right:1px solid #dce7df}
[data-testid="stSidebar"] *{color:#f5fff7!important}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{color:#40564c}
h1,h2,h3,h4{color:#103f33!important;letter-spacing:-.025em}
.stCaption,[data-testid="stCaptionContainer"]{color:#7a8b82!important}
[data-testid="stMetric"]{background:#fff;padding:17px 18px;border:1px solid #e4eae5;border-radius:18px;box-shadow:0 5px 18px rgba(18,55,39,.055);min-height:108px}
[data-testid="stMetricLabel"]{color:#708279!important;font-weight:700}
[data-testid="stMetricValue"]{color:#103f33!important;font-weight:850}
.verdict{padding:24px 26px;border-radius:20px;background:linear-gradient(110deg,#073d32 0%,#0b7257 70%,#9be45b 150%);color:#fff;border:1px solid #cde9d2;box-shadow:0 10px 26px rgba(7,61,50,.13);margin:14px 0 20px}
.verdict h2{color:#fff!important;font-size:1.5rem}
.signal-card,.section-card,.data-cell{background:#fff;border:1px solid #e4eae5;border-radius:17px;box-shadow:0 5px 16px rgba(18,55,39,.05)}
.signal-card{padding:18px 19px;min-height:126px}
.signal-title,.data-label{font-size:.74rem;font-weight:800;letter-spacing:.07em;color:#71847b;margin-bottom:8px;text-transform:uppercase}
.signal-value{font-size:1.38rem;font-weight:850;line-height:1.25;color:#0b5544;overflow-wrap:anywhere}
.signal-note,.small{font-size:.82rem;color:#7a8b82;margin-top:8px}
.section-card{padding:18px 20px;margin:10px 0}
.data-cell{padding:14px 16px;margin:5px 0;min-height:80px}
.data-value{font-size:1.06rem;color:#153f33;font-weight:820;overflow-wrap:anywhere}
.stButton>button,[data-testid="stFormSubmitButton"] button{border-radius:12px;border:1px solid #0b5544;background:linear-gradient(110deg,#073d32,#0b7257);color:#fff;font-weight:800;box-shadow:0 5px 13px rgba(7,61,50,.12)}
.stButton>button:hover{border-color:#9be45b;color:#fff;filter:brightness(1.06)}
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="textarea"]>div{background:#fff!important;border:1px solid #dce5dd!important;border-radius:11px!important;color:#18332c!important}
[data-baseweb="select"] input,[data-baseweb="select"] span,[data-baseweb="input"] input{color:#18332c!important}
[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:#fff!important;color:#18332c!important}
[role="option"] *,[data-baseweb="menu"] *{color:#18332c!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{background:#fff!important}
[data-testid="stSidebar"] [data-baseweb="select"] input,[data-testid="stSidebar"] [data-baseweb="select"] span{color:#18332c!important}
[data-baseweb="tab-list"]{gap:7px;background:#edf2ed;padding:6px;border:1px solid #e2e9e2;border-radius:13px}
[data-baseweb="tab"]{border-radius:9px;color:#5d7066}
[data-baseweb="tab"][aria-selected="true"]{background:#073d32;color:#fff}
[data-testid="stDataFrame"]{border:1px solid #e4eae5;border-radius:14px;overflow:hidden}
[data-testid="stAlert"]{border-radius:13px}
div[data-testid="stHorizontalBlock"]{gap:1rem}
hr{border-color:#e1e9e2}
</style>
""", unsafe_allow_html=True)

brand_left, brand_right = st.columns([3, 2])
with brand_left:
    st.markdown("<div style='font-size:1.95rem;font-weight:850;color:#073d32;letter-spacing:-.04em'>◩ AI Stock Analyst</div><div style='color:#7a8b82;font-size:.88rem;margin-top:2px'>Research workspace · Stocks · ETFs · Crypto</div>", unsafe_allow_html=True)
with brand_right:
    st.markdown("<div style='text-align:right;padding-top:10px;color:#72847b;font-size:.82rem'>MARKET RESEARCH DESK &nbsp; • &nbsp; INDIA + GLOBAL</div>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div style='font-size:1.45rem;font-weight:850;color:#fff'>◩ Investor Desk</div><div style='font-size:.78rem;color:#b8d0c5;margin-bottom:18px'>Your market workspace</div>", unsafe_allow_html=True)
    st.header("Settings")
    market = st.selectbox("Market", ["Auto detect", "India (NSE)", "India (BSE)", "USA"])
    style = st.multiselect("Analysis horizon", ["Long-term (1–5 years)", "Swing / short-term"], default=["Long-term (1–5 years)", "Swing / short-term"])
    refresh = st.selectbox("Auto-refresh", ["Off", "1 minute", "5 minutes", "15 minutes"], index=0)
    st.caption("Refresh frequency is best-effort. Provider rate limits and exchange delays apply.")
    st.divider()
    st.caption("Data source: Yahoo Finance via yfinance (unofficial access). Not exchange-certified real-time data.")

if refresh != "Off":
    seconds = {"1 minute":60, "5 minutes":300, "15 minutes":900}[refresh]
    st.markdown(f'<meta http-equiv="refresh" content="{seconds}">', unsafe_allow_html=True)

def resolve_symbol(raw, market_choice):
    """Accept plain Indian symbols; add provider suffix internally when needed."""
    s = raw.strip().upper()
    if not s: return ""
    if s.endswith((".NS", ".BO")): return s
    if market_choice == "India (NSE)": return s + ".NS"
    if market_choice == "India (BSE)": return s + ".BO"
    if market_choice == "USA": return s
    # Auto: first accept a valid unsuffixed US/provider ticker, then try NSE and BSE.
    try:
        h = yf.Ticker(s).history(period="5d", interval="1d")
        if h is not None and not h.empty: return s
    except Exception: pass
    for candidate in (s + ".NS", s + ".BO"):
        try:
            h = yf.Ticker(candidate).history(period="5d", interval="1d")
            if h is not None and not h.empty: return candidate
        except Exception: pass
    return s

def safe_num(x):
    try:
        if x is None or pd.isna(x): return None
        return float(x)
    except Exception:
        return None

def fmt_num(x, pct=False):
    if x is None: return "N/A"
    try:
        if pd.isna(x): return "N/A"
    except Exception:
        pass
    if pct: return f"{x*100:.2f}%"
    return f"{x:,.2f}"

def display_value(x, pct=False, currency=False):
    if x is None:
        return "Not available"
    try:
        if pd.isna(x):
            return "Not available"
    except Exception:
        pass
    if currency: return f"{x:,.2f}"
    return fmt_num(x, pct)


def metric_row(items, columns=4):
    """Render only populated data tiles; suppress repeated missing-value boxes."""
    cleaned = []
    for label, value in items:
        missing = value is None or (isinstance(value, str) and value.strip().lower() in {"none", "nan", "", "null", "n/a", "not available"})
        if not missing:
            cleaned.append((label, str(value)))
    if not cleaned:
        st.caption("No verified data available for this section from the current data provider.")
        return
    cols = st.columns(columns)
    for i, (label, text_value) in enumerate(cleaned):
        cols[i % columns].markdown(
            f'<div class="data-cell"><div class="data-label">{label}</div><div class="data-value">{text_value}</div></div>',
            unsafe_allow_html=True,
        )


def catalyst_label(text):
    """Transparent keyword screen only; not an AI or investment-grade sentiment model."""
    t = (text or "").lower()
    positive = ["beats estimates", "record revenue", "profit rises", "order win", "new contract", "dividend", "buyback", "upgrade", "approval", "expansion", "acquisition", "strong results"]
    negative = ["misses estimates", "loss widens", "profit falls", "fraud", "investigation", "default", "downgrade", "resigns", "resignation", "penalty", "fine", "probe", "recall", "guidance cut", "debt concern"]
    pos = [w for w in positive if w in t]
    neg = [w for w in negative if w in t]
    if pos and not neg: return "Potentially positive", "green"
    if neg and not pos: return "Potentially negative", "red"
    if pos and neg: return "Mixed / review", "orange"
    return "Unclassified", "gray"

def fetch_market_news(symbol):
    """Third-party news discovery; publisher/link are shown and not represented as official filings."""
    try:
        items = yf.Ticker(symbol).news or []
        out = []
        for item in items[:12]:
            content = item.get("content", item) if isinstance(item, dict) else {}
            title = content.get("title") or item.get("title") or "Untitled"
            provider = content.get("provider") or item.get("publisher") or {}
            publisher = provider.get("displayName") if isinstance(provider, dict) else str(provider)
            canonical = content.get("canonicalUrl") or {}
            link = canonical.get("url") if isinstance(canonical, dict) else None
            if not link:
                link = item.get("link") or item.get("url")
            pubdate = content.get("pubDate") or item.get("providerPublishTime")
            if isinstance(pubdate, (int, float)):
                pubdate = datetime.fromtimestamp(pubdate, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
            label, _ = catalyst_label(title)
            out.append({"Date": pubdate or "Date unavailable", "Headline": title, "Publisher": publisher or "Publisher unavailable", "Screen": label, "Link": link})
        return out
    except Exception:
        return []

def configured_sec_user_agent():
    """Read SEC contact identity from Streamlit Secrets or environment without crashing if unset."""
    try:
        value = st.secrets.get("SEC_USER_AGENT", "")
    except Exception:
        value = ""
    return str(value or os.environ.get("SEC_USER_AGENT", "")).strip()


def fetch_sec_filings(symbol):
    """Fetch actual filing metadata from SEC EDGAR for US-listed companies."""
    # SEC asks automated clients to identify themselves with a real contact address.
    # Configure SEC_USER_AGENT in Streamlit secrets, e.g. "MyStockResearchApp admin@example.com".
    sec_user_agent = configured_sec_user_agent()
    if not sec_user_agent:
        return [], "SEC EDGAR requires a real identifying User-Agent with a contact email. Add SEC_USER_AGENT in Streamlit app settings before relying on automated filing retrieval."
    headers = {"User-Agent": sec_user_agent, "Accept-Encoding": "gzip, deflate", "Host": "www.sec.gov"}
    try:
        mapping_url = "https://www.sec.gov/files/company_tickers.json"
        mapping = requests.get(mapping_url, headers=headers, timeout=12).json()
        match = next((v for v in mapping.values() if str(v.get("ticker", "")).upper() == symbol.upper()), None)
        if not match:
            return [], "SEC company-ticker mapping did not identify this symbol."
        cik = str(match["cik_str"]).zfill(10)
        data = requests.get(f"https://data.sec.gov/submissions/CIK{cik}.json", headers={**headers, "Host": "data.sec.gov"}, timeout=12).json()
        recent = data.get("filings", {}).get("recent", {})
        forms, dates, accessions, docs = (recent.get(k, []) for k in ("form", "filingDate", "accessionNumber", "primaryDocument"))
        rows = []
        for i, form in enumerate(forms[:100]):
            if form not in {"10-K", "10-Q", "8-K", "6-K", "20-F", "S-1", "DEF 14A", "SC 13D", "SC 13G"}:
                continue
            accession = accessions[i].replace("-", "")
            url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession}/{docs[i]}"
            rows.append({"Filing date": dates[i], "Form": form, "Document": url})
            if len(rows) >= 12: break
        return rows, None
    except Exception as exc:
        return [], f"SEC EDGAR could not be reached right now: {exc}"

def official_announcement_links(symbol):
    clean = symbol.upper().replace(".NS", "").replace(".BO", "")
    return {
        "NSE corporate announcements": f"https://www.nseindia.com/companies-listing/corporate-filings-announcements",
        "BSE corporate announcements": f"https://www.bseindia.com/corporates/ann.html",
        "US SEC EDGAR company search": f"https://www.sec.gov/edgar/search/#/q={quote(clean)}"
    }

# Curated Indian equity aliases make common NSE/BSE names reliable even when
# Yahoo Finance global search ranks unrelated US symbols first.
INDIAN_EQUITY_DIRECTORY = [
    ("Bharat Electronics Limited", "BEL"),
    ("Reliance Industries Limited", "RELIANCE"),
    ("Tata Consultancy Services Limited", "TCS"),
    ("HDFC Bank Limited", "HDFCBANK"),
    ("ICICI Bank Limited", "ICICIBANK"),
    ("State Bank of India", "SBIN"),
    ("Infosys Limited", "INFY"),
    ("Bharti Airtel Limited", "BHARTIARTL"),
    ("Larsen & Toubro Limited", "LT"),
    ("Tata Motors Limited", "TATAMOTORS"),
    ("Mahindra & Mahindra Limited", "M&M"),
    ("ITC Limited", "ITC"),
    ("Hindustan Unilever Limited", "HINDUNILVR"),
    ("Wipro Limited", "WIPRO"),
    ("Adani Enterprises Limited", "ADANIENT"),
    ("Adani Ports and Special Economic Zone Limited", "ADANIPORTS"),
    ("Axis Bank Limited", "AXISBANK"),
    ("Kotak Mahindra Bank Limited", "KOTAKBANK"),
    ("Maruti Suzuki India Limited", "MARUTI"),
    ("Sun Pharmaceutical Industries Limited", "SUNPHARMA"),
    ("NTPC Limited", "NTPC"),
    ("Power Grid Corporation of India Limited", "POWERGRID"),
    ("Tata Steel Limited", "TATASTEEL"),
    ("Titan Company Limited", "TITAN"),
    ("Bajaj Finance Limited", "BAJFINANCE"),
    ("Bajaj Finserv Limited", "BAJAJFINSV"),
    ("Asian Paints Limited", "ASIANPAINT"),
    ("UltraTech Cement Limited", "ULTRACEMCO"),
    ("Coal India Limited", "COALINDIA"),
    ("HCL Technologies Limited", "HCLTECH"),
    ("Eternal Limited (formerly Zomato)", "ETERNAL"),
    ("Jio Financial Services Limited", "JIOFIN"),
]

@st.cache_data(ttl=300, show_spinner=False)
def _lookup_instruments_cached(q, market_choice):
    """Return local Indian matches first, then provider search results."""
    ql = q.casefold().strip()
    found = []
    if market_choice in ("Auto detect", "India (NSE)", "India (BSE)"):
        for name, base in INDIAN_EQUITY_DIRECTORY:
            if ql in name.casefold() or ql in base.casefold():
                suffix = ".BO" if market_choice == "India (BSE)" else ".NS"
                symbol = base + suffix
                found.append({"label": f"{name} · {symbol} · NSE/BSE Equity", "symbol": symbol,
                              "name": name, "exchange": "NSI" if suffix == ".NS" else "BSE",
                              "quote_type": "EQUITY"})

    try:
        results = yf.Search(q, max_results=20, news_count=0).quotes or []
    except Exception:
        results = []
    for item in results:
        symbol = item.get("symbol")
        name = item.get("longname") or item.get("shortname") or item.get("name") or symbol
        exch = (item.get("exchange") or "").upper()
        qt = (item.get("quoteType") or "").upper()
        if not symbol:
            continue
        if market_choice == "India (NSE)" and not symbol.endswith(".NS"):
            continue
        if market_choice == "India (BSE)" and not symbol.endswith(".BO"):
            continue
        if market_choice == "USA" and (symbol.endswith((".NS", ".BO")) or exch in {"NSI", "BSE"}):
            continue
        # In Auto detect, retain global results but avoid duplicate curated symbols.
        if any(x["symbol"].casefold() == symbol.casefold() for x in found):
            continue
        found.append({"label": f"{name} · {symbol} · {qt or 'Instrument'}", "symbol": symbol,
                      "name": str(name), "exchange": exch, "quote_type": qt})

    if market_choice == "Auto detect":
        # Indian matches are deliberately ranked first for ambiguous short codes
        # (e.g. BEL), followed by exact-name matches and remaining global results.
        found.sort(key=lambda x: (
            0 if x["symbol"].upper().endswith((".NS", ".BO")) else 1,
            0 if x["name"].casefold().startswith(ql) or x["symbol"].casefold().startswith(ql) else 1,
            x["name"].casefold()))
    return found

def search_instruments(query, market_choice):
    """Return autocomplete options as (visible label, selected instrument data) pairs."""
    q = (query or "").strip()
    if len(q) < 2:
        return []
    matches = _lookup_instruments_cached(q, market_choice)
    return [(m["label"], m) for m in matches[:15]]

def analyse(symbol):
    t = yf.Ticker(symbol)
    hist = t.history(period="2y", interval="1d", auto_adjust=False)
    info = {}
    try: info = t.get_info()
    except Exception: pass
    if hist is None or hist.empty:
        raise ValueError("Price history unavailable. Check the ticker and market suffix (e.g. RELIANCE.NS, AAPL).")
    close = hist["Close"].dropna()
    last = safe_num(close.iloc[-1])
    prev = safe_num(close.iloc[-2]) if len(close)>1 else None
    chg = (last/prev-1) if last and prev else None
    sma20 = safe_num(close.tail(20).mean()) if len(close)>=20 else None
    sma50 = safe_num(close.tail(50).mean()) if len(close)>=50 else None
    sma200 = safe_num(close.tail(200).mean()) if len(close)>=200 else None
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi_series = 100 - (100/(1+rs))
    rsi = safe_num(rsi_series.iloc[-1])
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12-ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    macd_bull = bool(macd.iloc[-1] > signal.iloc[-1])
    high52 = safe_num(close.tail(252).max())
    low52 = safe_num(close.tail(252).min())
    ret1y = safe_num(close.iloc[-1]/close.iloc[-min(len(close),252)]-1) if len(close)>1 else None
    vol = safe_num(close.pct_change().tail(30).std()*np.sqrt(252))
    market_cap = safe_num(info.get("marketCap"))
    pe = safe_num(info.get("trailingPE"))
    forward_pe = safe_num(info.get("forwardPE"))
    pb = safe_num(info.get("priceToBook"))
    roe = safe_num(info.get("returnOnEquity"))
    profit_margin = safe_num(info.get("profitMargins"))
    revenue_growth = safe_num(info.get("revenueGrowth"))
    earnings_growth = safe_num(info.get("earningsGrowth"))
    debt_equity_raw = safe_num(info.get("debtToEquity"))
    # Yahoo Finance commonly exposes debtToEquity as a percentage (e.g. 45.0 = 45%).
    # Normalize to a conventional ratio (0.45x) for display and scoring.
    debt_equity = debt_equity_raw / 100.0 if debt_equity_raw is not None else None
    current_ratio = safe_num(info.get("currentRatio"))
    dividend_yield = safe_num(info.get("dividendYield"))
    target = safe_num(info.get("targetMeanPrice"))
    upside = (target/last-1) if target and last else None

    # Explainable 0–100 score. Each available category is normalized to 0–100,
    # then weighted; missing fields are excluded and coverage is shown separately.
    components = []
    def add_component(name, value, weight):
        if value is not None and np.isfinite(value):
            components.append((name, float(np.clip(value, 0, 100)), weight))

    add_component("ROE", 85 if roe >= .20 else 70 if roe >= .15 else 55 if roe >= .08 else 30 if roe >= 0 else 10, 1.2) if roe is not None else None
    add_component("Profitability", 85 if profit_margin >= .20 else 70 if profit_margin >= .10 else 55 if profit_margin >= .05 else 30 if profit_margin >= 0 else 5, 1.2) if profit_margin is not None else None
    add_component("Revenue growth", 90 if revenue_growth >= .25 else 75 if revenue_growth >= .10 else 60 if revenue_growth > 0 else 25 if revenue_growth > -.10 else 5, 1.0) if revenue_growth is not None else None
    add_component("Earnings growth", 90 if earnings_growth >= .25 else 75 if earnings_growth >= .10 else 60 if earnings_growth > 0 else 25 if earnings_growth > -.10 else 5, 1.0) if earnings_growth is not None else None
    add_component("Leverage", 85 if debt_equity is not None and debt_equity < .30 else 70 if debt_equity is not None and debt_equity < .60 else 50 if debt_equity is not None and debt_equity < 1.0 else 25 if debt_equity is not None and debt_equity < 2.0 else 10, 1.0) if debt_equity is not None else None
    add_component("Valuation P/E", 80 if pe is not None and 0 < pe <= 15 else 70 if pe is not None and pe <= 22 else 50 if pe is not None and pe <= 35 else 25 if pe is not None and pe > 35 else 40, .8) if pe is not None else None
    add_component("Price trend", 80 if last > (sma50 or last) and last > (sma200 or last) else 60 if last > (sma50 or last) else 30, 1.0)
    add_component("Momentum", 80 if macd_bull and rsi is not None and 45 <= rsi <= 68 else 60 if macd_bull else 30, .8)
    total_weight = sum(w for _, _, w in components)
    score = round(sum(v*w for _, v, w in components) / total_weight) if total_weight else None
    score_coverage = len(components)
    reasons = [f"{name}: {value:.0f}/100 component score" for name, value, _ in components]

    trend_positive = (last > sma50 if sma50 else False) and (last > sma200 if sma200 else False) and macd_bull
    overbought = rsi is not None and rsi > 72
    bearish_structure = (sma200 is not None and last < sma200) and (not macd_bull)
    if score is not None and score >= 72 and trend_positive and not overbought:
        verdict="BUY SETUP — WAIT FOR ENTRY ZONE"; color="green"; action="BUY SETUP WATCH"
    elif score is not None and score < 35 and bearish_structure:
        verdict="SELL / REDUCE RISK — SCREENING FLAG"; color="red"; action="SELL / REDUCE WATCH"
    elif not trend_positive:
        verdict="WAIT — TECHNICAL TREND NOT CONFIRMED"; color="orange"; action="WAIT"
    elif overbought:
        verdict="WAIT — MOMENTUM EXTENDED"; color="orange"; action="WAIT"
    else:
        verdict="HOLD / MONITOR"; color="blue"; action="HOLD / MONITOR"

    # Entry zone is a technical pullback reference, not a guaranteed buy price.
    # Use SMA20/SMA50 and ATR; do not show a fabricated zone when history is inadequate.
    tr = pd.concat([
        hist["High"] - hist["Low"],
        (hist["High"] - hist["Close"].shift()).abs(),
        (hist["Low"] - hist["Close"].shift()).abs()
    ], axis=1).max(axis=1)
    atr14 = safe_num(tr.rolling(14).mean().iloc[-1]) if len(tr) >= 14 else None
    zone_anchor = min(x for x in [sma20, sma50] if x is not None) if (sma20 is not None or sma50 is not None) else None
    buy_low = max(0, zone_anchor - .5*atr14) if zone_anchor is not None and atr14 is not None else None
    buy_high = zone_anchor + .25*atr14 if zone_anchor is not None and atr14 is not None else None
    support = safe_num(close.tail(60).min()) if len(close) >= 20 else None
    resistance = safe_num(close.tail(60).max()) if len(close) >= 20 else None

    # Explainable catalysts: each item is tied to a fetched metric or price signal.
    upside_reasons, downside_reasons = [], []
    is_etf = str(info.get("quoteType", "")).upper() in ("ETF", "MUTUALFUND")

    if is_etf:
        upside_reasons.append("ETF exposure may benefit if its underlying benchmark, sectors and major holdings rise; inspect the fund's holdings before investing.")
        downside_reasons.append("ETF returns depend on its underlying holdings and benchmark; concentration, tracking difference and liquidity can hurt returns.")
    else:
        if revenue_growth is not None:
            (upside_reasons if revenue_growth > 0.10 else downside_reasons).append(
                f"Revenue growth is {revenue_growth*100:.1f}% — " +
                ("healthy top-line expansion can support future earnings." if revenue_growth > 0.10 else "slow or negative sales growth can limit future earnings.")
            )
        if earnings_growth is not None:
            (upside_reasons if earnings_growth > 0.10 else downside_reasons).append(
                f"Earnings growth is {earnings_growth*100:.1f}% — " +
                ("strong profit growth can improve valuation support." if earnings_growth > 0.10 else "weak/negative earnings growth is a downside risk.")
            )
        if profit_margin is not None:
            (upside_reasons if profit_margin > 0.15 else downside_reasons).append(
                f"Net profit margin is {profit_margin*100:.1f}% — " +
                ("healthy margins may provide resilience." if profit_margin > 0.15 else "thin margins leave less room for cost or pricing shocks.")
            )
        if roe is not None:
            (upside_reasons if roe > 0.15 else downside_reasons).append(
                f"ROE is {roe*100:.1f}% — " +
                ("strong return on equity can indicate efficient capital use." if roe > 0.15 else "low return on equity may indicate inefficient capital use.")
            )
        if debt_equity is not None:
            (upside_reasons if debt_equity < 0.6 else downside_reasons).append(
                f"Debt/equity is {debt_equity:.2f}x — " +
                ("relatively modest leverage may reduce balance-sheet risk." if debt_equity < 0.6 else "higher leverage can increase interest and refinancing risk.")
            )
        if pe is not None:
            (upside_reasons if pe < 25 else downside_reasons).append(
                f"Trailing P/E is {pe:.1f} — " +
                ("valuation is not obviously stretched on this simple P/E screen." if pe < 25 else "a high P/E leaves less room for earnings disappointments.")
            )
        if forward_pe is not None and pe is not None and forward_pe < pe:
            upside_reasons.append(f"Forward P/E ({forward_pe:.1f}) is below trailing P/E ({pe:.1f}); provider estimates imply earnings growth, but estimates can be wrong.")
        if current_ratio is not None and current_ratio < 1:
            downside_reasons.append(f"Current ratio is {current_ratio:.2f}; short-term assets may not comfortably cover short-term liabilities.")
        if profit_margin is not None and profit_margin < 0:
            downside_reasons.append("Reported profit margin is negative, indicating losses in the reported period.")

    if target and last:
        (upside_reasons if target > last else downside_reasons).append(
            f"Provider analyst-consensus target is {target:.2f}, {abs((target/last-1)*100):.1f}% " +
            ("above" if target > last else "below") +
            " the latest price; analyst targets are estimates, not guarantees."
        )
    if sma50 and sma200:
        if last > sma50 > sma200:
            upside_reasons.append("Price is above both the 50-day and 200-day averages, with a positive moving-average structure.")
        elif last < sma50 < sma200:
            downside_reasons.append("Price is below both the 50-day and 200-day averages, signalling a weak longer-term trend.")
    if rsi is not None:
        if 45 <= rsi <= 65:
            upside_reasons.append(f"RSI is {rsi:.1f}, a relatively neutral-to-positive zone that is not deeply overbought.")
        elif rsi > 72:
            downside_reasons.append(f"RSI is {rsi:.1f}; the price may be overextended and vulnerable to a pullback.")
        elif rsi < 30:
            downside_reasons.append(f"RSI is {rsi:.1f}; momentum is very weak. Oversold conditions can persist.")
    if vol is not None and vol > 0.45:
        downside_reasons.append(f"Annualised historical volatility is {vol*100:.1f}%, indicating substantial price swings.")
    if not upside_reasons:
        upside_reasons.append("Insufficient positive catalyst data was available from the selected data provider.")
    if not downside_reasons:
        downside_reasons.append("No major downside flag was detected in the available fields; this does not mean the investment is risk-free.")

    return locals()

# Clean, predictable search controls (no third-party searchbox placeholders).
st.markdown("### Find an investment")
search_col, market_col = st.columns([3, 1])
with search_col:
    search_query = st.text_input(
        "Search company, ETF, or crypto ticker",
        placeholder="Try Reliance, BEL, NIFTYBEES, SPY, Bitcoin, BTC-USD…",
        key="instrument_search_v10",
        label_visibility="collapsed",
    )
with market_col:
    st.caption("Search market is controlled from the sidebar.")

search_matches = _lookup_instruments_cached(search_query, market) if len((search_query or "").strip()) >= 2 else []
if search_matches:
    option_labels = [f'{m["name"]} · {m["symbol"]} · {m["quote_type"]}' for m in search_matches[:15]]
    selected_label = st.selectbox("Matching instruments", option_labels, label_visibility="collapsed", key="instrument_choice_v10")
    selected_instrument = next((m for m in search_matches if f'{m["name"]} · {m["symbol"]} · {m["quote_type"]}' == selected_label), search_matches[0])
    selected_symbol = selected_instrument["symbol"]
    st.caption(f'✓ Selected: {selected_instrument["name"]} · {selected_symbol}')
elif search_query and len(search_query.strip()) >= 2:
    selected_symbol = resolve_symbol(search_query, market)
    st.caption(f"Ticker to analyse: {selected_symbol}")
else:
    selected_symbol = ""

go = st.button("Analyse investment  →", type="primary", use_container_width=True)

if go and selected_symbol:
    st.session_state["last_analysed_symbol_v10"] = selected_symbol

active_symbol = st.session_state.get("last_analysed_symbol_v10", "")
if active_symbol and not go:
    selected_symbol = active_symbol

if selected_symbol:
    st.markdown("<div style='display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 16px'><span style='background:#e5f4e8;color:#0b5544;border:1px solid #cce7d0;border-radius:30px;padding:6px 12px;font-size:12px;font-weight:700'>OVERVIEW</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>FUNDAMENTALS</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>TECHNICALS</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>RISK</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>NEWS</span></div>", unsafe_allow_html=True)

if go and selected_symbol:
    symbol = selected_symbol
    with st.spinner(f"Fetching data for {symbol}..."):
        try:
            d = analyse(symbol)
            info = d["info"]
            st.subheader(f"{info.get('longName') or symbol}  ·  {symbol}")
            st.caption(f"Last price date: {d['hist'].index[-1]} | Data retrieved: {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %Z')}")
            c1,c2,c3,c4 = st.columns(4)
            c1.metric("Last price", fmt_num(d["last"]), fmt_num(d["chg"],True) if d["chg"] is not None else None)
            c2.metric("Fundamental + technical score", f"{d['score']}/100" if d["score"] is not None else "N/A", f"{d['score_coverage']} data factors")
            target_display = fmt_num(d["upside"], True) if d["upside"] is not None else "Not supplied"
            target_help = "Provider analyst-consensus target; unavailable when the data provider does not publish one."
            c3.metric("Analyst target upside", target_display, help=target_help)
            c4.metric("1Y volatility (annualised)", fmt_num(d["vol"],True))
            st.markdown(f'<div class="verdict"><div style="font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;opacity:.7">Screening decision</div><h2 style="margin:.25rem 0;color:{d["color"]}">{d["verdict"]}</h2><div style="opacity:.8">Rule-based market screen only — not a personalised investment recommendation.</div></div>', unsafe_allow_html=True)
            a1,a2,a3=st.columns(3)
            target_signal = fmt_num(d["upside"], True) if d["upside"] is not None else "Not supplied"
            target_note = "Analyst-consensus target from provider" if d["upside"] is not None else "No analyst target published by current data provider; no estimate invented"
            a1.markdown(f'<div class="signal-card"><div class="signal-title">ANALYST TARGET UPSIDE</div><div class="signal-value">{target_signal}</div><div class="signal-note">{target_note}</div></div>', unsafe_allow_html=True)
            a2.markdown(f'<div class="signal-card"><div class="signal-title">TECHNICAL MOMENTUM</div><div class="signal-value">{"Bullish" if d["macd_bull"] else "Bearish"}</div><div class="signal-note">MACD line vs signal line</div></div>', unsafe_allow_html=True)
            zone_text = f'{d["buy_low"]:,.2f} – {d["buy_high"]:,.2f}' if d["buy_low"] is not None and d["buy_high"] is not None else 'Not available'
            a3.markdown(f'<div class="signal-card"><div class="signal-title">INDICATIVE BUY ZONE</div><div class="signal-value">{zone_text}</div><div class="signal-note">Technical pullback reference, not a guaranteed entry</div></div>', unsafe_allow_html=True)
            st.caption("Score is an explainable weighted heuristic, not a trained AI model. It is not a probability of return. Missing provider fields are excluded and shown as unavailable.")
            if d["upside"] is not None and not d["macd_bull"]:
                st.warning("Valuation upside and technical momentum disagree: analyst-target upside is positive, but MACD is bearish. Treat these as separate signals; positive upside is not a buy trigger.")
            elif d["upside"] is not None and d["macd_bull"]:
                st.info("Analyst-target upside and MACD currently point in the same positive direction; both remain estimates/signals, not guarantees.")
            st.markdown("### Fundamentals & valuation")
            fundamental_rows = [
                ("Market cap", f'{d["market_cap"]:,.0f}' if d["market_cap"] is not None else "Not available"),
                ("Trailing P/E", fmt_num(d["pe"])), ("Forward P/E", fmt_num(d["forward_pe"])),
                ("Price / Book", fmt_num(d["pb"])), ("ROE", fmt_num(d["roe"], True)),
                ("Profit margin", fmt_num(d["profit_margin"], True)),
                ("Revenue growth", fmt_num(d["revenue_growth"], True)),
                ("Earnings growth", fmt_num(d["earnings_growth"], True)),
                ("Debt / equity", fmt_num(d["debt_equity"])),
                ("Current ratio", fmt_num(d["current_ratio"])),
                ("Dividend yield", fmt_num(d["dividend_yield"], True)),
            ]
            metric_row(fundamental_rows, columns=4)
            st.markdown("### Technical & entry signals")
            technical_rows = [
                ("SMA 20", fmt_num(d["sma20"])), ("SMA 50", fmt_num(d["sma50"])),
                ("SMA 200", fmt_num(d["sma200"])), ("RSI 14", fmt_num(d["rsi"])),
                ("52-week high", fmt_num(d["high52"])), ("52-week low", fmt_num(d["low52"])),
                ("1-year return", fmt_num(d["ret1y"], True)),
                ("MACD", "Bullish" if d["macd_bull"] else "Bearish"),
            ]
            metric_row(technical_rows, columns=4)
            if d["buy_low"] is not None and d["buy_high"] is not None:
                st.markdown(f'<div class="section-card"><div class="data-label">INDICATIVE PULLBACK / BUY-WATCH ZONE</div><div class="data-value" style="font-size:1.45rem">{d["buy_low"]:,.2f} – {d["buy_high"]:,.2f}</div><div class="small">Support: {fmt_num(d["support"])} · Resistance: {fmt_num(d["resistance"])}</div></div>', unsafe_allow_html=True)
            else:
                st.info("Buy zone is not available: the required price history or ATR data is missing. No range has been invented.")
            st.markdown("### Price history")
            st.line_chart(d["hist"]["Close"], height=260)
            valid_reasons = [r for r in d["reasons"] if r is not None and str(r).strip().lower() not in {"none", "nan", "", "null"}]
            if valid_reasons:
                st.markdown("### Score breakdown")
                st.caption(f'{d["score_coverage"]} of 8 scoring factors available. Unavailable factors are excluded rather than treated as zero.')
                for r in valid_reasons:
                    st.write("• " + str(r))

            up_col, down_col = st.columns(2)
            with up_col:
                st.markdown("### 🟢 Potential upside factors")
                for r in d["upside_reasons"]:
                    if r is not None and str(r).strip().lower() not in {"none", "nan", "", "null"}: st.success(str(r))
            with down_col:
                st.markdown("### 🔴 Potential downside risks")
                for r in d["downside_reasons"]:
                    if r is not None and str(r).strip().lower() not in {"none", "nan", "", "null"}: st.warning(str(r))
            st.caption("Catalysts above are generated from available financial and price metrics. They are not proof of future performance. A SELL / REDUCE label is a risk-screening flag, not an instruction to place an order; review position size, taxes, costs and your investment plan.")

            st.markdown("### 📰 Verified news, company announcements & regulatory filings")
            st.caption("Official filings are sourced from SEC EDGAR where available. India exchange links open official NSE/BSE announcement portals. Third-party headlines are clearly separated and are not treated as official disclosures.")
            news_items = fetch_market_news(symbol)
            if news_items:
                st.markdown("**Recent market news (third-party publishers)**")
                for item in news_items:
                    st.write(f"**{item['Headline']}**")
                    st.caption(f"{item['Date']} · {item['Publisher']} · Keyword screen: {item['Screen']}")
                    if item.get("Link"):
                        st.markdown(f"[Open original article]({item['Link']})")
                    st.divider()
            else:
                st.info("No third-party headlines were returned by the provider for this ticker.")

            if not symbol.endswith((".NS", ".BO")):
                filings, filing_error = fetch_sec_filings(symbol)
                st.markdown("**Official US regulatory filings — SEC EDGAR**")
                if not configured_sec_user_agent():
                    st.caption("Admin setup needed: set SEC_USER_AGENT to an app identifier plus a real contact email in Streamlit Secrets.")
                if filings:
                    st.dataframe(pd.DataFrame(filings), use_container_width=True, hide_index=True, column_config={"Document": st.column_config.LinkColumn("Official SEC document")})
                else:
                    st.info(filing_error or "No supported recent SEC filing was found for this ticker.")
            else:
                st.markdown("**Official India company announcements / exchange disclosures**")
                st.write("Use the official exchange portals to search the company name or symbol. The MVP links to the official portals rather than scraping exchange data that may be blocked or incomplete.")

            official_links = official_announcement_links(symbol)
            l1, l2, l3 = st.columns(3)
            l1.markdown(f"[NSE announcements]({official_links['NSE corporate announcements']})")
            l2.markdown(f"[BSE announcements]({official_links['BSE corporate announcements']})")
            l3.markdown(f"[SEC EDGAR search]({official_links['US SEC EDGAR company search']})")
            st.warning("Important: headline labels are a simple keyword screen, not verified sentiment or proof of impact. Always open the original source and check publication date, issuer identity, context and whether the disclosure is material. Third-party news may be inaccurate or duplicated.")

            st.markdown("### Scenario analysis")
            st.write("A defensible bear/base/bull target requires a forecast model and verified estimates. This first version shows analyst-consensus upside only when the provider supplies a target; it does not fabricate a target.")
            st.caption("ETF note: many equity-fund fundamentals (ROE, debt/equity, P/E) are not meaningful at fund level. ETF-specific holdings, expense ratio and tracking error are not yet included in this MVP.")
        except Exception as e:
            st.error(str(e))
            st.info("Try a valid symbol. India examples: RELIANCE, TCS, NIFTYBEES (no .NS needed). US examples: AAPL, MSFT, SPY, QQQ.")
elif go:
    st.warning("Please enter a ticker symbol.")

st.divider()
st.header("₿ Crypto Analyst")
st.caption("Crypto prices and history are fetched through Yahoo Finance symbols (e.g. BTC-USD). Crypto fundamentals such as token unlocks, on-chain activity, exchange flows and tokenomics are not covered in this MVP.")
crypto_presets = {
    "Bitcoin (BTC)": "BTC-USD", "Ethereum (ETH)": "ETH-USD", "Solana (SOL)": "SOL-USD",
    "XRP": "XRP-USD", "Dogecoin (DOGE)": "DOGE-USD", "BNB": "BNB-USD",
    "Cardano (ADA)": "ADA-USD", "Avalanche (AVAX)": "AVAX-USD", "Chainlink (LINK)": "LINK-USD",
    "Other / enter symbol": ""
}
crypto_choice = st.selectbox("Choose cryptocurrency", list(crypto_presets.keys()))
crypto_custom = st.text_input("Or enter crypto ticker", placeholder="Examples: BTC-USD, ETH-USD, SOL-USD") if crypto_choice == "Other / enter symbol" else ""
crypto_symbol = crypto_custom.strip().upper() if crypto_choice == "Other / enter symbol" else crypto_presets[crypto_choice]
if st.button("Analyse cryptocurrency", type="primary", use_container_width=True):
    if not crypto_symbol:
        st.warning("Please choose or enter a crypto ticker.")
    else:
        with st.spinner(f"Fetching crypto market data for {crypto_symbol}..."):
            try:
                ct = yf.Ticker(crypto_symbol)
                chist = ct.history(period="2y", interval="1d")
                if chist is None or chist.empty:
                    raise ValueError("Crypto price history unavailable. Check the Yahoo Finance ticker, e.g. BTC-USD.")
                cc = chist["Close"].dropna()
                cp = float(cc.iloc[-1]); cprev = float(cc.iloc[-2]) if len(cc) > 1 else None
                cchg = cp / cprev - 1 if cprev else None
                cdelta = cc.diff(); cgain = cdelta.clip(lower=0).rolling(14).mean(); closs = (-cdelta.clip(upper=0)).rolling(14).mean()
                crsi_series = 100 - (100 / (1 + cgain / closs.replace(0, np.nan)))
                crsi = safe_num(crsi_series.iloc[-1])
                cema12 = cc.ewm(span=12, adjust=False).mean(); cema26 = cc.ewm(span=26, adjust=False).mean()
                cmacd = cema12 - cema26; csignal = cmacd.ewm(span=9, adjust=False).mean()
                cvol = safe_num(cc.pct_change().tail(30).std() * np.sqrt(365))
                cret1y = safe_num(cp / cc.iloc[-min(len(cc), 365)] - 1) if len(cc) > 1 else None
                csma50 = safe_num(cc.tail(50).mean()) if len(cc) >= 50 else None
                csma200 = safe_num(cc.tail(200).mean()) if len(cc) >= 200 else None
                cmacd_bull = bool(cmacd.iloc[-1] > csignal.iloc[-1])
                if crsi is not None and crsi > 75: csignal_text = "Momentum stretched — wait for confirmation"
                elif cp > (csma50 or cp) and cp > (csma200 or cp) and cmacd_bull: csignal_text = "Positive trend / watch for risk-managed entries"
                elif cp < (csma50 or cp) and cp < (csma200 or cp): csignal_text = "Weak trend — elevated downside risk"
                else: csignal_text = "Mixed signals — wait for confirmation"
                # Convert USD-denominated crypto quotes to INR using the latest
                # available USD/INR FX quote from Yahoo Finance.
                fx_hist = yf.Ticker("USDINR=X").history(period="5d", interval="1d")
                if fx_hist is None or fx_hist.empty or fx_hist["Close"].dropna().empty:
                    raise ValueError("USD/INR exchange rate is unavailable, so INR conversion cannot be shown right now.")
                usd_inr = float(fx_hist["Close"].dropna().iloc[-1])
                cp_inr = cp * usd_inr
                csma50_inr = csma50 * usd_inr if csma50 is not None else None
                csma200_inr = csma200 * usd_inr if csma200 is not None else None
                st.subheader(f"{crypto_symbol} · Cryptocurrency")
                st.caption(f"Latest available daily candle: {chist.index[-1]} · USD/INR reference rate: ₹{usd_inr:,.4f} · Retrieved: {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %Z')}")
                k1,k2,k3,k4,k5 = st.columns(5)
                k1.metric("Latest price (USD)", f"${cp:,.6f}", f"{cchg*100:.2f}%" if cchg is not None else None)
                k2.metric("Latest price (INR)", f"₹{cp_inr:,.2f}", f"{cchg*100:.2f}%" if cchg is not None else None)
                k3.metric("RSI (14)", f"{crsi:.1f}" if crsi is not None else "N/A")
                k4.metric("1-year return", fmt_num(cret1y, True))
                k5.metric("Annualised volatility", fmt_num(cvol, True))
                st.info(csignal_text)
                q1,q2,q3,q4 = st.columns(4)
                q1.metric("50-day average (USD)", fmt_num(csma50)); q2.metric("50-day average (INR)", f"₹{csma50_inr:,.2f}" if csma50_inr is not None else "N/A")
                q3.metric("200-day average (INR)", f"₹{csma200_inr:,.2f}" if csma200_inr is not None else "N/A"); q4.metric("MACD", "Bullish" if cmacd_bull else "Bearish")
                st.markdown("### Crypto price history")
                chart_currency = st.radio("Chart currency", ["INR (₹)", "USD ($)"], horizontal=True, key="crypto_chart_currency")
                chart_series = chist["Close"] * usd_inr if chart_currency == "INR (₹)" else chist["Close"]
                st.line_chart(chart_series.rename(f"Price ({chart_currency})"), height=280)
                st.caption("INR values are indicative conversions using the latest available USD/INR reference rate, not an INR exchange execution price. FX rate and crypto quote timestamps may differ.")
                st.markdown("### Risk notes")
                st.write("• Crypto assets can experience extreme volatility, liquidity gaps, exchange/custody risk and regulatory changes.")
                st.write("• RSI, moving averages and MACD are historical indicators; they do not predict returns or guarantee entry/exit timing.")
                st.write("• This screen does not assess tokenomics, smart-contract security, on-chain flows, proof-of-reserves or token unlock schedules.")
                try:
                    cnews = fetch_market_news(crypto_symbol)
                    st.markdown("### Recent crypto headlines")
                    if cnews:
                        for item in cnews[:8]:
                            st.write(f"**{item['Headline']}**")
                            st.caption(f"{item['Date']} · {item['Publisher']} · Keyword screen: {item['Screen']}")
                            if item.get("Link"): st.markdown(f"[Open original article]({item['Link']})")
                    else: st.info("No crypto headlines were returned by the provider.")
                except Exception: st.info("Crypto headlines are temporarily unavailable.")
            except Exception as e:
                st.error(str(e))

st.divider()
st.header("💼 Portfolio Manager")
st.caption("Add each holding's ticker, market, quantity and average buy price. Latest available quotes and unrealised P/L are fetched automatically when you click Refresh portfolio.")
default_portfolio = pd.DataFrame([
    {"Ticker": "RELIANCE", "Market": "India NSE", "Quantity": 0.0, "Average Buy Price": 0.0},
    {"Ticker": "AAPL", "Market": "USA", "Quantity": 0.0, "Average Buy Price": 0.0},
    {"Ticker": "BTC", "Market": "Crypto", "Quantity": 0.0, "Average Buy Price": 0.0},
])
portfolio = st.data_editor(
    default_portfolio,
    num_rows="dynamic",
    use_container_width=True,
    column_config={
        "Ticker": st.column_config.TextColumn("Ticker", required=True),
        "Market": st.column_config.SelectboxColumn("Market", options=["India NSE", "India BSE", "USA", "Crypto"], required=True),
        "Quantity": st.column_config.NumberColumn("Quantity", min_value=0.0, step=1.0),
        "Average Buy Price": st.column_config.NumberColumn("Average Buy Price", min_value=0.0, step=0.01),
    },
    key="portfolio_editor",
)
if st.button("Refresh portfolio", type="secondary"):
    rows, total_cost, total_value = [], 0.0, 0.0
    for _, p in portfolio.iterrows():
        raw = str(p.get("Ticker", "")).strip().upper()
        qty = safe_num(p.get("Quantity")) or 0
        avg = safe_num(p.get("Average Buy Price")) or 0
        if not raw or qty <= 0:
            continue
        mkt = str(p.get("Market", "USA"))
        if mkt == "India NSE":
            sym = raw if raw.endswith(".NS") else raw.removesuffix(".BO") + ".NS"
        elif mkt == "India BSE":
            sym = raw if raw.endswith(".BO") else raw.removesuffix(".NS") + ".BO"
        elif mkt == "Crypto":
            sym = raw if "-" in raw else raw + "-USD"
        else:
            sym = raw
        try:
            q = yf.Ticker(sym).history(period="5d", interval="1d")
            if q.empty:
                raise ValueError("Quote unavailable")
            price = float(q["Close"].dropna().iloc[-1])
            cost = qty * avg
            value = qty * price
            pnl = value - cost
            total_cost += cost
            total_value += value
            rows.append({"Ticker": sym, "Quantity": qty, "Avg cost": avg, "Latest price": price,
                         "Invested value": cost, "Market value": value, "Unrealised P/L": pnl,
                         "P/L %": (pnl/cost*100) if cost else None})
        except Exception as ex:
            rows.append({"Ticker": sym, "Error": str(ex)})
    if rows:
        out = pd.DataFrame(rows)
        st.dataframe(out, use_container_width=True, hide_index=True)
        if total_cost:
            pnl_total = total_value - total_cost
            a,b,c = st.columns(3)
            a.metric("Invested value", f"{total_cost:,.2f}")
            b.metric("Current value", f"{total_value:,.2f}")
            c.metric("Unrealised P/L", f"{pnl_total:,.2f}", f"{pnl_total/total_cost*100:.2f}%")
            st.caption("Portfolio totals are meaningful only when all holdings are in the same currency. This MVP does not convert INR and USD.")
    else:
        st.info("Add at least one holding with quantity greater than zero, then refresh.")
st.caption("Portfolio entries are held in the current app session; this MVP does not yet provide permanent cloud storage, tax-lot accounting or currency conversion.")

st.divider()
st.caption("Important: For research and education only. Not financial advice. Data may be delayed, incomplete, revised or unavailable. Yahoo Finance/yfinance is unofficial and is not a guaranteed real-time or licensed market-data feed. Never trade solely on this score.")
