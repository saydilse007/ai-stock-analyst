
import streamlit as st
try:
    from streamlit_searchbox import st_searchbox
    LIVE_SEARCHBOX_AVAILABLE = True
except ImportError:
    # Keep the app running if the deployment has not installed the optional
    # type-ahead component yet. requirements.txt in this release installs it.
    st_searchbox = None
    LIVE_SEARCHBOX_AVAILABLE = False

# Streamlit APIs are left unmodified; no st.write monkey-patching is used.
import yfinance as yf
import pandas as pd
import numpy as np
import requests
import time
import zipfile
import re
from io import BytesIO
from datetime import datetime, timezone

st.set_page_config(page_title="AI Stock Analyst | Investor Desk", page_icon="📈", layout="wide")
st.markdown("""
<style>
:root {--forest:#073d32;--forest2:#0b5544;--lime:#9be45b;--lime2:#c5f28b;--ink:#18332c;--muted:#71847b;--line:#e4eae5;--canvas:#f5f7f4}
.block-container{padding-top:1.05rem;padding-bottom:3rem;max-width:1600px}
[data-testid="stAppViewContainer"]{background:#f5f7f4!important;color:#111!important}
[data-testid="stHeader"]{background:rgba(245,247,244,.96)}
[data-testid="stSidebar"]{background:#edf5eb!important;border-right:1px solid #dce7df}
[data-testid="stSidebar"] *{color:#ffffff!important}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{color:#40564c}
h1,h2,h3,h4{color:#103f33!important;letter-spacing:-.025em}
.stCaption,[data-testid="stCaptionContainer"]{color:#7a8b82!important}
[data-testid="stMetric"]{background:#fff;padding:12px 13px;border:1px solid #e4eae5;border-radius:16px;box-shadow:0 5px 18px rgba(18,55,39,.055);min-height:88px;overflow:visible}
[data-testid="stMetricLabel"]{color:#708279!important;font-weight:700;font-size:.76rem!important}
[data-testid="stMetricValue"]{color:#103f33!important;font-weight:800;font-size:1.12rem!important;white-space:normal!important;overflow-wrap:anywhere!important;word-break:break-word!important}
[data-testid="stMetricValue"] div{white-space:normal!important;overflow:visible!important;text-overflow:clip!important;font-size:1.12rem!important}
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
.dash-card{background:#fff;border:1px solid #e2e9e2;border-radius:18px;padding:18px 19px;min-height:132px;box-shadow:0 7px 20px rgba(10,55,40,.055)}
.dash-kicker{font-size:.72rem;font-weight:850;letter-spacing:.075em;color:#71847b;text-transform:uppercase}
.dash-number{font-size:1.65rem;font-weight:850;color:#073d32;margin-top:13px;line-height:1.2}
.dash-sub{font-size:.82rem;color:#829188;margin-top:7px}
.ai-panel{background:linear-gradient(145deg,#fff,#f2f8ef);border:1px solid #e2e9e2;border-radius:20px;padding:20px;min-height:280px;box-shadow:0 7px 20px rgba(10,55,40,.055)}
.ai-orb{width:68px;height:68px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#d5ff9c,#8fdf54 48%,#0b5544 100%);margin:5px auto 14px;box-shadow:0 8px 22px rgba(89,169,74,.22)}
.quick-chip{display:inline-block;background:#eef7e9;border:1px solid #d8ebce;color:#245b3e;border-radius:22px;padding:6px 10px;margin:3px;font-size:.74rem;font-weight:700}
/* V21: clear search field and meaningful status-card colours */
[data-testid="stTextInput"] input, [data-baseweb="input"] input {
  background:#ffffff!important; border:2px solid #7b9b8d!important;
  border-radius:12px!important; min-height:46px!important;
  padding:10px 13px!important; color:#18332c!important;
}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within,
[data-baseweb="input"]:focus-within {
  border:2px solid #0b7257!important;
  box-shadow:0 0 0 3px rgba(11,114,87,.14)!important;
}
[data-testid="stTextInput"] input::placeholder, input::placeholder {
  color:#687c72!important; opacity:1!important;
}
.status-card {border-radius:15px!important;padding:15px 16px!important;min-height:120px!important;margin:5px 0!important;border:1.5px solid!important;box-shadow:0 5px 14px rgba(20,50,35,.07)!important}
.status-green {background:#e2f4e6!important;border-color:#9bd5aa!important}
.status-red {background:#fde7e5!important;border-color:#e9aaa4!important}
.status-yellow {background:#fff3d2!important;border-color:#e8cf83!important}
.status-green .status-heading {color:#126b35!important}
.status-red .status-heading {color:#ad241b!important}
.status-yellow .status-heading {color:#805600!important}
.status-detail {color:#263b31!important;font-weight:650!important}
.verdict-panel {padding:20px 23px;border-radius:18px;margin:14px 0 20px;border:1.5px solid;box-shadow:0 8px 22px rgba(20,50,35,.07)}
.verdict-green {background:#e2f4e6!important;border-color:#9bd5aa!important;color:#145c32!important}
.verdict-red {background:#fde7e5!important;border-color:#e9aaa4!important;color:#9f211a!important}
.verdict-yellow {background:#fff3d2!important;border-color:#e8cf83!important;color:#765100!important}
.verdict-panel h2 {font-size:1.35rem;margin:.25rem 0;color:inherit!important}
/* V24: make the third-party live search box unmistakable */
[data-testid="stSearchbox"], [class*="searchbox"], [class*="Searchbox"] { width:100%!important; }
[data-testid="stSearchbox"] input, [class*="searchbox"] input, [class*="Searchbox"] input,
[data-testid="stTextInput"] input, input[placeholder*="Type"], input[placeholder*="Search"] {
  background:#ffffff!important; color:#102f25!important; border:2px solid #557d69!important;
  border-radius:13px!important; min-height:50px!important; padding:11px 15px!important;
  font-size:1rem!important; font-weight:600!important; box-shadow:0 2px 7px rgba(7,61,50,.08)!important;
}
[data-testid="stSearchbox"] [data-baseweb="input"], [class*="searchbox"] [data-baseweb="input"],
[data-testid="stTextInput"] [data-baseweb="input"] {
  background:#fff!important; border:2px solid #557d69!important; border-radius:13px!important;
}
[data-testid="stSearchbox"] [data-baseweb="input"]:focus-within,
[class*="searchbox"] [data-baseweb="input"]:focus-within,
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within {
  border-color:#087a51!important; box-shadow:0 0 0 4px rgba(8,122,81,.16)!important;
}
[data-testid="stSearchbox"] input::placeholder, [class*="searchbox"] input::placeholder,
[data-testid="stTextInput"] input::placeholder {color:#526b5e!important;opacity:1!important;font-weight:500!important}
/* Consistent high-contrast text in all widgets and browser themes */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] { color:#111111 !important; }
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li, [data-testid="stWidgetLabel"],
[data-testid="stTextInput"] label, [data-testid="stSelectbox"] label,
[data-baseweb="select"] *, [data-baseweb="input"] *, input, textarea,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color:#111111 !important; }
[data-testid="stSidebar"] *, [data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] * { color:#111111 !important; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div, input, textarea { background:#ffffff !important; }
[data-testid="stAlert"] * { color:#111111 !important; }
.stButton button p, [data-testid="stFormSubmitButton"] button p {color:#ffffff!important}
</style>
""", unsafe_allow_html=True)

head_a, head_b = st.columns([3, 2])
with head_a:
    st.markdown("<div style='font-size:2rem;font-weight:900;color:#073d32;letter-spacing:-.045em;line-height:1.15'>📈 AI Stock Analyst</div><div style='color:#7a8b82;font-size:.86rem;margin-top:5px'>Your personal investment research workspace</div>", unsafe_allow_html=True)
with head_b:
    st.markdown("<div style='text-align:right;padding-top:12px;color:#72847b;font-size:.78rem;font-weight:700;letter-spacing:.06em'>INDIAN MARKETS ONLY<br>STOCKS · ETFs · CRYPTO</div>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div style='font-size:1.45rem;font-weight:850;color:#fff'>◩ Investor Desk</div><div style='font-size:.78rem;color:#b8d0c5;margin-bottom:18px'>Your market workspace</div>", unsafe_allow_html=True)
    st.header("Settings")
    market = "India (NSE/BSE)"
    st.markdown("**Market:** 🇮🇳 India only (NSE + BSE)")
    style = st.multiselect("Analysis horizon", ["Long-term (1–5 years)", "Swing / short-term"], default=["Long-term (1–5 years)", "Swing / short-term"])
    refresh = st.selectbox("Auto-refresh", ["Off", "1 minute", "5 minutes", "15 minutes"], index=0)
    st.caption("Refresh frequency is best-effort. Provider rate limits and exchange delays apply.")
    st.divider()
    st.caption("ETF backtest: Yahoo Finance historical OHLCV cross-checked against user-supplied authorised NSE official EOD bhavcopy; missing/mismatched dates are excluded. Not live exchange-certified data.")

if refresh != "Off":
    seconds = {"1 minute":60, "5 minutes":300, "15 minutes":900}[refresh]
    st.session_state["last_full_run"] = time.time()
    @st.fragment(run_every=seconds)
    def _auto_refresh():
        # Reruns the app without reloading the page, so selections are kept.
        if time.time() - st.session_state["last_full_run"] >= seconds - 1:
            st.rerun()
    _auto_refresh()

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
        missing = value is None or (isinstance(value, str) and value.strip().lower() in {"none", "nan", "", "null", "n/a", "not available", "not supplied"})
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

def official_announcement_links(symbol):
    return {
        "NSE corporate announcements": f"https://www.nseindia.com/companies-listing/corporate-filings-announcements",
        "BSE corporate announcements": f"https://www.bseindia.com/corporates/ann.html"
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

INDIAN_ETF_DIRECTORY = [
    ("Motilal Oswal Nifty India Defence ETF", "MODEFENCE.NS"),
    # Exchange symbols cross-checked against NSE Clearing's Nov-2026 eligible ETF list,
    # issuer factsheets, and current Indian ETF listings. Live search supplements this set.
    ("Nippon India ETF Nifty 50 BeES", "NIFTYBEES.NS"),
    ("Nippon India ETF Bank BeES", "BANKBEES.NS"),
    ("Nippon India ETF Junior BeES", "JUNIORBEES.NS"),
    ("Nippon India ETF PSU Bank BeES", "PSUBNKBEES.NS"),
    ("Nippon India ETF Nifty IT", "ITBEES.NS"),
    ("Nippon India ETF Nifty Pharma", "PHARMABEES.NS"),
    ("Nippon India ETF Nifty Auto", "AUTOBEES.NS"),
    ("Nippon India ETF Nifty Midcap 150", "MID150BEES.NS"),
    ("Nippon India ETF Infra BeES", "INFRABEES.NS"),
    ("Nippon India ETF Gold BeES", "GOLDBEES.NS"),
    ("Nippon India ETF Silver BeES", "SILVERBEES.NS"),
    ("CPSE ETF", "CPSEETF.NS"),
    ("ICICI Prudential Nifty ETF", "NIFTYIETF.NS"),
    ("ICICI Prudential Nifty Next 50 ETF", "NEXT50IETF.NS"),
    ("SBI ETF Nifty 50", "SETFNIF50.NS"),
    ("SBI ETF Nifty Bank", "SBIBANKNIF.NS"),
    ("SBI ETF Nifty Next 50", "SBINEXT50.NS"),
    ("Mirae Asset Nifty 50 ETF", "NIFTYETF.NS"),
    ("Mirae Asset Nifty Midcap 150 ETF", "MIDCAPETF.NS"),
    ("Mirae Asset Nifty Next 50 ETF", "NEXT50.NS"),
    ("Kotak Nifty ETF", "NIFTY1.NS"),
    ("Kotak PSU Bank ETF", "PSUBANK.NS"),
    ("UTI Nifty ETF", "NIFTYBETA.NS"),
    ("UTI Bank ETF", "BANKBETA.NS"),
    ("HDFC Nifty ETF", "HDFCNIFTY.NS"),
    ("HDFC Nifty Bank ETF", "HDFCNIFBAN.NS"),
    ("Aditya Birla Sun Life Nifty ETF", "BSLNIFTY.NS"),
    ("Kotak IT ETF", "IT.NS"),
    ("Mirae Asset IT ETF", "ITETF.NS"),
    ("Axis Nifty ETF", "NIFTYAXIS.NS"),
    ("Motilal Oswal Nasdaq 100 ETF", "MON100.NS"),
    ("Bharat 22 ETF", "ICICIB22.NS"),
]

@st.cache_data(ttl=21600, show_spinner=False)
def load_nse_etf_directory():
    """Fetch the complete currently tradable ETF symbol file published by NSE.
    The curated directory remains a fallback if NSE is temporarily unavailable.
    """
    url = "https://nsearchives.nseindia.com/content/equities/eq_etfseclist.csv"
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "text/csv,*/*", "Referer": "https://www.nseindia.com/"}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    from io import BytesIO
    frame = pd.read_csv(BytesIO(response.content))
    frame.columns = [str(c).strip().upper() for c in frame.columns]
    symbol_col = next((c for c in frame.columns if c in {"SYMBOL", "TCKR SYM", "TICKER"}), None)
    name_col = next((c for c in frame.columns if c in {"NAME OF COMPANY", "COMPANY NAME", "NAME", "SECURITY NAME"}), None)
    if not symbol_col:
        raise ValueError("NSE ETF file did not contain a recognised symbol column")
    directory = []
    for _, row in frame.iterrows():
        symbol = str(row.get(symbol_col, "")).strip().upper()
        if not symbol or symbol in {"NAN", "SYMBOL"} or symbol == "-":
            continue
        name = str(row.get(name_col, symbol)).strip() if name_col else symbol
        if not name or name.upper() == "NAN":
            name = symbol
        directory.append((name, f"{symbol}.NS"))
    # De-duplicate by exchange ticker while preserving the first official name.
    unique = {}
    for name, ticker in directory:
        unique.setdefault(ticker, (name, ticker))
    if not unique:
        raise ValueError("NSE ETF file was empty")
    return list(unique.values())


@st.cache_data(ttl=21600, show_spinner=False)
def load_nse_equity_directory():
    """Load NSE's official listed equity securities universe (EQ series)."""
    urls = [
        "https://archives.nseindia.com/content/equities/EQUITY_L.csv",
        "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv",
    ]
    headers = {"User-Agent": "Mozilla/5.0", "Accept": "text/csv,*/*", "Referer": "https://www.nseindia.com/"}
    last_error = None
    for url in urls:
        try:
            response = requests.get(url, headers=headers, timeout=25)
            response.raise_for_status()
            from io import BytesIO
            frame = pd.read_csv(BytesIO(response.content))
            frame.columns = [str(c).strip().upper() for c in frame.columns]
            symbol_col = next((c for c in frame.columns if c in {"SYMBOL", "TCKR SYM", "TICKER"}), None)
            series_col = next((c for c in frame.columns if c in {" SERIES", "SERIES"}), None)
            name_col = next((c for c in frame.columns if c in {"NAME OF COMPANY", "COMPANY NAME", "NAME"}), None)
            if not symbol_col:
                raise ValueError("NSE equity file did not contain a recognised symbol column")
            if series_col:
                frame = frame[frame[series_col].astype(str).str.strip().str.upper().eq("EQ")]
            directory = []
            for _, row in frame.iterrows():
                symbol = str(row.get(symbol_col, "")).strip().upper()
                if not symbol or symbol in {"NAN", "SYMBOL"} or symbol == "-":
                    continue
                name = str(row.get(name_col, symbol)).strip() if name_col else symbol
                if not name or name.upper() == "NAN": name = symbol
                directory.append((name, f"{symbol}.NS"))
            unique = {}
            for name, ticker in directory: unique.setdefault(ticker, (name, ticker))
            if not unique: raise ValueError("NSE equity directory was empty")
            return list(unique.values())
        except Exception as exc:
            last_error = exc
    raise RuntimeError(f"NSE equity directory unavailable: {last_error}")


def _rally_scan_metrics(hist, symbol, name, benchmark_returns=None):
    """Score early setups separately from already-confirmed rallies using daily OHLCV."""
    if hist is None or hist.empty or "Close" not in hist or len(hist) < 65:
        return None
    h = hist.copy()
    close = pd.to_numeric(h["Close"], errors="coerce").dropna()
    if len(close) < 65: return None
    last = safe_num(close.iloc[-1]); prev = safe_num(close.iloc[-2])
    if last is None or prev in (None, 0): return None
    change1 = (last / prev - 1) * 100
    change5 = (last / close.iloc[-6] - 1) * 100 if len(close) >= 6 and close.iloc[-6] else np.nan
    change20 = (last / close.iloc[-21] - 1) * 100 if len(close) >= 21 and close.iloc[-21] else np.nan
    change60 = (last / close.iloc[-61] - 1) * 100 if len(close) >= 61 and close.iloc[-61] else np.nan
    sma20 = close.rolling(20).mean(); sma50 = close.rolling(50).mean(); sma200 = close.rolling(200).mean()
    s20 = safe_num(sma20.iloc[-1]); s20_prev = safe_num(sma20.iloc[-6])
    s50 = safe_num(sma50.iloc[-1]); s200 = safe_num(sma200.iloc[-1])
    delta = close.diff(); gains = delta.clip(lower=0).rolling(14).mean(); losses = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gains / losses.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    # Correct edge handling for zero-loss / flat series.
    rsi = rsi.where(losses.ne(0), 100.0)
    rsi = rsi.where(~(gains.eq(0) & losses.eq(0)), 50.0)
    rsi_now = safe_num(rsi.iloc[-1]); rsi_5ago = safe_num(rsi.iloc[-6]) if len(rsi) >= 6 else None
    rsi_delta = (rsi_now-rsi_5ago) if rsi_now is not None and rsi_5ago is not None else 0
    vol_ratio = None
    if "Volume" in h.columns:
        vols = pd.to_numeric(h["Volume"], errors="coerce").reindex(close.index).dropna()
        if len(vols) >= 21 and safe_num(vols.iloc[-21:-1].mean()) not in (None, 0):
            vol_ratio = float(vols.iloc[-1] / vols.iloc[-21:-1].mean())
    breakout = bool(len(close) >= 61 and last > float(close.iloc[-61:-1].max()))
    # Benchmark-relative strength over 20 sessions, when NIFTY data is available.
    relative_strength = None
    if benchmark_returns is not None:
        relative_strength = change20 - float(benchmark_returns)
    # MACD histogram improvement over the last five sessions.
    ema12 = close.ewm(span=12, adjust=False).mean(); ema26 = close.ewm(span=26, adjust=False).mean()
    macd_hist = (ema12-ema26) - (ema12-ema26).ewm(span=9, adjust=False).mean()
    macd_now = safe_num(macd_hist.iloc[-1]); macd_5ago = safe_num(macd_hist.iloc[-6])
    macd_improving = macd_now is not None and macd_5ago is not None and macd_now > macd_5ago
    macd_bullish = macd_now is not None and macd_now > 0
    # Keep scanner confirmation aligned with the individual analysis technical trend.
    technical_trend_confirmed = (s50 is not None and last > s50 and macd_bullish
                                 and rsi_now is not None and rsi_now >= 50)
    technical_trend_bearish = ((s200 is not None and last < s200) and not macd_bullish)
    # Compression: recent 10-day high-low range is smaller than the prior 20-day range.
    contraction = False
    if "High" in h and "Low" in h and len(h) >= 31:
        hi = pd.to_numeric(h["High"], errors="coerce"); lo = pd.to_numeric(h["Low"], errors="coerce")
        recent_range = (hi.iloc[-10:].max()-lo.iloc[-10:].min()) / max(last, 1e-9)
        prior_range = (hi.iloc[-30:-10].max()-lo.iloc[-30:-10].min()) / max(last, 1e-9)
        contraction = bool(pd.notna(recent_range) and pd.notna(prior_range) and recent_range < prior_range * .8)
    # 100-point early setup score. Unavailable inputs contribute zero, never a negative signal.
    score = 0
    if vol_ratio is not None:
        score += 20 if vol_ratio >= 1.8 else 15 if vol_ratio >= 1.4 else 8 if vol_ratio >= 1.15 else 0
    score += 15 if rsi_now is not None and 48 <= rsi_now <= 65 and rsi_delta >= 2 else 8 if rsi_now is not None and 45 <= rsi_now <= 68 and rsi_delta > 0 else 0
    score += 15 if s20 is not None and s50 is not None and last > s20 > s50 and s20_prev is not None and s20 > s20_prev else 8 if s20 is not None and last > s20 and s20_prev is not None and s20 > s20_prev else 0
    if relative_strength is not None: score += 15 if relative_strength >= 3 else 9 if relative_strength > 0 else 0
    score += 10 if macd_improving else 0
    score += 10 if contraction else 0
    near_high = len(close) >= 20 and last >= float(close.iloc[-20:].max()) * .97
    score += 15 if near_high and not breakout else 8 if near_high else 0
    # Early means momentum is building before a large price extension: <=5% over 5 sessions.
    early_eligible = (score >= 50 and pd.notna(change5) and -2.0 <= change5 <= 5.0
                      and pd.notna(change20) and change20 <= 10.0 and not breakout)
    # A single-day price spike with volume is NOT a confirmed rally.
    # Confirmation requires a genuine 60-session breakout, volume expansion,
    # and bullish technical structure; this avoids the V25 false-positive class.
    confirmed = bool(breakout and vol_ratio is not None and vol_ratio >= 1.5
                     and technical_trend_confirmed and not technical_trend_bearish)
    if not early_eligible and not confirmed: return None
    if score >= 80: score_label = "Very Strong"
    elif score >= 65: score_label = "Strong"
    elif score >= 50: score_label = "Watchlist"
    else: score_label = "Not shortlisted"
    return {"Company": name, "Symbol": symbol.replace(".NS", ""), "Last Close (₹)": round(last,2),
            "1-Day Change (%)": round(change1,2), "5-Day Change (%)": round(float(change5),2),
            "20-Day Change (%)": round(float(change20),2), "60-Day Change (%)": round(float(change60),2) if pd.notna(change60) else None,
            "RSI (14)": round(rsi_now,1) if rsi_now is not None else None,
            "Volume vs 20-Day Avg": round(vol_ratio,2) if vol_ratio is not None else None,
            "Early Rally Score": int(score), "Score Status": score_label,
            "Technical Trend": "Bullish" if technical_trend_confirmed else "Bearish" if technical_trend_bearish else "Not confirmed",
            "Early Candidate": bool(early_eligible), "Confirmed Rally": bool(confirmed),
            "NIFTY Relative Strength (20D, pp)": round(relative_strength,2) if relative_strength is not None else None,
            "Rally Signal": "Confirmed 60-day breakout + bullish trend" if confirmed else "Early accumulation / momentum"}


@st.cache_data(ttl=1800, show_spinner=False)
def scan_all_indian_stocks():
    """Scan NSE EQ stocks and split pre-breakout early setups from confirmed rallies."""
    directory = load_nse_equity_directory()
    symbols = [ticker for _, ticker in directory]
    names = {ticker: name for name, ticker in directory}
    hits, scanned, errors = [], 0, []
    benchmark_returns = None
    try:
        benchmark = yf.download("^NSEI", period="8mo", interval="1d", auto_adjust=False, progress=False, threads=False, timeout=25, multi_level_index=False)
        if benchmark is not None and not benchmark.empty and "Close" in benchmark:
            bc = pd.to_numeric(benchmark["Close"], errors="coerce").dropna()
            if len(bc) >= 21: benchmark_returns = float((bc.iloc[-1]/bc.iloc[-21]-1)*100)
    except Exception:
        benchmark_returns = None
    for start in range(0, len(symbols), 60):
        batch = symbols[start:start+60]
        try:
            data = yf.download(batch, period="8mo", interval="1d", group_by="ticker", auto_adjust=False,
                               progress=False, threads=True, timeout=30)
            if data is None or data.empty:
                errors.append(f"Empty response for batch {start//60+1}"); continue
            if isinstance(data.columns, pd.MultiIndex):
                top = set(data.columns.get_level_values(0))
                for ticker in batch:
                    if ticker not in top: continue
                    hist = data[ticker].copy()
                    row = _rally_scan_metrics(hist, ticker, names.get(ticker, ticker), benchmark_returns)
                    if row: hits.append(row)
                    scanned += 1
            else:
                ticker = batch[0]
                row = _rally_scan_metrics(data.copy(), ticker, names.get(ticker, ticker), benchmark_returns)
                if row: hits.append(row)
                scanned += 1
        except Exception as exc:
            errors.append(str(exc)[:180])
    result = pd.DataFrame(hits)
    if not result.empty:
        result = result.sort_values(["Early Rally Score", "5-Day Change (%)"], ascending=[False, True])
    early = result[result["Early Candidate"]].copy() if not result.empty else pd.DataFrame()
    confirmed = result[result["Confirmed Rally"]].copy() if not result.empty else pd.DataFrame()
    return {"results": result, "early": early, "confirmed": confirmed, "total_symbols": len(symbols),
            "scanned": scanned, "errors": errors, "benchmark_available": benchmark_returns is not None,
            "source": "NSE listed EQ securities + Yahoo Finance daily OHLCV; NIFTY relative strength where available"}


@st.cache_data(ttl=1800, show_spinner=False)
def scan_all_indian_etfs():
    """Scan NSE-listed Indian ETFs for early momentum and confirmed breakouts."""
    directory = load_nse_etf_directory()
    symbols = [ticker for _, ticker in directory]
    names = {ticker: name for name, ticker in directory}
    hits, scanned, errors = [], 0, []
    for start in range(0, len(symbols), 40):
        batch = symbols[start:start+40]
        try:
            data = yf.download(batch, period="8mo", interval="1d", group_by="ticker", auto_adjust=False,
                               progress=False, threads=True, timeout=30)
            if data is None or data.empty:
                errors.append(f"Empty ETF response for batch {start//40+1}"); continue
            if isinstance(data.columns, pd.MultiIndex):
                top = set(data.columns.get_level_values(0))
                for ticker in batch:
                    if ticker not in top: continue
                    row = _rally_scan_metrics(data[ticker].copy(), ticker, names.get(ticker, ticker), None)
                    if row:
                        row["Asset Type"] = "Indian ETF"
                        row["Underlying Confirmation"] = "Review underlying index / asset separately"
                        hits.append(row)
                    scanned += 1
            else:
                ticker = batch[0]
                row = _rally_scan_metrics(data.copy(), ticker, names.get(ticker, ticker), None)
                if row:
                    row["Asset Type"] = "Indian ETF"
                    row["Underlying Confirmation"] = "Review underlying index / asset separately"
                    hits.append(row)
                scanned += 1
        except Exception as exc:
            errors.append(str(exc)[:180])
    result = pd.DataFrame(hits)
    if not result.empty:
        result = result.sort_values(["Early Rally Score", "5-Day Change (%)"], ascending=[False, True])
    early = result[result["Early Candidate"]].copy() if not result.empty else pd.DataFrame()
    confirmed = result[result["Confirmed Rally"]].copy() if not result.empty else pd.DataFrame()
    return {"results": result, "early": early, "confirmed": confirmed,
            "total_symbols": len(symbols), "scanned": scanned, "errors": errors,
            "source": "NSE official ETF trading directory + Yahoo Finance daily OHLCV"}


CRYPTO_DIRECTORY = [
    ("Bitcoin", "BTC-USD"), ("Ethereum", "ETH-USD"), ("Solana", "SOL-USD"),
    ("XRP", "XRP-USD"), ("BNB", "BNB-USD"), ("Dogecoin", "DOGE-USD"),
    ("Cardano", "ADA-USD"), ("Avalanche", "AVAX-USD"), ("Chainlink", "LINK-USD"),
    ("Polkadot", "DOT-USD"), ("Litecoin", "LTC-USD"), ("Bitcoin Cash", "BCH-USD"),
]

@st.cache_data(ttl=300, show_spinner=False)
def _lookup_instruments_cached(q, market_choice, asset_type="stock"):
    """Cached search with curated India ETF/stock and crypto results."""
    ql = (q or "").casefold().strip()
    if len(ql) < 2:
        return []
    found = []
    if asset_type == "etf":
        # Search the full NSE-published ETF universe first (refreshed every 6 hours).
        # Fall back to the curated list if NSE blocks the request or is unavailable.
        try:
            india_etfs = load_nse_etf_directory()
            directory_source = "NSE official ETF list"
        except Exception:
            india_etfs = INDIAN_ETF_DIRECTORY
            directory_source = "India ETF fallback list"
        seen_symbols = set()
        for name, symbol in india_etfs:
            base_symbol = symbol.split(".")[0].casefold()
            if ql in name.casefold() or ql in base_symbol or ql in symbol.casefold():
                if symbol.casefold() in seen_symbols:
                    continue
                seen_symbols.add(symbol.casefold())
                found.append({"label": f"{name} · {symbol} · {directory_source}", "symbol": symbol,
                              "name": name, "exchange": "NSI", "quote_type": "ETF"})
    elif asset_type == "crypto":
        for name, symbol in CRYPTO_DIRECTORY:
            if ql in name.casefold() or ql in symbol.casefold():
                found.append({"label": f"{name} · {symbol} · Crypto", "symbol": symbol,
                              "name": name, "exchange": "CRYPTO", "quote_type": "CRYPTOCURRENCY"})
    else:
        for name, base in INDIAN_EQUITY_DIRECTORY:
            if ql in name.casefold() or ql in base.casefold():
                symbol = base + ".NS"
                found.append({"label": f"{name} · {symbol} · Indian Equity", "symbol": symbol,
                              "name": name, "exchange": "NSI", "quote_type": "EQUITY"})
    # Yahoo search is a live provider feed, but one query can rank only a small
    # subset. For ETF searches, merge multiple India-focused live query variants.
    results = []
    search_terms = [q]
    if asset_type == "etf":
        search_terms.extend([f"India ETF {q}", f"NSE ETF {q}"])
    for term in search_terms:
        try:
            live_quotes = yf.Search(term, max_results=100 if asset_type == "etf" else 30, news_count=0).quotes or []
            results.extend(live_quotes)
        except Exception:
            continue
    for item in results:
        symbol = item.get("symbol")
        name = item.get("longname") or item.get("shortname") or item.get("name") or symbol
        exch = (item.get("exchange") or "").upper()
        qt = (item.get("quoteType") or "").upper()
        if not symbol:
            continue
        if asset_type == "etf":
            is_etf = qt in {"ETF", "MUTUALFUND"} or symbol.upper().endswith(".NS") and any(
                term in str(name).casefold() for term in ("etf", "fund", "bees"))
            if not is_etf:
                continue
            # Strict India-only ETF universe. International underlying exposure is
            # allowed only when the ETF itself is listed on NSE/BSE.
            if not symbol.upper().endswith((".NS", ".BO")):
                continue
        elif asset_type == "crypto":
            if not (qt in {"CRYPTOCURRENCY", "CRYPTO"} or symbol.upper().endswith(("-USD", "-USDT", "-BTC"))):
                continue
        else:
            # Stocks must be Indian exchange listings; reject US/global equities.
            if not symbol.upper().endswith((".NS", ".BO")):
                continue
        if any(x["symbol"].casefold() == symbol.casefold() for x in found):
            continue
        found.append({"label": f"{name} · {symbol} · {qt or asset_type.upper()}", "symbol": symbol,
                      "name": str(name), "exchange": exch, "quote_type": qt or asset_type.upper()})
    if asset_type == "stock":
        found.sort(key=lambda x: (
            0 if x["symbol"].upper().endswith((".NS", ".BO")) else 1,
            0 if x["name"].casefold().startswith(ql) or x["symbol"].casefold().startswith(ql) else 1,
            x["name"].casefold()))
    elif asset_type == "etf":
        found.sort(key=lambda x: (0 if x["symbol"].upper().endswith((".NS", ".BO")) else 1,
                                 0 if x["symbol"].casefold().startswith(ql) else 1,
                                 x["name"].casefold()))
        # Do not truncate NSE directory matches to 20: return the whole matching set.
        return found[:100]
    return found[:20]


def search_instruments(query, market_choice, asset_type="stock"):
    return _lookup_instruments_cached(query, market_choice, asset_type)


def render_live_search(label, placeholder, key, asset_type="stock"):
    """True type-ahead search: suggestions are fetched while the user types."""
    def _suggest(searchterm: str):
        matches = _lookup_instruments_cached(searchterm, market, asset_type)
        return [item["label"] for item in matches]

    if LIVE_SEARCHBOX_AVAILABLE:
        selected_label = st_searchbox(
            _suggest,
            key=f"{key}_live_search",
            label=label,
            placeholder=placeholder,
            clear_on_submit=False,
            debounce=250,
        )
        if not selected_label:
            return None
        query = str(selected_label).split(" · ", 1)[0]
        matches = _lookup_instruments_cached(query, market, asset_type)
        return next((item for item in matches if item["label"] == selected_label), None)
    # Fallback prevents ModuleNotFoundError on deployments missing the package.
    # Suggestions are shown live as the user types via the standard select box.
    query = st.text_input(label, placeholder=placeholder, key=f"{key}_live_search_fallback")
    matches = _lookup_instruments_cached(query, market, asset_type) if query.strip() else []
    if not matches:
        return None
    labels = [item["label"] for item in matches]
    chosen = st.selectbox("Matching instruments", labels, key=f"{key}_live_search_matches")
    return next((item for item in matches if item["label"] == chosen), None)


def analyse(symbol):
    t = yf.Ticker(symbol)
    is_crypto = str(symbol).upper().endswith(("-INR", "-USD"))
    days = 365 if is_crypto else 252  # trading days in one year
    hist = t.history(period="2y", interval="1d", auto_adjust=False)
    info = {}
    try: info = t.get_info()
    except Exception: pass
    if hist is None or hist.empty:
        raise ValueError("Price history unavailable. Check the ticker and market suffix (e.g. RELIANCE.NS, TCS.NS).")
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
    # A zero average loss means RSI is 100 when gains exist; if both
    # average gain and loss are zero, treat the flat market as RSI 50.
    rsi_series = rsi_series.where(loss != 0, np.where(gain > 0, 100.0, 50.0))
    rsi = safe_num(rsi_series.iloc[-1])
    # Classify short-term RSI direction from the last five valid RSI readings.
    rsi_recent = rsi_series.dropna().tail(5)
    rsi_momentum = "Not available"
    rsi_momentum_change = None
    if len(rsi_recent) >= 4:
        rsi_momentum_change = safe_num(rsi_recent.iloc[-1] - rsi_recent.iloc[0])
        if rsi_momentum_change is not None:
            rsi_momentum = "Upward" if rsi_momentum_change >= 2.0 else "Downward" if rsi_momentum_change <= -2.0 else "Consolidation"
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd = ema12-ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    macd_bull = bool(macd.iloc[-1] > signal.iloc[-1])
    high52 = safe_num(close.tail(days).max())
    low52 = safe_num(close.tail(days).min())
    ret1y = safe_num(close.iloc[-1]/close.iloc[-(days+1)]-1) if len(close)>days else None
    vol = safe_num(close.pct_change().tail(days).std()*np.sqrt(days))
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
    dividend_rate = safe_num(info.get("dividendRate"))
    dividend_yield = dividend_rate / last if dividend_rate is not None and last else None  # fraction of price
    target = safe_num(info.get("targetMeanPrice"))
    if target is None and not is_crypto:
        # Second source: Yahoo's separate analyst price-target data.
        try:
            target = safe_num((t.analyst_price_targets or {}).get("mean"))
        except Exception:
            pass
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

    fund_like = str(info.get("quoteType", "")).upper() in ("ETF", "MUTUALFUND", "CRYPTOCURRENCY")
    if action == "BUY SETUP WATCH" and not (fund_like or is_crypto) and score_coverage < 5:
        verdict="WAIT — NOT ENOUGH FUNDAMENTAL DATA"; color="orange"; action="WAIT"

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

    if target and last and not is_etf:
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


def analyse_crypto_inr(usd_pair):
    """Analyse a crypto asset in INR; prefer Yahoo's native INR pair, with USD/INR fallback."""
    base = str(usd_pair).upper().split("-")[0]
    inr_pair = f"{base}-INR"
    try:
        data = analyse(inr_pair)
        data["quote_currency"] = "INR"
        data["quote_symbol"] = inr_pair
        return data
    except Exception as inr_error:
        # Fallback: retain the USD pair's technical history and convert price-valued fields.
        data = analyse(usd_pair)
        fx_hist = yf.Ticker("INR=X").history(period="5d", interval="1d")
        if fx_hist is None or fx_hist.empty or "Close" not in fx_hist:
            raise ValueError(f"INR quote unavailable for {base}; USD/INR conversion also unavailable. {inr_error}")
        fx = safe_num(fx_hist["Close"].dropna().iloc[-1])
        if not fx or fx <= 0:
            raise ValueError("Could not retrieve a valid USD/INR exchange rate.")
        price_keys = ("last", "prev", "sma20", "sma50", "sma200", "high52", "low52", "target",
                      "atr", "support", "resistance", "buy_low", "buy_high", "sell_low", "sell_high")
        for key in price_keys:
            if key in data and isinstance(data[key], (int, float, np.number)) and np.isfinite(data[key]):
                data[key] = float(data[key]) * fx
        if isinstance(data.get("hist"), pd.DataFrame) and "Close" in data["hist"]:
            data["hist"] = data["hist"].copy()
            for col in ("Open", "High", "Low", "Close", "Adj Close"):
                if col in data["hist"]:
                    data["hist"][col] = data["hist"][col] * fx
        # Rebuild price-bearing explanatory text to avoid leaving USD figures in INR mode.
        data["quote_currency"] = "INR"
        data["quote_symbol"] = usd_pair
        data["fx_usdinr"] = fx
        return data


# ETF Algo Backtesting: historical simulation only; this module never sends broker orders.
def _etf_rsi(close, period=14):
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/period, adjust=False, min_periods=period).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/period, adjust=False, min_periods=period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

def _nse_symbol_key(value):
    return str(value).strip().upper().replace('.NS', '').replace('.BO', '')


def parse_uploaded_nse_bhavcopies(uploaded_files):
    """Parse user-supplied NSE official EOD CSV/ZIP files into (date,symbol)->close.

    This deliberately does not scrape NSE website endpoints. NSE historical EOD
    data access may require an authorised subscription; users provide files they
    are entitled to use.
    """
    records = {}
    errors = []
    if not uploaded_files:
        return records, ["No NSE EOD bhavcopy files uploaded."]

    def parse_frame(frame, filename):
        cols = {str(c).strip().upper().replace(' ', '').replace('_', ''): c for c in frame.columns}
        sym_col = next((cols[k] for k in ('TCKRSYMB','SYMBOL','SC_NAME','SECURITY') if k in cols), None)
        close_col = next((cols[k] for k in ('CLSPRIC','CLOSEPRICE','CLOSE','CLOSEPRICE(RS.)') if k in cols), None)
        date_col = next((cols[k] for k in ('BIZDT','TRADEDATE','DATE1','DATE','TIMESTAMP') if k in cols), None)
        series_col = next((cols[k] for k in ('SCTYSRS','SERIES') if k in cols), None)
        if not sym_col or not close_col:
            raise ValueError(f"{filename}: unrecognised NSE columns; expected symbol and close-price fields")
        # Determine report date from a date column first, then filename.
        file_date = None
        if date_col:
            parsed = pd.to_datetime(frame[date_col], errors='coerce', dayfirst=True).dropna()
            if not parsed.empty:
                file_date = parsed.iloc[0].date()
        if file_date is None:
            name = filename.upper()
            m = re.search(r'(20\d{6})', name)
            if m:
                file_date = pd.to_datetime(m.group(1), format='%Y%m%d', errors='coerce').date()
            if file_date is None:
                m = re.search(r'(\d{2})(\d{2})(20\d{2})', name)
                if m:
                    file_date = pd.to_datetime(''.join(m.groups()), format='%d%m%Y', errors='coerce').date()
        if file_date is None:
            raise ValueError(f"{filename}: could not determine the bhavcopy trading date")
        tmp = frame.copy()
        if series_col:
            tmp = tmp[tmp[series_col].astype(str).str.upper().isin(['EQ','BE','BZ'])]
        for _, row in tmp.iterrows():
            sym = _nse_symbol_key(row[sym_col])
            close = pd.to_numeric(row[close_col], errors='coerce')
            if sym and pd.notna(close) and float(close) > 0:
                records[(pd.Timestamp(file_date).normalize(), sym)] = float(close)

    for uploaded in uploaded_files:
        name = getattr(uploaded, 'name', 'uploaded_nse_file')
        raw_bytes = uploaded.getvalue() if hasattr(uploaded, 'getvalue') else uploaded.read()
        try:
            if name.lower().endswith('.zip'):
                with zipfile.ZipFile(BytesIO(raw_bytes)) as zf:
                    csv_names = [n for n in zf.namelist() if n.lower().endswith('.csv')]
                    if not csv_names:
                        raise ValueError('ZIP contains no CSV file')
                    for csv_name in csv_names:
                        frame = pd.read_csv(zf.open(csv_name))
                        parse_frame(frame, csv_name or name)
            else:
                frame = pd.read_csv(BytesIO(raw_bytes))
                parse_frame(frame, name)
        except Exception as exc:
            errors.append(f"{name}: {exc}")
    return records, errors


@st.cache_data(ttl=1800, show_spinner=False)
def run_etf_algo_backtest(symbols, start_date, end_date, starting_capital=500000,
                          strategy_mode="Strict (2 of 2)", initial_trade_amount=5000,
                          buy_on_dip_total=1000, nse_eod_records=None):
    """Daily-close simulation with strict NSE/Yahoo EOD close validation."""
    if not symbols:
        return {"error": "Select at least one ETF."}
    if len(symbols) > 40:
        return {"error": "Maximum 40 ETFs can be selected."}
    tickers = list(dict.fromkeys(str(x) for x in symbols))
    cash_reserve = 100000.0
    trading_capital = float(starting_capital) - cash_reserve
    if trading_capital <= 0:
        return {"error": "Starting capital must exceed the protected ₹1,00,000 cash reserve."}
    seed_budget_required = len(tickers) * (float(initial_trade_amount) + 5.0 * float(buy_on_dip_total))
    if seed_budget_required > trading_capital + 0.01:
        return {"error": f"Initial + five dip-level budgets require ₹{seed_budget_required:,.2f}, exceeding trading capital ₹{trading_capital:,.2f} after protecting the ₹1,00,000 reserve. Reduce budgets or select fewer ETFs."}
    if not nse_eod_records:
        return {"error": "Dual-source mode requires NSE official EOD bhavcopy CSV/ZIP files for the selected backtest dates. Upload authorised NSE files above; missing NSE data is not silently replaced by Yahoo."}
    raw = yf.download(tickers=tickers, start=start_date, end=end_date, auto_adjust=False,
                      group_by="ticker", progress=False, threads=True, timeout=25)
    if raw is None or raw.empty:
        return {"error": "Historical price data was unavailable for the selected ETFs."}

    frames, diagnostics = {}, []
    for ticker in tickers:
        try:
            if isinstance(raw.columns, pd.MultiIndex):
                hist = None
                for level in range(raw.columns.nlevels):
                    if ticker in raw.columns.get_level_values(level):
                        hist = raw.xs(ticker, axis=1, level=level, drop_level=True).copy()
                        break
                if hist is None:
                    continue
            else:
                if len(tickers) != 1:
                    continue
                hist = raw.copy()
            hist.columns = [str(c).title() for c in hist.columns]
            if not {"Close", "Volume"}.issubset(hist.columns):
                continue
            hist = hist.dropna(subset=["Close", "Volume"]).copy()
            # NSE is the reference close. Reject dates with missing NSE EOD rows
            # or a Yahoo/NSE close difference greater than 0.5%.
            yahoo_close = hist["Close"].astype(float)
            nse_close_values = []
            valid_dates = []
            rejected = 0
            for idx, yclose in yahoo_close.items():
                key = (pd.Timestamp(idx).tz_localize(None).normalize() if pd.Timestamp(idx).tzinfo else pd.Timestamp(idx).normalize(), _nse_symbol_key(ticker))
                nclose = nse_eod_records.get(key)
                if nclose is None or float(nclose) <= 0:
                    rejected += 1
                    continue
                diff_pct = abs(float(yclose) - float(nclose)) / float(nclose) * 100.0
                if diff_pct > 0.5:
                    rejected += 1
                    continue
                valid_dates.append(idx)
                nse_close_values.append(float(nclose))
            hist = hist.loc[valid_dates].copy()
            if len(hist) < 60:
                diagnostics.append({"ETF": ticker, "Rows": len(hist), "Rejected NSE/Yahoo dates": rejected, "Status": "Insufficient validated NSE dates"})
                continue
            # Use NSE official close after the cross-check; Yahoo still supplies volume.
            hist["Close"] = nse_close_values
            close = hist["Close"].astype(float)
            delta = close.diff()
            gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
            loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
            rs = gain / loss.replace(0, np.nan)
            hist["RSI"] = 100 - (100 / (1 + rs))
            # A continuously rising series has RSI 100, not NaN.
            hist.loc[(loss == 0) & (gain > 0), "RSI"] = 100.0
            hist.loc[(loss == 0) & (gain == 0), "RSI"] = 50.0
            ema12 = close.ewm(span=12, adjust=False).mean()
            ema26 = close.ewm(span=26, adjust=False).mean()
            hist["MACD"] = ema12 - ema26
            hist["MACD_SIGNAL"] = hist["MACD"].ewm(span=9, adjust=False).mean()
            hist["BUY_SIGNAL"] = (hist["RSI"] > 35) & (hist["MACD"] > hist["MACD_SIGNAL"]) & (hist["Volume"] > 20000)
            # Signals formed at day D close are only executable at the next available close.
            hist["BUY_EXEC_SIGNAL"] = hist["BUY_SIGNAL"].shift(1).astype("boolean").fillna(False).astype(bool)
            hist["DIP_EXEC_SIGNAL"] = hist["Close"].shift(1)
            frames[ticker] = hist
            diagnostics.append({"ETF": ticker, "Validated NSE rows": len(hist), "Rejected/missing dates": rejected, "Buy signals": int(hist["BUY_SIGNAL"].sum()), "Status": "NSE/Yahoo close difference <= 0.5%"})
        except Exception:
            continue
    if not frames:
        return {"error": "No selected ETF returned enough usable daily history."}

    dates = sorted(set().union(*(set(x.index) for x in frames.values())))
    cash = trading_capital
    positions = {t: {"units": 0.0, "cost": 0.0, "last_buy": None, "dips": 0} for t in frames}
    # Budgets are funded once from starting capital: one initial-buy tranche
    # and five dip tranches per approved ETF. Unused balances are swept monthly
    # into a pool and redistributed 50/50; no new capital is created.
    principal_budget = {t: float(initial_trade_amount) for t in tickers}
    dip_budget_per_level = {t: [float(buy_on_dip_total) for _ in range(5)] for t in tickers}
    monthly_profit = 0.0
    active_month = None
    trades, daily, comp_log = [], [], []
    etf_cashflows = {t: [] for t in frames}

    def allocate_month_pool(month_label, realised_profit):
        # Sweep every unspent budget exactly once. The same rupee is never
        # counted again in a later month after it has been redistributed.
        unused_principal = sum(principal_budget.values())
        unused_dip = sum(sum(levels) for levels in dip_budget_per_level.values())
        # Realised losses reduce the pool; never let a negative pool create a budget.
        pool = max(0.0, unused_principal + unused_dip + float(realised_profit))
        principal_per_etf = (pool * 0.5) / len(tickers)
        dip_per_level_per_etf = (pool * 0.5) / len(tickers) / 5.0
        for symbol in tickers:
            # The pool already contains the remaining funded balances. Re-seeding
            # the original base amounts here would create new money every month.
            # Redistribute the existing pool only; the order-size floor is enforced
            # separately at execution time, so sub-minimum allocations accumulate.
            principal_budget[symbol] = principal_per_etf
            dip_budget_per_level[symbol] = [dip_per_level_per_etf for _ in range(5)]
        comp_log.append({
            "Month": str(month_label),
            "Unused initial budget (₹)": unused_principal,
            "Unused dip budget (₹)": unused_dip,
            "Net realised profit (₹)": float(realised_profit),
            "Total redistribution pool (₹)": pool,
            "Principal pool (50%) (₹)": pool * 0.5,
            "Dip pool (50%) (₹)": pool * 0.5,
            "Principal added per ETF (₹)": principal_per_etf,
            "Dip added per level per ETF (₹)": dip_per_level_per_etf
        })

    for day in dates:
        month = pd.Timestamp(day).to_period("M")
        if active_month is None:
            active_month = month
        elif month != active_month:
            allocate_month_pool(active_month, monthly_profit)
            monthly_profit = 0.0
            active_month = month

        # Sell at today's close if the close is at least 3% above weighted average cost.
        eligible = []
        sold_today = set()
        for ticker, hist in frames.items():
            if day not in hist.index or positions[ticker]["units"] <= 0:
                continue
            price = float(hist.loc[day, "Close"])
            pos = positions[ticker]
            avg_cost = pos["cost"] / pos["units"]
            pct_gain = price / avg_cost - 1.0
            if pct_gain >= 0.03:
                eligible.append((pct_gain, ticker, price))
        if eligible:
            pct_gain, ticker, price = max(eligible, key=lambda x: x[0])
            pos = positions[ticker]
            proceeds = pos["units"] * price
            pnl = proceeds - pos["cost"]
            cash += proceeds
            monthly_profit += pnl
            sold_today.add(ticker)
            trades.append({
                "Date": day, "ETF": ticker, "Action": "SELL ALL", "Price (₹)": price,
                "Units": pos["units"], "Amount (₹)": proceeds, "Realised P&L (₹)": pnl,
                "Return %": pct_gain * 100,
                "Reason": "Daily close >= 3% above weighted average cost; highest eligible return; one sale/day"
            })
            etf_cashflows[ticker].append((pd.Timestamp(day), proceeds))
            positions[ticker] = {"units": 0.0, "cost": 0.0, "last_buy": None, "dips": 0}

        # Buy/dip signals are checked using the prior session close and filled at today's close.
        for ticker, hist in frames.items():
            if day not in hist.index or ticker in sold_today:
                continue
            row = hist.loc[day]
            price = float(row["Close"])
            pos = positions[ticker]
            prior_close = row["DIP_EXEC_SIGNAL"]

            if pos["units"] > 0:
                if (pos["dips"] < 5 and pos["last_buy"] is not None
                        and pd.notna(prior_close)
                        and float(prior_close) <= pos["last_buy"] * 0.95):
                    amount = float(dip_budget_per_level[ticker][pos["dips"]])
                    if cash >= amount and amount >= float(buy_on_dip_total):
                        units = amount / price
                        cash -= amount
                        pos["units"] += units
                        pos["cost"] += amount
                        pos["last_buy"] = price
                        dip_budget_per_level[ticker][pos["dips"]] = 0.0
                        pos["dips"] += 1
                        trades.append({
                            "Date": day, "ETF": ticker, "Action": f"DIP BUY {pos['dips']}/5",
                            "Price (₹)": price, "Units": units, "Amount (₹)": amount,
                            "Realised P&L (₹)": 0.0, "Reason": "Previous session close was 5% or more below previous buy price"
                        })
                        etf_cashflows[ticker].append((pd.Timestamp(day), -amount))
            elif bool(row["BUY_EXEC_SIGNAL"]):
                amount = float(principal_budget[ticker])
                # Spend only the currently allocated principal budget; unused
                # budget remains available for the month-end redistribution.
                if cash >= amount and amount >= float(initial_trade_amount):
                    units = amount / price
                    cash -= amount
                    principal_budget[ticker] = 0.0
                    positions[ticker] = {"units": units, "cost": amount, "last_buy": price, "dips": 0}
                    trades.append({
                        "Date": day, "ETF": ticker, "Action": "INITIAL BUY", "Price (₹)": price,
                        "Units": units, "Amount (₹)": amount, "Realised P&L (₹)": 0.0,
                        "Reason": "Previous session: RSI >35 + MACD bullish + daily volume >20,000"
                    })
                    etf_cashflows[ticker].append((pd.Timestamp(day), -amount))

        holdings = 0.0
        for ticker, pos in positions.items():
            if pos["units"] > 0:
                prior = frames[ticker].loc[:day, "Close"].dropna()
                if len(prior):
                    holdings += pos["units"] * float(prior.iloc[-1])
        daily.append({"Date": day, "Cash (₹)": cash, "Protected Reserve (₹)": cash_reserve, "Holdings (₹)": holdings,
                      "Portfolio Value (₹)": cash + cash_reserve + holdings})

    # Record the final month's sweep; it is a carry-forward balance for a
    # hypothetical following month and therefore does not alter past trades.
    allocate_month_pool(active_month, monthly_profit)

    trade_df = pd.DataFrame(trades)
    daily_df = pd.DataFrame(daily)
    open_rows = []
    etf_summary = []
    end_date_actual = pd.Timestamp(daily_df["Date"].iloc[-1])
    for ticker, pos in positions.items():
        last_price = float(frames[ticker]["Close"].dropna().iloc[-1])
        market_value = pos["units"] * last_price
        if pos["units"] > 0:
            open_rows.append({
                "ETF": ticker, "Units": pos["units"], "Invested (₹)": pos["cost"],
                "Market value (₹)": market_value, "Unrealised P&L (₹)": market_value - pos["cost"],
                "Dip buys used": pos["dips"]
            })

        ticker_trades = trade_df[trade_df["ETF"] == ticker] if not trade_df.empty else pd.DataFrame()
        realised_etf = float(ticker_trades.loc[ticker_trades["Action"].str.startswith("SELL"), "Realised P&L (₹)"].sum()) if not ticker_trades.empty else 0.0
        unrealised_etf = market_value - pos["cost"] if pos["units"] > 0 else 0.0
        cashflows = etf_cashflows[ticker][:]
        if pos["units"] > 0:
            cashflows.append((end_date_actual, market_value))
        # Money-weighted annualised return (XIRR-style) from dated buys, sells and ending marked value.
        etf_cagr = None
        if len(cashflows) >= 2:
            origin = min(d for d, _ in cashflows)
            dated = [( (d - origin).days / 365.25, amount) for d, amount in cashflows]
            if any(a < 0 for _, a in dated) and any(a > 0 for _, a in dated):
                def npv(rate):
                    return sum(amount / ((1.0 + rate) ** years) for years, amount in dated)
                lo, hi = -0.999, 10.0
                try:
                    if npv(lo) * npv(hi) <= 0:
                        for _ in range(120):
                            mid = (lo + hi) / 2
                            if npv(lo) * npv(mid) <= 0:
                                hi = mid
                            else:
                                lo = mid
                        etf_cagr = (lo + hi) / 2
                except (OverflowError, ZeroDivisionError):
                    etf_cagr = None
        etf_summary.append({
            "ETF": ticker, "Realised Profit (₹)": realised_etf,
            "Unrealised P&L (₹)": unrealised_etf,
            "Total P&L (₹)": realised_etf + unrealised_etf,
            "CAGR / Annualised XIRR (%)": etf_cagr * 100 if etf_cagr is not None else np.nan
        })

    open_df = pd.DataFrame(open_rows)
    etf_summary_df = pd.DataFrame(etf_summary).sort_values("Total P&L (₹)", ascending=False)
    realised = float(trade_df.loc[trade_df["Action"].str.startswith("SELL"), "Realised P&L (₹)"].sum()) if not trade_df.empty else 0.0
    unrealised = float(open_df["Unrealised P&L (₹)"].sum()) if not open_df.empty else 0.0
    final_value = float(daily_df["Portfolio Value (₹)"].iloc[-1])
    net = realised + unrealised
    years = max((pd.Timestamp(daily_df["Date"].iloc[-1]) - pd.Timestamp(daily_df["Date"].iloc[0])).days / 365.25, 1/365.25)
    total_return = final_value / float(starting_capital) - 1 if starting_capital else 0.0
    cagr = (final_value / float(starting_capital)) ** (1 / years) - 1 if final_value > 0 and starting_capital > 0 else -1.0
    completed = int(trade_df["Action"].str.startswith("SELL").sum()) if not trade_df.empty else 0
    buys = int(trade_df["Action"].str.contains("BUY").sum()) if not trade_df.empty else 0
    invested = float(open_df["Invested (₹)"].sum()) if not open_df.empty else 0.0

    # Monthly successful trades: count only completed SELL trades with positive realised P&L.
    if not trade_df.empty:
        sell_rows = trade_df[trade_df["Action"].str.startswith("SELL")].copy()
        sell_rows["Month"] = pd.to_datetime(sell_rows["Date"]).dt.to_period("M").astype(str)
        successful = sell_rows[sell_rows["Realised P&L (₹)"] > 0]
        monthly_successful = successful.groupby("Month").size().rename("Successful Trades").to_frame()
    else:
        monthly_successful = pd.DataFrame(columns=["Successful Trades"])
    all_months = pd.period_range(pd.Timestamp(daily_df["Date"].iloc[0]).to_period("M"),
                                 pd.Timestamp(daily_df["Date"].iloc[-1]).to_period("M"), freq="M").astype(str)
    monthly_successful = monthly_successful.reindex(all_months, fill_value=0).reset_index()
    monthly_successful.columns = ["Month", "Successful Trades"]

    # Both accounting identities must hold: cash + holdings = final value,
    # and starting capital + net P&L = final value.
    last_row = daily_df.iloc[-1]
    cash_holdings_difference = (float(last_row["Cash (₹)"]) + float(last_row["Protected Reserve (₹)"]) + float(last_row["Holdings (₹)"])) - final_value
    profit_reconciliation_difference = final_value - (float(starting_capital) + net)
    cash_holdings_ok = abs(cash_holdings_difference) < 0.01
    profit_reconciliation_ok = abs(profit_reconciliation_difference) < 0.01
    reconciliation_ok = cash_holdings_ok and profit_reconciliation_ok
    return {
        "trades": trade_df, "daily": daily_df, "open": open_df,
        "compounding": pd.DataFrame(comp_log), "etf_summary": etf_summary_df,
        "monthly_successful_trades": monthly_successful,
        "starting_capital": float(starting_capital), "protected_cash_reserve": cash_reserve, "trading_capital": trading_capital, "final_value": final_value,
        "total_return": total_return, "cagr": cagr, "realised_pnl": realised,
        "unrealised_pnl": unrealised, "net_pnl": net,
        "completed_trades": completed, "buy_executions": buys,
        "open_positions": len(open_rows), "open_invested": invested,
        "diagnostics": pd.DataFrame(diagnostics), "symbols_requested": len(tickers),
        "symbols_tested": len(frames), "data_start": min(x.index.min() for x in frames.values()),
        "data_end": max(x.index.max() for x in frames.values()),
        "accounting_reconciliation_ok": reconciliation_ok,
        "cash_holdings_reconciliation_ok": cash_holdings_ok,
        "profit_reconciliation_ok": profit_reconciliation_ok,
        "expected_final_value": float(starting_capital) + net,
        "profit_reconciliation_difference": profit_reconciliation_difference
    }


overview_tab, stocks_tab, etfs_tab, crypto_tab, etf_algo_tab = st.tabs(["Overview", "Stocks", "ETFs", "Crypto", "ETF Algo Trading"] )
with overview_tab:
    st.markdown("## 🚀 Indian Market – Early Rally Scanner")
    st.caption("V25 scans NSE EQ-listed stocks for early momentum before a large price extension, and separately lists confirmed rallies.")
    st.markdown("<div class='section-card'><b>Early detection preference:</b> 3–5% initial move · <b>Horizon:</b> Short term (1–4 weeks) + Medium term (1–3 months) · <b>Universe:</b> NSE EQ stocks · <b>Refresh:</b> 30-minute cache</div>", unsafe_allow_html=True)
    st.markdown("**Early Rally logic:** 100-point setup score using volume expansion, rising RSI, moving-average structure, NIFTY-relative strength, improving MACD, volatility contraction and proximity to a breakout. Early candidates must not already be extended (5-day gain no more than 5%, 20-day gain no more than 10%, and no confirmed 60-day breakout).")
    run_auto_scan = st.button("🔎 Scan all Indian stocks", type="primary", use_container_width=True, key="run_auto_india_rally_v25")
    if run_auto_scan:
        scan_all_indian_stocks.clear(); load_nse_equity_directory.clear()
        st.session_state["auto_rally_scan_requested_v25"] = True
    if st.session_state.get("auto_rally_scan_requested_v25", False):
        with st.spinner("Loading the NSE EQ list and scanning stocks in batches for early and confirmed rally signals..."):
            try:
                scan = scan_all_indian_stocks()
                early, confirmed = scan["early"], scan["confirmed"]
                a,b,c,d = st.columns(4)
                a.metric("NSE EQ stocks", f"{scan['total_symbols']:,}")
                b.metric("Stocks checked", f"{scan['scanned']:,}")
                c.metric("Early candidates", f"{len(early):,}")
                d.metric("Confirmed rallies", f"{len(confirmed):,}")
                st.caption(f"Source: {scan['source']} · NIFTY relative strength: {'available' if scan['benchmark_available'] else 'unavailable; score omits this component'} · Latest available daily data may be delayed.")
                early_cols = ["Company", "Symbol", "Last Close (₹)", "Early Rally Score", "Score Status", "1-Day Change (%)", "5-Day Change (%)", "20-Day Change (%)", "RSI (14)", "Volume vs 20-Day Avg", "NIFTY Relative Strength (20D, pp)"]
                confirmed_cols = ["Company", "Symbol", "Last Close (₹)", "Rally Signal", "Technical Trend", "1-Day Change (%)", "5-Day Change (%)", "20-Day Change (%)", "Volume vs 20-Day Avg", "Early Rally Score"]
                st.info("Scanner labels are technical screening signals only. Individual Stock Analysis also evaluates fundamentals and may therefore show a different Final Verdict. A confirmed rally now requires a 60-session breakout, 1.5× volume and bullish technical trend; a one-day spike alone is not enough.")
                early_tab, confirmed_tab = st.tabs([f"🌱 Early Rally Candidates ({len(early)})", f"🚀 Confirmed Rally ({len(confirmed)})"])
                with early_tab:
                    if not early.empty:
                        st.success("Potential early setups found. These are screening candidates, not confirmed future winners.")
                        st.dataframe(early[[c for c in early_cols if c in early.columns]], use_container_width=True, hide_index=True)
                        st.download_button("Download early candidates (CSV)", early.to_csv(index=False).encode("utf-8"), "indian_early_rally_candidates.csv", "text/csv", key="download_early_rally_v25")
                    else:
                        st.info("No stocks currently meet the early-setup rules. Do not lower thresholds automatically; check again after the next market session.")
                with confirmed_tab:
                    if not confirmed.empty:
                        st.warning("These stocks have stronger confirmation and may already have moved. They are separated from early candidates.")
                        st.dataframe(confirmed[[c for c in confirmed_cols if c in confirmed.columns]], use_container_width=True, hide_index=True)
                        st.download_button("Download confirmed rallies (CSV)", confirmed.to_csv(index=False).encode("utf-8"), "indian_confirmed_rallies.csv", "text/csv", key="download_confirmed_rally_v25")
                    else:
                        st.info("No confirmed 60-day breakout with bullish technical trend was found in the current scan. A one-day price spike alone is not treated as a confirmed rally.")
                if scan["errors"]:
                    st.warning(f"{len(scan['errors'])} data batch(es) could not be retrieved. Coverage may be incomplete because of Yahoo Finance rate limits or missing symbols.")
            except Exception as exc:
                st.error(f"Automatic Indian stock scan could not be completed: {exc}")
                st.info("NSE directory access or Yahoo Finance data may be temporarily unavailable. Please retry later.")
    else:
        st.markdown("<div class='section-card'><b>Ready to scan the Indian market</b><p>Press <b>Scan all Indian stocks</b> once. The scanner will separate pre-breakout early setups from confirmed rallies and show both short-term and medium-term momentum fields.</p></div>", unsafe_allow_html=True)
    st.caption("Methodology limits: This is a technical screening model, not a prediction or buy/sell recommendation. Early scores are heuristic and require historical backtesting before they can be interpreted as probabilities. Stock scanner currently uses NSE EQ listings; BSE-only listings are not included in the bulk scan. Delivery-volume data, verified FII/DII flows and complete sector-level money flow are not consistently available from the current provider and are not scored. Yahoo Finance can delay or omit symbols; inspect batch-error warnings.")

    st.markdown("---")
    st.markdown("## 🇮🇳 Indian ETF Early Momentum & Rally Scanner")
    st.caption("Separate ETF scanner for NSE-listed Indian ETFs. It uses ETF price/volume momentum; check the underlying index or asset before acting. Gold and Silver ETFs should not be compared directly with equity-index ETFs.")
    run_etf_scan = st.button("🔎 Scan all Indian ETFs", type="primary", use_container_width=True, key="run_auto_india_etf_rally_v27")
    if run_etf_scan:
        scan_all_indian_etfs.clear(); load_nse_etf_directory.clear()
        st.session_state["auto_etf_rally_scan_requested_v27"] = True
    if st.session_state.get("auto_etf_rally_scan_requested_v27", False):
        with st.spinner("NSE ETF directory loading; scanning available ETF price and volume history..."):
            try:
                etf_scan = scan_all_indian_etfs()
                eearly, econfirmed = etf_scan["early"], etf_scan["confirmed"]
                x1,x2,x3,x4 = st.columns(4)
                x1.metric("NSE ETFs", f"{etf_scan['total_symbols']:,}")
                x2.metric("ETFs checked", f"{etf_scan['scanned']:,}")
                x3.metric("Early candidates", f"{len(eearly):,}")
                x4.metric("Confirmed rallies", f"{len(econfirmed):,}")
                st.caption(f"Source: {etf_scan['source']} · Daily data may be delayed. Underlying-index confirmation is not automatically verified in this version.")
                et1, et2 = st.tabs([f"🌱 Early ETF Candidates ({len(eearly)})", f"🚀 Confirmed ETF Rally ({len(econfirmed)})"])
                show_cols = ["Company", "Symbol", "Last Close (₹)", "Early Rally Score", "Score Status", "1-Day Change (%)", "5-Day Change (%)", "20-Day Change (%)", "RSI (14)", "Volume vs 20-Day Avg", "Technical Trend"]
                with et1:
                    if not eearly.empty:
                        st.dataframe(eearly[[c for c in show_cols if c in eearly.columns]], use_container_width=True, hide_index=True)
                        st.download_button("Download early ETF candidates (CSV)", eearly.to_csv(index=False).encode("utf-8"), "indian_early_etf_candidates.csv", "text/csv", key="download_early_etf_v27")
                    else:
                        st.info("No Indian ETFs currently meet the early momentum rules.")
                with et2:
                    if not econfirmed.empty:
                        st.dataframe(econfirmed[[c for c in show_cols if c in econfirmed.columns]], use_container_width=True, hide_index=True)
                        st.download_button("Download confirmed ETF rallies (CSV)", econfirmed.to_csv(index=False).encode("utf-8"), "indian_confirmed_etf_rallies.csv", "text/csv", key="download_confirmed_etf_v27")
                    else:
                        st.info("No confirmed ETF breakouts found in the available data.")
                if etf_scan["errors"]:
                    st.warning(f"{len(etf_scan['errors'])} ETF data batch(es) could not be retrieved; coverage may be incomplete.")
            except Exception as exc:
                st.error(f"Indian ETF scan could not be completed: {exc}")
                st.info("NSE ETF directory or Yahoo Finance data may be temporarily unavailable. Please retry later.")
    else:
        st.markdown("<div class='section-card'><b>Ready to scan Indian ETFs</b><p>Scan the NSE ETF directory for pre-breakout early setups and confirmed technical breakouts.</p></div>", unsafe_allow_html=True)

with stocks_tab:
    st.markdown("## Stock research")
    st.caption("Indian NSE/BSE-listed companies only. US/global stocks are excluded from search and analysis.")
    selected_instrument = render_live_search(
        "Find a company or ticker", "Type an Indian company name or ticker: Reliance, BEL, TCS…",
        "stocks_v13", "stock")
    selected_symbol = selected_instrument["symbol"] if selected_instrument else ""
    if selected_instrument:
        st.caption(f'✓ Selected: {selected_instrument["name"]} · {selected_symbol}')
    go = st.button("Analyse stock  →", type="primary", use_container_width=True, key="analyse_stock_v13")
    if go and selected_symbol:
        st.session_state["last_analysed_stock_v13"] = selected_symbol
    active_symbol = st.session_state.get("last_analysed_stock_v13", "")
    if active_symbol and not selected_symbol:
        selected_symbol = active_symbol
    if selected_symbol:
        st.markdown("<div style='display:flex;gap:8px;flex-wrap:wrap;margin:10px 0 16px'><span style='background:#e5f4e8;color:#0b5544;border:1px solid #cce7d0;border-radius:30px;padding:6px 12px;font-size:12px;font-weight:700'>OVERVIEW</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>FUNDAMENTALS</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>TECHNICALS</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>RISK</span><span style='background:#fff;color:#60746a;border:1px solid #e4eae5;border-radius:30px;padding:6px 12px;font-size:12px'>NEWS</span></div>", unsafe_allow_html=True)

    if selected_symbol and (go or selected_symbol == active_symbol):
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
                verdict_class = "green" if d["color"] == "green" else "red" if d["color"] == "red" else "yellow"
                st.markdown(f'<div class="verdict-panel verdict-{verdict_class}"><div style="font-size:.76rem;letter-spacing:.08em;text-transform:uppercase;font-weight:850;opacity:.8">FINAL STOCK VERDICT</div><h2>{d["verdict"]}</h2><div style="font-size:.84rem;opacity:.85">Rule-based market screen only — not a personalised investment recommendation.</div></div>', unsafe_allow_html=True)
                a1,a2,a3,a4=st.columns(4)
                target_signal = fmt_num(d["upside"], True) if d["upside"] is not None else "Not supplied"
                target_note = "Analyst-consensus target from provider" if d["upside"] is not None else "No analyst target published by current data provider; no estimate invented"
                a1.markdown(f'<div class="signal-card"><div class="signal-title">ANALYST TARGET UPSIDE</div><div class="signal-value">{target_signal}</div><div class="signal-note">{target_note}</div></div>', unsafe_allow_html=True)
                a2.markdown(f'<div class="signal-card"><div class="signal-title">TECHNICAL MOMENTUM</div><div class="signal-value">{"Bullish" if d["macd_bull"] else "Bearish"}</div><div class="signal-note">MACD line vs signal line</div></div>', unsafe_allow_html=True)
                zone_text = f'{d["buy_low"]:,.2f} – {d["buy_high"]:,.2f}' if d["buy_low"] is not None and d["buy_high"] is not None else 'Not available'
                a3.markdown(f'<div class="signal-card"><div class="signal-title">INDICATIVE BUY ZONE</div><div class="signal-value">{zone_text}</div><div class="signal-note">Technical pullback reference, not a guaranteed entry</div></div>', unsafe_allow_html=True)
                if d["upside"] is None:
                    combined_signal, combined_note = "Incomplete", "Analyst target unavailable; use technical and fundamental data separately"
                elif d["upside"] > 0 and d["macd_bull"]:
                    combined_signal, combined_note = "Aligned positive", "Analyst target and MACD are both positive; not a guaranteed return"
                elif d["upside"] < 0 and not d["macd_bull"]:
                    combined_signal, combined_note = "Aligned negative", "Analyst target and MACD are both negative; downside risk is elevated"
                else:
                    combined_signal, combined_note = "Mixed / Caution", "Analyst target and MACD disagree; avoid treating bullish MACD alone as a buy signal"
                a4.markdown(f'<div class="signal-card"><div class="signal-title">COMBINED SIGNAL</div><div class="signal-value">{combined_signal}</div><div class="signal-note">{combined_note}</div></div>', unsafe_allow_html=True)
                st.caption("Score is an explainable weighted heuristic, not a trained AI model. It is not a probability of return. Missing provider fields are excluded and shown as unavailable.")
                if d["upside"] is not None and d["upside"] < 0 and d["macd_bull"]:
                    st.warning("Mixed signals: MACD momentum is bullish, but the analyst-consensus target is below the current price. Technical momentum may be improving while analysts still see limited value or downside. Treat this as Caution, not a standalone Buy signal.")
                elif d["upside"] is not None and d["upside"] > 0 and not d["macd_bull"]:
                    st.warning("Mixed signals: analyst-consensus target is above the current price, but MACD momentum is bearish. Potential upside is not a buy trigger; wait for technical confirmation.")
                elif d["upside"] is not None and d["upside"] > 0 and d["macd_bull"]:
                    st.info("Analyst-target upside and MACD currently point in the same positive direction; both remain estimates/signals, not guarantees.")
                elif d["upside"] is not None and d["upside"] < 0 and not d["macd_bull"]:
                    st.warning("Both analyst-target upside and MACD momentum are negative. This is a weak combined signal; review risk before making any decision.")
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
                    ("SMA 200", fmt_num(d["sma200"])), ("Current RSI (14)", fmt_num(d["rsi"])),
                    ("RSI Momentum", d["rsi_momentum"]),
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

                st.markdown("### 📰 Indian company announcements & market news")
                st.caption("India exchange links open official NSE/BSE announcement portals. Third-party headlines are clearly separated and are not treated as official disclosures.")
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

                st.markdown("**Official India company announcements / exchange disclosures**")
                st.write("Use the official NSE/BSE portals to search the company name or symbol. The app is configured for Indian-listed stocks only.")
                official_links = official_announcement_links(symbol)
                l1, l2 = st.columns(2)
                l1.markdown(f"[NSE announcements]({official_links['NSE corporate announcements']})")
                l2.markdown(f"[BSE announcements]({official_links['BSE corporate announcements']})")
                st.warning("Important: headline labels are a simple keyword screen, not verified sentiment or proof of impact. Always open the original source and check publication date, issuer identity, context and whether the disclosure is material. Third-party news may be inaccurate or duplicated.")

                st.markdown("### Scenario analysis")
                st.write("A defensible bear/base/bull target requires a forecast model and verified estimates. This first version shows analyst-consensus upside only when the provider supplies a target; it does not fabricate a target.")
                st.caption("ETF note: many equity-fund fundamentals (ROE, debt/equity, P/E) are not meaningful at fund level. ETF-specific holdings, expense ratio and tracking error are not yet included in this MVP.")
            except Exception as e:
                st.error(str(e))
                st.info("Try a valid Indian NSE/BSE symbol. Examples: RELIANCE, TCS, BEL, NIFTYBEES (no .NS needed). US stocks are not supported.")
    elif go:
        st.warning("Please enter a ticker symbol.")

with etfs_tab:
    st.markdown("## ETF & fund research")
    st.caption("Searches the full NSE ETF symbol directory (automatically refreshed every 6 hours), with live Yahoo Finance results as an additional source. If NSE is temporarily unavailable, the built-in fallback list remains available.")
    fund = render_live_search(
        "Find an ETF", "Search by ETF name, fund house, index or ticker: NIFTYBEES, BANKBEES, GOLDBEES, SBI, HDFC, ICICI…",
        "etfs_v13", "etf")
    if fund:
        fsym = fund["symbol"]
        st.caption(f'✓ Selected: {fund["name"]} · {fsym}')
        if st.button("Analyse ETF  →", type="primary", key="analyse_etf_v13"):
            with st.spinner("Loading fund data…"):
                try:
                    fd = analyse(fsym)
                    f1, f2, f3 = st.columns(3)
                    f1.metric("Latest price", fmt_num(fd["last"]))
                    f2.metric("1-year return", fmt_num(fd["ret1y"], True))
                    f3.metric("Annualised volatility", fmt_num(fd["vol"], True))
                    etf_verdict_class = "green" if fd["color"] == "green" else "red" if fd["color"] == "red" else "yellow"
                    st.markdown(f'<div class="verdict-panel verdict-{etf_verdict_class}"><div style="font-size:.76rem;letter-spacing:.08em;text-transform:uppercase;font-weight:850;opacity:.8">FINAL ETF VERDICT</div><h2>{fd["verdict"]}</h2><div style="font-size:.84rem;opacity:.85">Technical and available fund-data screening only. Review benchmark, holdings, liquidity and costs before making a decision.</div></div>', unsafe_allow_html=True)
                    # Display ranges in a full-width section to prevent Streamlit metric truncation.
                    buy_low, buy_high = fd.get("buy_low"), fd.get("buy_high")
                    valid_buy_range = (buy_low is not None and buy_high is not None and np.isfinite(buy_low) and np.isfinite(buy_high) and 0 < buy_low <= buy_high)
                    if fd.get("resistance") is not None:
                        atr = fd.get("atr14")
                        sell_low = fd["resistance"]
                        sell_high = sell_low + (0.5 * atr if atr is not None and np.isfinite(atr) else 0)
                        sell_text = f'{sell_low:,.2f} – {sell_high:,.2f}'
                    else:
                        sell_text = "Not enough data"
                    buy_text = f'{buy_low:,.2f} – {buy_high:,.2f}' if valid_buy_range else "Not enough data"
                    br1, br2 = st.columns(2)
                    br1.markdown(f'<div class="section-card"><div class="data-label">ETF BUY RANGE</div><div class="data-value" style="font-size:1.35rem;white-space:normal;overflow-wrap:anywhere">{buy_text}</div></div>', unsafe_allow_html=True)
                    br2.markdown(f'<div class="section-card"><div class="data-label">ETF SELL RANGE</div><div class="data-value" style="font-size:1.35rem;white-space:normal;overflow-wrap:anywhere">{sell_text}</div></div>', unsafe_allow_html=True)
                    fi = fd["info"]
                    st.caption("Ranges are technical reference zones based on moving averages, ATR and recent resistance—not guaranteed execution prices or investment advice.")
                    st.markdown("### Fund profile")
                    metric_row([
                        ("Fund family", fi.get("fundFamily")),
                        ("Category", fi.get("category")),
                        ("Total net assets", fmt_num(safe_num(fi.get("totalAssets")))),
                        ("Expense ratio", fmt_num(safe_num(fi.get("annualReportExpenseRatio")), True)),
                        ("Yield", fmt_num(safe_num(fi.get("yield")), True)),
                        ("Current RSI (14)", fmt_num(fd["rsi"])),
                        ("RSI Momentum", fd["rsi_momentum"]),
                        ("Beta (3Y)", fmt_num(safe_num(fi.get("beta3Year")))),
                        ("Holdings count", fi.get("holdingsCount")),
                    ])
                    st.markdown("### Price and volume history")
                    st.line_chart(fd["hist"]["Close"], height=260)
                    if "Volume" in fd["hist"].columns:
                        st.bar_chart(fd["hist"]["Volume"], height=180)
                    st.markdown("### ETF due-diligence checklist")
                    st.markdown("- Expense ratio and tracking difference\n- Liquidity, bid–ask spread and average traded value\n- Index methodology and concentration\n- Top holdings, sector and country exposure\n- Replication method, securities lending and fund size")
                    st.caption("Tracking error and full holdings are not consistently supplied by Yahoo Finance. Confirm these from the issuer factsheet.")
                except Exception as ex:
                    st.error(f"ETF data could not be loaded: {ex}")
    else:
        st.markdown("<div class='section-card'><b>Indian ETF directory</b><p>Search by ticker, fund house or index. Includes broad-market, bank, IT, pharma, auto, PSU, gold, silver, international and factor ETFs. Newly listed or thinly indexed ETFs may not appear until the data provider indexes them.</p></div>", unsafe_allow_html=True)

with etf_algo_tab:
    st.markdown("## 🤖 ETF Algo Trading — Historical Backtesting")
    st.caption("Phase 1: historical simulation only. No broker connection, no live orders and no automatic trading.")
    st.warning("Historical simulation only. Underlying-index confirmation, brokerage/taxes and MAPS integration are not included. Unused funded budgets and net realised profit/loss are redistributed monthly; starting budget amounts are never re-created, so no new capital is added.")
    eligible_options = [(name, symbol) for name, symbol in INDIAN_ETF_DIRECTORY
                        if symbol not in {"LIQUIDBEES.NS"}]
    symbol_to_name = {symbol: name for name, symbol in eligible_options}
    selected_symbols = st.multiselect(
        "Choose ETFs to test (NSE-listed only)",
        options=list(symbol_to_name.keys()),
        default=[x for x in ["NIFTYBEES.NS", "BANKBEES.NS", "ITBEES.NS", "JUNIORBEES.NS", "SBINIFTY50.NS"] if x in symbol_to_name],
        format_func=lambda x: f"{symbol_to_name.get(x, x)} ({x.replace('.NS','')})",
        max_selections=40,
        help="Select only ETFs you may later approve for the live strategy. Liquid ETFs are excluded from this initial selector."
    )
    strategy_mode = "Strict (2 of 2)"
    st.info(
        "Active Buy Strategy: Both technical conditions must pass (2 of 2): "
        "RSI >35 and MACD line above Signal Line. "
        "Mandatory liquidity filter: daily traded volume >20,000 units. "
        "ETF >20DMA and NIFTYBEES >20DMA conditions have been removed."
    )
    date_col1, date_col2, capital_col = st.columns(3)
    with date_col1:
        bt_start = st.date_input("Backtest start date", value=datetime(2023, 1, 1).date(), key="etf_bt_start")
    with date_col2:
        bt_end = st.date_input("Backtest end date", value=datetime.now().date(), key="etf_bt_end")
    with capital_col:
        bt_capital = st.number_input("Starting capital (₹)", min_value=10000, max_value=10000000,
                                     value=500000, step=10000, key="etf_bt_capital")
    amount_col1, amount_col2 = st.columns(2)
    with amount_col1:
        initial_trade_amount = st.number_input("Initial trade amount per ETF (₹)", min_value=100, max_value=1000000, value=5000, step=500, key="etf_initial_trade_amount")
    with amount_col2:
        buy_on_dip_total = st.number_input("Buy amount per dip level (₹)", min_value=100, max_value=1000000, value=1000, step=100, key="etf_buy_on_dip_total")
    st.caption(f"₹1,00,000 is permanently protected as cash reserve. Only ₹{bt_capital-100000:,.0f} is available for trading. Initial budget starts at ₹{initial_trade_amount:,.0f} per ETF; each of 5 dip levels starts at ₹{buy_on_dip_total:,.0f}. Unused budgets and realised profit are compounded monthly 50/50 across all approved ETFs. Buy orders require at least the starting tranche amount. No new capital is added.")
    st.markdown("**NSE official EOD data for cross-check**")
    nse_uploads = st.file_uploader("Upload NSE official bhavcopy CSV or ZIP files covering the backtest period", type=["csv", "zip"], accept_multiple_files=True, key="etf_nse_bhavcopy_upload")
    st.caption("NSE is the reference close. Yahoo Finance close is cross-checked against NSE; a missing NSE row or difference above 0.5% rejects that ETF/date. Use only NSE files you are authorised to access. The app does not scrape NSE or bypass subscription/access controls.")
    st.markdown("**Backtest rules**")
    st.markdown(f"- Initial buy ₹{initial_trade_amount:,.0f} per ETF; max 40 selected ETFs.\n- Buy on dip ₹{buy_on_dip_total:,.0f} per level after each 5% fall from previous buy; maximum 5 dips (₹{buy_on_dip_total*5:,.0f} initial dip reserve per ETF).\n- Entry: RSI >35 AND MACD bullish AND daily volume >20,000.\n- Exit: 3% or higher over weighted average cost. Only one ETF may be sold per trading day; highest profit percentage gets priority.\n- ₹1,00,000 is permanently protected; initial and five dip-buy budgets are funded once from the remaining trading capital. At each month-end, unused initial budget + unused dip budget + net realised profit/loss are swept into one pool and redistributed equally across all selected ETFs: 50% principal and 50% dip reserve (split across five levels). Original base budgets are NOT re-created. No new capital is added.\n- Signal after day D close; buys execute at the next available trading day close. Sell at the day’s close once the 3% target is met. No brokerage, taxes or slippage modelled.")
    if st.button("▶ Run Historical Backtest", type="primary", use_container_width=True, key="run_etf_algo_backtest"):
        if bt_start >= bt_end:
            st.error("Start date must be earlier than end date.")
        elif not selected_symbols:
            st.error("Please select at least one ETF.")
        else:
            with st.spinner("Loading NSE EOD files, cross-checking Yahoo prices and simulating the strategy..."):
                try:
                    nse_records, nse_parse_errors = parse_uploaded_nse_bhavcopies(nse_uploads)
                    if nse_parse_errors:
                        st.warning("NSE file warnings: " + " | ".join(nse_parse_errors[:5]))
                    result = run_etf_algo_backtest(tuple(selected_symbols), bt_start.isoformat(), bt_end.isoformat(), bt_capital, strategy_mode, initial_trade_amount, buy_on_dip_total, nse_records)
                    st.session_state["etf_algo_backtest_result"] = result
                except Exception as exc:
                    st.session_state["etf_algo_backtest_result"] = {"error": str(exc)}
    result = st.session_state.get("etf_algo_backtest_result")
    if result:
        if result.get("error"):
            st.error(result["error"])
            if isinstance(result.get("diagnostics"), pd.DataFrame) and not result["diagnostics"].empty:
                st.markdown("### Data / signal diagnostics")
                st.dataframe(result["diagnostics"], use_container_width=True, hide_index=True)
        else:
            st.caption(f"Daily backtest · {pd.Timestamp(result['data_start']).date()} to {pd.Timestamp(result['data_end']).date()} · ETFs tested: {result['symbols_tested']}")
            c1,c2,c3,c4=st.columns(4)
            c1.metric("Completed trades", f"{result['completed_trades']:,}")
            c2.metric("Total BUY executions", f"{result['buy_executions']:,}")
            c3.metric("Running trades", f"{result['open_positions']:,}")
            c4.metric("Capital in open trades", f"₹{result['open_invested']:,.0f}")
            c5,c6,c7,c8=st.columns(4)
            c5.metric("Earned beyond principal", f"₹{result['net_pnl']:,.0f}")
            c6.metric("Final portfolio value", f"₹{result['final_value']:,.0f}")
            c7.metric("Total return", f"{result['total_return']*100:.2f}%")
            c8.metric("Annualised return (CAGR)", f"{result['cagr']*100:.2f}%")
            st.caption(f"Realised P&L: ₹{result['realised_pnl']:,.2f} · Open-position P&L: ₹{result['unrealised_pnl']:,.2f} · Starting capital: ₹{result['starting_capital']:,.2f}")
            if not result['daily'].empty:
                st.line_chart(result['daily'].set_index('Date')[['Portfolio Value (₹)']], height=220)
            if not result['open'].empty:
                st.markdown("### Running trades")
                st.dataframe(result['open'].style.format({"Units":"{:.4f}","Invested (₹)":"₹{:,.2f}","Market value (₹)":"₹{:,.2f}","Unrealised P&L (₹)":"₹{:,.2f}"}),use_container_width=True,hide_index=True)
            if not result.get("monthly_successful_trades", pd.DataFrame()).empty:
                st.markdown("### Monthly Successful Trades")
                st.dataframe(result["monthly_successful_trades"], use_container_width=True, hide_index=True)
            if not result['compounding'].empty:
                st.markdown("### Monthly compounding")
                st.dataframe(result['compounding'].style.format({c:"₹{:,.2f}" for c in result['compounding'].columns if c != 'Month'}),use_container_width=True,hide_index=True)
            if not result['trades'].empty:
                st.download_button("Download trade history CSV",result['trades'].to_csv(index=False).encode('utf-8'),"etf_trade_history.csv","text/csv")
            if not result.get("etf_summary", pd.DataFrame()).empty:
                st.markdown("### ETF-wise performance — complete backtest")
                st.dataframe(
                    result["etf_summary"].style.format({
                        "Realised Profit (₹)": "₹{:,.2f}",
                        "Unrealised P&L (₹)": "₹{:,.2f}",
                        "Total P&L (₹)": "₹{:,.2f}",
                        "CAGR / Annualised XIRR (%)": "{:.2f}%"
                    }, na_rep="N/A"),
                    use_container_width=True, hide_index=True
                )
            if result.get("accounting_reconciliation_ok"):
                st.caption(f"Accounting checks passed: cash + open holdings = final value; starting capital + net P&L = final value (₹{result['expected_final_value']:,.2f}).")
            else:
                st.error("Accounting reconciliation failed. Please do not rely on this backtest result.")
            st.caption("Signals are formed after the previous session close; entries execute at the next available session close. Exits use the current session close. One full ETF sale maximum per trading day; highest eligible return gets priority. ETF-wise annualised return is money-weighted (XIRR-style) using dated buys, sells and end-date market value. Brokerage, taxes, spread and slippage are not modelled.")

    else:
        st.info("Choose ETFs and a historical date range, then run the backtest. The system will only simulate trades; it will not place real orders.")

with crypto_tab:
    st.markdown("## Crypto research")
    st.caption("Search major cryptocurrencies by name or ticker. Crypto symbols are resolved to Yahoo Finance pairs.")
    coin = render_live_search(
        "Find a cryptocurrency", "Type Bitcoin, BTC, Ethereum, ETH, Solana, SOL…",
        "crypto_v13", "crypto")
    if coin:
        csym = coin["symbol"]
        st.caption(f'✓ Selected: {coin["name"]} · {csym} · Prices displayed in INR (₹)')
        if st.button("Analyse crypto  →", type="primary", key="analyse_crypto_v13"):
            with st.spinner(f"Loading {coin['name']} market data…"):
                try:
                    cd = analyse_crypto_inr(csym)
                    a,b,d,e = st.columns(4)
                    a.metric("Latest price (INR)", f'₹{fmt_num(cd["last"])}')
                    b.metric("1-year return", fmt_num(cd["ret1y"], True))
                    d.metric("Annualised volatility", fmt_num(cd["vol"], True))
                    e.metric("Technical score", f'{cd["score"]}/100' if cd["score"] is not None else "N/A")
                    st.markdown(f"### {coin['name']} · INR (₹)")
                    st.markdown(f'<div class="verdict"><div class="data-label">CRYPTO SCREEN</div><h2>{cd["verdict"]}</h2><div>Rule-based historical price and momentum screen. Not a forecast.</div></div>', unsafe_allow_html=True)
                    st.markdown("### Price history")
                    st.line_chart(cd["hist"]["Close"], height=280)
                    st.markdown("### Technical indicators")
                    metric_row([
                        ("Current RSI (14)", fmt_num(cd["rsi"])),
                        ("RSI Momentum", cd["rsi_momentum"]),
                        ("SMA 20 (₹)", f'₹{fmt_num(cd["sma20"])}' if cd["sma20"] is not None else "N/A"),
                        ("SMA 50 (₹)", f'₹{fmt_num(cd["sma50"])}' if cd["sma50"] is not None else "N/A"),
                        ("SMA 200 (₹)", f'₹{fmt_num(cd["sma200"])}' if cd["sma200"] is not None else "N/A"),
                        ("MACD trend", "Bullish" if cd["macd_bull"] else "Bearish"),
                        ("52-week high (₹)", f'₹{fmt_num(cd["high52"])}' if cd["high52"] is not None else "N/A"),
                        ("52-week low (₹)", f'₹{fmt_num(cd["low52"])}' if cd["low52"] is not None else "N/A"),
                    ])
                    st.markdown("### Risk factors")
                    for risk in cd["downside_reasons"]:
                        if risk and str(risk).strip().lower() not in {"none", "nan", "null"}:
                            st.warning(str(risk))
                    st.caption("Crypto prices and price-history chart are shown in INR (₹), using Yahoo Finance INR pairs where available. Historical returns and volatility are percentages and are currency-independent. Data may be delayed; this analysis does not include on-chain, tokenomics, custody or exchange-solvency analysis.")
                except Exception as ex:
                    st.error(f"Crypto data could not be loaded: {ex}")
    else:
        st.markdown("<div class='section-card'><b>Popular crypto assets</b><p>Bitcoin · Ethereum · Solana · XRP · BNB · Dogecoin · Cardano · Avalanche</p></div>", unsafe_allow_html=True)

st.divider()
st.caption("For research and education only. Not financial advice. Market data is sourced from Yahoo Finance via yfinance and may be delayed, incomplete, revised or unavailable. Never trade solely on a screening score.")
