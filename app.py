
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
    st.caption("ETF backtest uses Yahoo Finance historical OHLCV data. NSE-listed ETF universe is retained; no NSE EOD upload is required.")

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
    ("DIVOPPBEES", "DIVOPPBEES.NS"),
    ("ITBEES", "ITBEES.NS"),
    ("EVINDIA", "EVINDIA.NS"),
    ("TATAGOLD", "TATAGOLD.NS"),
    ("ALPHA", "ALPHA.NS"),
    ("ALPL30IETF", "ALPL30IETF.NS"),
    ("NV20IETF", "NV20IETF.NS"),
    ("OILIETF", "OILIETF.NS"),
    ("FMCGIETF", "FMCGIETF.NS"),
    ("ABSLPSE", "ABSLPSE.NS"),
    ("MON100", "MON100.NS"),
    ("CPSEETF", "CPSEETF.NS"),
    ("NEXT50IETF", "NEXT50IETF.NS"),
    ("CONSUMBEES", "CONSUMBEES.NS"),
    ("METALIETF", "METALIETF.NS"),
    ("ICICIB22", "ICICIB22.NS"),
    ("MODEFENCE", "MODEFENCE.NS"),
    ("MOCAPITAL", "MOCAPITAL.NS"),
    ("MAKEINDIA", "MAKEINDIA.NS"),
    ("MOSMALL250", "MOSMALL250.NS"),
    ("MULTICAP", "MULTICAP.NS"),
    ("PHARMABEES", "PHARMABEES.NS"),
    ("MIDCAPETF", "MIDCAPETF.NS"),
    ("INFRAIETF", "INFRAIETF.NS"),
    ("MAFANG", "MAFANG.NS"),
    ("BSLNIFTY", "BSLNIFTY.NS"),
    ("NIFTYBEES", "NIFTYBEES.NS"),
    ("HDFCNIFBAN", "HDFCNIFBAN.NS"),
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
    """Cached India-only lookup. Keeps the selected instrument payload intact."""
    ql = (q or "").casefold().strip()
    if len(ql) < 2:
        return []
    found = []
    if asset_type == "etf":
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
        # Search the complete NSE EQ directory first; use curated aliases if NSE is down.
        try:
            equity_rows = load_nse_equity_directory()
        except Exception:
            equity_rows = INDIAN_EQUITY_DIRECTORY
            equity_rows = [(name, base + ".NS") for name, base in equity_rows]
        for name, symbol in equity_rows:
            base = symbol.rsplit(".", 1)[0]
            if ql in name.casefold() or ql in base.casefold() or ql in symbol.casefold():
                found.append({"label": f"{name} · {symbol} · Indian Equity", "symbol": symbol,
                              "name": name, "exchange": "NSI", "quote_type": "EQUITY"})

    # Add Yahoo live matches as a secondary source; never allow non-Indian stocks/ETFs.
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
            is_etf = qt in {"ETF", "MUTUALFUND"} or (symbol.upper().endswith((".NS", ".BO")) and any(
                term in str(name).casefold() for term in ("etf", "fund", "bees")))
            if not is_etf or not symbol.upper().endswith((".NS", ".BO")):
                continue
        elif asset_type == "crypto":
            if not (qt in {"CRYPTOCURRENCY", "CRYPTO"} or symbol.upper().endswith(("-USD", "-USDT", "-BTC"))):
                continue
        elif not symbol.upper().endswith((".NS", ".BO")):
            continue
        if any(x["symbol"].casefold() == symbol.casefold() for x in found):
            continue
        found.append({"label": f"{name} · {symbol} · {qt or asset_type.upper()}", "symbol": symbol,
                      "name": str(name), "exchange": exch, "quote_type": qt or asset_type.upper()})

    if asset_type in {"stock", "etf"}:
        found.sort(key=lambda x: (
            0 if x["symbol"].upper().endswith((".NS", ".BO")) else 1,
            0 if x["name"].casefold().startswith(ql) or x["symbol"].casefold().startswith(ql) else 1,
            x["name"].casefold()))
    else:
        found.sort(key=lambda x: x["name"].casefold())
    return found[:100 if asset_type == "etf" else 30]


def search_instruments(query, market_choice, asset_type="stock"):
    return _lookup_instruments_cached(query, market_choice, asset_type)


def render_live_search(label, placeholder, key, asset_type="stock"):
    """True type-ahead search: suggestions refresh while the user types."""
    if not LIVE_SEARCHBOX_AVAILABLE:
        st.error(
            "Live AutoComplete component is not installed in this app environment. "
            "Install it with: pip install streamlit-searchbox==0.1.24, then restart the app. "
            "The Enter-dependent fallback has been disabled so it cannot masquerade as live search."
        )
        return None

    def _suggest(searchterm: str):
        term = (searchterm or "").strip()
        if len(term) < 2:
            return []
        try:
            matches = _lookup_instruments_cached(term, market, asset_type)
            option_map = {item["label"]: item for item in matches}
            st.session_state[f"{key}_search_result_map"] = option_map
            # Component expects (display label, returned value) pairs.
            return [(item["label"], item) for item in matches]
        except Exception as exc:
            st.session_state[f"{key}_search_error"] = str(exc)
            return []

    try:
        selected = st_searchbox(
            search_function=_suggest,
            key=f"{key}_live_search",
            label=label,
            placeholder=placeholder,
            clear_on_submit=False,
            debounce=180,
            rerun_on_update=True,
            edit_after_submit="option",
            default=None,
        )
    except Exception as exc:
        st.error(f"Live AutoComplete failed: {type(exc).__name__}: {exc}")
        return None

    if isinstance(selected, dict) and selected.get("symbol"):
        return selected
    if isinstance(selected, (tuple, list)) and len(selected) >= 2:
        for candidate in selected:
            if isinstance(candidate, dict) and candidate.get("symbol"):
                return candidate
    if isinstance(selected, str) and selected.strip():
        option_map = st.session_state.get(f"{key}_search_result_map", {})
        exact = option_map.get(selected)
        if exact:
            return exact
        token = selected.strip().upper()
        return next((item for item in option_map.values()
                     if item.get("symbol", "").upper() == token), None)
    return None


def dma_distance_cards(data, currency="₹"):
    """Render 20/50/100/200 DMA distance in amount and percentage."""
    cards = []
    for period in (20, 50, 100, 200):
        item = data.get("dma_levels", {}).get(period, {})
        dma = item.get("value")
        amount = item.get("amount")
        pct = item.get("pct")
        if dma is None or amount is None or pct is None:
            main = "N/A"
            note = "Insufficient price history"
        elif amount > 0:
            main = f"Down {pct:.2f}%"
            note = f"{currency}{amount:,.2f} below {period} DMA ({currency}{dma:,.2f})"
        elif amount < 0:
            main = f"Above {abs(pct):.2f}%"
            note = f"{currency}{abs(amount):,.2f} above {period} DMA ({currency}{dma:,.2f})"
        else:
            main = "At DMA"
            note = f"Current price equals {period} DMA ({currency}{dma:,.2f})"
        cards.append(
            f'<div class="signal-card"><div class="signal-title">{period} DMA DISTANCE</div>'
            f'<div class="signal-value">{main}</div><div class="signal-note">{note}</div></div>'
        )
    st.markdown('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin:10px 0 16px">'
                + ''.join(cards) + '</div>', unsafe_allow_html=True)


def analyse(symbol):
    t = yf.Ticker(symbol)
    is_crypto = str(symbol).upper().endswith(("-INR", "-USD"))
    days = 365 if is_crypto else 252  # trading days in one year
    # Pull full available listing history so the all-time-high drawdown is not
    # mistakenly presented as a 2-year or 52-week drawdown.
    hist = t.history(period="max", interval="1d", auto_adjust=False)
    info = {}
    try: info = t.get_info()
    except Exception: pass
    if hist is None or hist.empty:
        raise ValueError("Price history unavailable. Check the ticker and market suffix (e.g. RELIANCE.NS, TCS.NS).")
    close = hist["Close"].dropna()
    last = safe_num(close.iloc[-1])
    prev = safe_num(close.iloc[-2]) if len(close)>1 else None
    ath_series = hist["High"].dropna() if "High" in hist.columns else close
    all_time_high = safe_num(ath_series.max())
    down_from_ath_pct = ((all_time_high - last) / all_time_high * 100.0
                         if all_time_high is not None and all_time_high > 0 and last is not None
                         else None)
    ath_date = ath_series.idxmax() if not ath_series.empty else None
    chg = (last/prev-1) if last and prev else None
    sma20 = safe_num(close.tail(20).mean()) if len(close)>=20 else None
    sma50 = safe_num(close.tail(50).mean()) if len(close)>=50 else None
    sma100 = safe_num(close.tail(100).mean()) if len(close)>=100 else None
    sma200 = safe_num(close.tail(200).mean()) if len(close)>=200 else None
    # Distance from each Daily Moving Average (DMA): positive means price is
    # below the DMA; negative means price is trading above it.
    dma_levels = {}
    for dma_period, dma_value in ((20, sma20), (50, sma50), (100, sma100), (200, sma200)):
        dma_levels[dma_period] = {
            "value": dma_value,
            "amount": (dma_value - last) if dma_value is not None and last is not None else None,
            "pct": ((dma_value - last) / dma_value * 100.0)
                   if dma_value is not None and dma_value > 0 and last is not None else None,
        }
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
    # Analyst target retrieval with version-tolerant Yahoo/yfinance fallbacks.
    target = safe_num(info.get("targetMeanPrice"))
    target_source = "Yahoo consensus target" if target is not None else None
    analyst_count = safe_num(info.get("numberOfAnalystOpinions"))
    target_status = "Yahoo consensus target available" if target is not None else "Consensus target missing; checking analyst tables"

    def _dict_number(payload, names):
        if not isinstance(payload, dict):
            return None
        for name in names:
            value = safe_num(payload.get(name))
            if value is not None and value > 0:
                return value
        lowered = {str(k).lower(): v for k, v in payload.items()}
        for name in names:
            value = safe_num(lowered.get(name.lower()))
            if value is not None and value > 0:
                return value
        return None

    if target is None and not is_crypto:
        try:
            target_data = t.get_analyst_price_targets()
            target = _dict_number(target_data, ("mean", "median", "high"))
            if target is not None:
                target_source = "Yahoo analyst price-target consensus"
                analyst_count = _dict_number(target_data, ("numberOfAnalysts", "number_of_analysts")) or analyst_count
                target_status = "Consensus target retrieved"
        except Exception as exc:
            target_status = f"Consensus endpoint unavailable: {type(exc).__name__}"

    if target is None and not is_crypto:
        try:
            top_df = t.get_top_analysts()
            if top_df is None or not isinstance(top_df, pd.DataFrame) or top_df.empty:
                top_df = t.top_analysts
            if isinstance(top_df, pd.DataFrame) and not top_df.empty:
                colmap = {str(c).strip().lower().replace("_", " "): c for c in top_df.columns}
                target_col = colmap.get("price target") or colmap.get("pricetarget")
                if target_col is not None:
                    values = pd.to_numeric(top_df[target_col], errors="coerce")
                    values = values[values > 0]
                    if not values.empty:
                        target = safe_num(values.mean())
                        analyst_count = int(values.count())
                        target_source = "Average of current Yahoo Top Analyst targets"
                        target_status = f"Top Analyst targets retrieved ({analyst_count} firms)"
        except Exception as exc:
            target_status = f"Top Analysts endpoint unavailable: {type(exc).__name__}"

    # Last Yahoo fallback: recent analyst actions that include an explicit target.
    if target is None and not is_crypto:
        try:
            actions = t.get_upgrades_downgrades()
            if isinstance(actions, pd.DataFrame) and not actions.empty:
                colmap = {str(c).strip().lower().replace("_", " "): c for c in actions.columns}
                target_col = next((colmap[k] for k in ("current price target", "pricetarget", "price target") if k in colmap), None)
                if target_col is not None:
                    vals = pd.to_numeric(actions[target_col], errors="coerce").dropna()
                    vals = vals[vals > 0]
                    if "GradeDate" in actions.columns:
                        dates = pd.to_datetime(actions["GradeDate"], errors="coerce")
                        recent = dates >= (pd.Timestamp.now(tz="UTC").tz_localize(None) - pd.Timedelta(days=365))
                        vals = vals[recent.reindex(vals.index, fill_value=False)]
                    if not vals.empty:
                        target = safe_num(vals.mean())
                        analyst_count = int(vals.count())
                        target_source = "Average of recent Yahoo analyst action targets (last 12 months)"
                        target_status = f"Recent analyst action targets retrieved ({analyst_count} records)"
        except Exception as exc:
            target_status = f"Analyst action endpoint unavailable: {type(exc).__name__}"

    if target is None:
        target_status = target_status or "No analyst target data returned by Yahoo Finance"
    upside = (target/last-1) if target is not None and target > 0 and last and last > 0 else None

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
    out = 100 - (100 / (1 + rs))
    out.loc[(loss == 0) & (gain > 0)] = 100.0
    out.loc[(loss == 0) & (gain == 0)] = 50.0
    return out


def _maps_delivery_charges(turnover, side, brokerage_per_order=10.0, include_dp_on_sell=True):
    """Estimate current MAPS NSE equity-delivery charges for one executed order.

    Rates follow the MAPS public pricing page as checked 28-Dec-2026. This is an
    estimate: actual contract notes, ETF-specific levies and rate changes prevail.
    """
    value = max(float(turnover), 0.0)
    brokerage = min(float(brokerage_per_order), value) if value else 0.0
    exchange = value * 0.0000307  # NSE equity delivery 0.00307%
    sebi = value * (10.0 / 10_000_000.0)
    if side == "BUY":
        stt = value * 0.001       # delivery: 0.1% buy side
        stamp = value * 0.00015   # 0.015% buy side
        dp = 0.0
    else:
        stt = value * 0.001       # delivery: 0.1% sell side
        stamp = 0.0
        dp = 18.0 if include_dp_on_sell else 0.0
    gst = 0.18 * (brokerage + exchange + sebi + dp)
    total = brokerage + exchange + sebi + stt + stamp + gst + dp
    return {"Brokerage (₹)": brokerage, "STT (₹)": stt,
            "Exchange Charges (₹)": exchange, "SEBI Charges (₹)": sebi,
            "Stamp Duty (₹)": stamp, "GST (₹)": gst,
            "DP Charges (₹)": dp, "Total Charges (₹)": total}


def _calculate_xirr(cashflows):
    """Return a unique annualised XIRR; ambiguous multiple-root cases return None."""
    flows = [(pd.Timestamp(d), float(v)) for d, v in cashflows
             if pd.notna(d) and np.isfinite(float(v))]
    if not flows or not any(v < 0 for _, v in flows) or not any(v > 0 for _, v in flows):
        return None
    # Aggregate same-day cash flows before solving.
    grouped = {}
    for d, v in flows:
        key = d.normalize()
        grouped[key] = grouped.get(key, 0.0) + v
    flows = sorted((d, v) for d, v in grouped.items() if abs(v) > 1e-10)
    if not flows or not any(v < 0 for _, v in flows) or not any(v > 0 for _, v in flows):
        return None
    origin = flows[0][0]
    years = np.array([(d - origin).total_seconds() / 86400.0 / 365.25 for d, _ in flows], dtype=float)
    values = np.array([v for _, v in flows], dtype=float)

    # Solve in x=ln(1+r), which guarantees r > -100% and improves numerical stability.
    def npv_x(x):
        exponents = -x * years
        exponents = np.clip(exponents, -700, 700)
        return float(np.sum(values * np.exp(exponents)))

    grid = np.linspace(np.log(0.0001), np.log(1001.0), 4001)
    vals = [npv_x(float(x)) for x in grid]
    brackets = []
    for i in range(len(grid) - 1):
        if vals[i] == 0:
            brackets.append((grid[i], grid[i]))
        elif vals[i] * vals[i + 1] < 0:
            brackets.append((grid[i], grid[i + 1]))
    roots = []
    for lo, hi in brackets:
        if lo == hi:
            root = lo
        else:
            f_lo = npv_x(lo)
            for _ in range(120):
                mid = (lo + hi) / 2.0
                f_mid = npv_x(mid)
                if abs(f_mid) < 1e-7 or (hi - lo) < 1e-12:
                    break
                if f_lo * f_mid <= 0:
                    hi = mid
                else:
                    lo, f_lo = mid, f_mid
            root = (lo + hi) / 2.0
        rate = float(np.expm1(root) * 100.0)
        if not any(abs(rate - old) < 1e-5 for old in roots):
            roots.append(rate)
    # With multiple sign changes, XIRR may have multiple valid roots. Do not show
    # an arbitrary one as if it were definitive.
    return roots[0] if len(roots) == 1 else None


@st.cache_data(ttl=1800, show_spinner=False)
def run_etf_algo_backtest(symbols, start_date, end_date, starting_capital=500000,
                          strategy_mode="Strict (2 of 2)", initial_trade_amount=5000,
                          buy_on_dip_total=1000):
    """Trade-wise, ETF-isolated compounding simulation using Yahoo Finance OHLCV.

    No loss exits. Normal exit: exit as soon as net return after estimated charges
    reaches >=2.75%; no MACD confirmation is required. A position held net-negative
    for >6 calendar months gets a priority exit at >=1.75% net return. Estimated MAPS
    NSE delivery charges are included.
    """
    if not symbols:
        return {"error": "Select at least one ETF."}
    tickers = list(dict.fromkeys(str(x) for x in symbols))
    if len(tickers) > 40:
        return {"error": "Maximum 40 ETFs can be selected."}
    cash_reserve = 100000.0
    trading_capital = float(starting_capital) - cash_reserve
    if trading_capital <= 0:
        return {"error": "Starting capital must exceed the protected ₹1,00,000 cash reserve."}
    raw = yf.download(tickers=tickers, start=start_date, end=end_date, auto_adjust=False,
                      group_by="ticker", progress=False, threads=True, timeout=25)
    if raw is None or raw.empty:
        return {"error": "Yahoo Finance historical data was unavailable for the selected ETFs."}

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
                    diagnostics.append({"ETF": ticker, "Status": "No Yahoo Finance symbol data"})
                    continue
            else:
                if len(tickers) != 1:
                    continue
                hist = raw.copy()
            hist.columns = [str(c).title() for c in hist.columns]
            if not {"Close", "Volume"}.issubset(hist.columns):
                continue
            hist = hist.dropna(subset=["Close", "Volume"]).copy()
            if len(hist) < 220:
                diagnostics.append({"ETF": ticker, "Rows": len(hist), "Status": "Insufficient history for 200 DMA / indicators"})
                continue
            close = hist["Close"].astype(float)
            hist["RSI"] = _etf_rsi(close, 14)
            hist["SMA20"] = close.rolling(20).mean()
            hist["AVG_VOL20"] = hist["Volume"].rolling(20).mean()
            prev_close = close.shift(1)
            prev_sma20 = hist["SMA20"].shift(1)
            volume_ok = hist["AVG_VOL20"] >= 20000

            # Three independent entry setups. Each uses the same minimum
            # 20-session average-volume filter; RSI and MACD are not BUY filters.
            hist["PULLBACK_BUY"] = (
                (close < hist["SMA20"]) &
                (close > prev_close) &
                volume_ok
            )
            hist["BREAKOUT_BUY"] = (
                (prev_close <= prev_sma20) &
                (close > hist["SMA20"]) &
                volume_ok
            )
            hist["TREND_CONTINUATION_BUY"] = (
                (close > hist["SMA20"]) &
                (hist["SMA20"] > prev_sma20) &
                (close > prev_close) &
                volume_ok
            )
            hist["BUY_SIGNAL"] = (
                hist["PULLBACK_BUY"] |
                hist["BREAKOUT_BUY"] |
                hist["TREND_CONTINUATION_BUY"]
            )
            hist["BUY_SIGNAL_TYPE"] = np.select(
                [hist["PULLBACK_BUY"], hist["BREAKOUT_BUY"], hist["TREND_CONTINUATION_BUY"]],
                ["Pullback", "Breakout", "Trend Continuation"],
                default=""
            )
            hist["BUY_EXEC_SIGNAL"] = hist["BUY_SIGNAL"].shift(1).fillna(False).astype(bool)
            hist["DIP_EXEC_CLOSE"] = close.shift(1)
            frames[ticker] = hist
            diagnostics.append({"ETF": ticker, "Yahoo Finance rows": len(hist),
                                "Buy signals": int(hist["BUY_SIGNAL"].sum()),
                                "Pullback signals": int(hist["PULLBACK_BUY"].sum()),
                                "Breakout signals": int(hist["BREAKOUT_BUY"].sum()),
                                "Trend continuation signals": int(hist["TREND_CONTINUATION_BUY"].sum()),
                                "Status": "Yahoo Finance data loaded"})
        except Exception as exc:
            diagnostics.append({"ETF": ticker, "Status": f"Data/indicator error: {exc}"})
    if not frames:
        return {"error": "No selected ETF returned enough usable Yahoo Finance history.", "diagnostics": pd.DataFrame(diagnostics)}

    dates = sorted(set().union(*(set(f.index) for f in frames.values())))
    cash = trading_capital
    positions = {t: {"units": 0.0, "cost": 0.0, "entry_date": None, "first_buy_price": None,
                     "dips": 0, "initial_budget": 0.0, "dip_budgets": [], "buy_fees": 0.0} for t in frames}
    next_initial_budget = {t: float(initial_trade_amount) for t in frames}
    next_dip_budget = {t: [float(buy_on_dip_total) for _ in range(5)] for t in frames}
    trades, daily, comp_log, profit_ledger = [], [], [], []
    cashflows = {t: [] for t in frames}
    # Explain why a BUY signal did or did not become an initial entry.
    buy_diag = {t: {"Actionable BUY signals while flat": 0,
                    "BUY signals blocked by open position": 0,
                    "BUY signals blocked by insufficient cash": 0}
                for t in frames}
    for day_idx, day in enumerate(dates):
        # Evaluate exits first. Multiple ETF positions may be sold on the same session
        # so realised cash can be redeployed into fresh positions on other ETFs.
        eligible_priority, eligible_normal = [], []
        for ticker, hist in frames.items():
            pos = positions[ticker]
            if day not in hist.index or pos["units"] <= 0:
                continue
            row = hist.loc[day]
            price = float(row["Close"])
            estimated_exit_fee = _maps_delivery_charges(pos["units"] * price, "SELL")["Total Charges (₹)"]
            net_exit_value = pos["units"] * price - estimated_exit_fee
            net_pnl_if_sold = net_exit_value - pos["cost"]
            net_return = net_pnl_if_sold / pos["cost"] if pos["cost"] > 0 else -1.0
            if net_return < 0:
                if pos.get("negative_since") is None:
                    pos["negative_since"] = pd.Timestamp(day)
                if (pd.Timestamp(day) - pd.Timestamp(pos["negative_since"])).days > 183:
                    pos["priority_exit_armed"] = True
            negative_over_six_months = bool(pos.get("priority_exit_armed", False))
            if negative_over_six_months and net_return >= 0.0175:
                eligible_priority.append((net_return, ticker, price, "Held negative for over 6 months; priority exit at >=1.75% net profit"))
            elif net_return >= 0.0275:
                eligible_normal.append((net_return, ticker, price, ">=2.75% net profit after estimated charges; MACD confirmation removed"))

        # Priority exits first, then ordinary 2.75% exits; within each group sell
        # highest net-return positions first. There is no one-sale-per-day cap.
        candidates = sorted(eligible_priority, key=lambda x: x[0], reverse=True)
        candidates += sorted(eligible_normal, key=lambda x: x[0], reverse=True)
        sold_today = set()
        for gain_pct, ticker, price, reason in candidates:
            pos = positions[ticker]
            if pos["units"] <= 0:
                continue
            gross_proceeds = pos["units"] * price
            sell_fees = _maps_delivery_charges(gross_proceeds, "SELL")
            proceeds = gross_proceeds - sell_fees["Total Charges (₹)"]
            pnl = proceeds - pos["cost"]
            # Guardrail: never execute a loss sale after estimated charges.
            if pnl > 0:
                cash += proceeds
                prior_initial = float(pos["initial_budget"])
                prior_dip_budgets = list(pos["dip_budgets"])
                # Trade-wise ETF-isolated compounding: 70% to next initial
                # buy budget and 30% split equally across five dip tranches.
                initial_add = pnl * 0.70
                dip_add_each = (pnl * 0.30) / 5.0
                next_initial_budget[ticker] = prior_initial + initial_add
                next_dip_budget[ticker] = [x + dip_add_each for x in prior_dip_budgets]
                profit_ledger.append({"Date": day, "ETF": ticker, "Trade #": sum(1 for x in comp_log if x["ETF"] == ticker) + 1,
                                      "Gross Sale Value (₹)": gross_proceeds,
                                      "Buy Charges (₹)": pos.get("buy_fees", 0.0),
                                      "Sell Charges (₹)": sell_fees["Total Charges (₹)"],
                                      "Total Trade Charges (₹)": pos.get("buy_fees", 0.0) + sell_fees["Total Charges (₹)"],
                                      "Net realised P&L after fees (₹)": pnl,
                                      "Profit to next Initial Buy (₹)": initial_add,
                                      "Profit added per Dip level (₹)": dip_add_each,
                                      "Next Initial Buy Budget (₹)": next_initial_budget[ticker],
                                      "Next Dip Budget per level (₹)": next_dip_budget[ticker][0],
                                      "Dip Buys used": pos["dips"]})
                comp_log.append({"Date": day, "ETF": ticker, "Previous Initial Buy Budget (₹)": prior_initial,
                                 "Trade Profit (₹)": pnl, "Dip Buys used": pos["dips"],
                                 "Initial Buy Profit Allocation (₹)": initial_add,
                                 "Dip Profit Allocation (₹)": pnl - initial_add,
                                 "Next Initial Buy Budget (₹)": next_initial_budget[ticker],
                                 "Next Dip Amount per Level (₹)": next_dip_budget[ticker][0],
                                 "Exit Reason": reason})
                trades.append({"Date": day, "ETF": ticker, "Action": "SELL ALL", "Price (₹)": price,
                               "Units": pos["units"], "Gross Amount (₹)": gross_proceeds,
                               "Charges (₹)": sell_fees["Total Charges (₹)"], "Amount (₹)": proceeds,
                               "Realised P&L (₹)": pnl, "Return %": gain_pct * 100, "Reason": reason})
                cashflows[ticker].append((pd.Timestamp(day), proceeds))
                positions[ticker] = {"units": 0.0, "cost": 0.0, "entry_date": None, "first_buy_price": None,
                                     "negative_since": None, "priority_exit_armed": False, "dips": 0,
                                     "initial_budget": 0.0, "dip_budgets": [], "buy_fees": 0.0}
                sold_today.add(ticker)

        # Entry and averaging orders are filled at today's close using prior-session signals.
        for ticker, hist in frames.items():
            if day not in hist.index or ticker in sold_today:
                continue
            row = hist.loc[day]
            price = float(row["Close"])
            pos = positions[ticker]
            prior_close = row["DIP_EXEC_CLOSE"]
            if pos["units"] > 0:
                if bool(row["BUY_EXEC_SIGNAL"]):
                    buy_diag[ticker]["BUY signals blocked by open position"] += 1
                next_level = pos["dips"] + 1
                if (next_level <= 5 and pd.notna(prior_close) and
                    float(prior_close) <= float(pos["first_buy_price"]) * (1 - 0.05 * next_level)):
                    amount = float(pos["dip_budgets"][pos["dips"]])
                    buy_fees = _maps_delivery_charges(amount, "BUY")
                    total_debit = amount + buy_fees["Total Charges (₹)"]
                    if amount > 0 and cash >= total_debit:
                        units = amount / price
                        cash -= total_debit
                        pos["units"] += units
                        pos["cost"] += total_debit
                        pos["buy_fees"] = pos.get("buy_fees", 0.0) + buy_fees["Total Charges (₹)"]
                        pos["dips"] += 1
                        trades.append({"Date": day, "ETF": ticker, "Action": f"DIP BUY {pos['dips']}/5",
                                       "Price (₹)": price, "Units": units, "Gross Amount (₹)": amount,
                                       "Charges (₹)": buy_fees["Total Charges (₹)"], "Amount (₹)": total_debit,
                                       "Realised P&L (₹)": 0.0,
                                       "Reason": f"Prior close reached {5*next_level}% below first purchase price"})
                        cashflows[ticker].append((pd.Timestamp(day), -total_debit))
            elif bool(row["BUY_EXEC_SIGNAL"]):
                amount = float(next_initial_budget[ticker])
                buy_fees = _maps_delivery_charges(amount, "BUY")
                total_debit = amount + buy_fees["Total Charges (₹)"]
                buy_diag[ticker]["Actionable BUY signals while flat"] += 1
                if amount > 0 and cash >= total_debit:
                    units = amount / price
                    cash -= total_debit
                    positions[ticker] = {"units": units, "cost": total_debit, "entry_date": pd.Timestamp(day),
                                         "first_buy_price": price, "negative_since": None, "priority_exit_armed": False, "dips": 0, "initial_budget": amount,
                                         "dip_budgets": list(next_dip_budget[ticker]),
                                         "buy_fees": buy_fees["Total Charges (₹)"]}
                    trades.append({"Date": day, "ETF": ticker, "Action": "INITIAL BUY", "Price (₹)": price,
                                   "Units": units, "Gross Amount (₹)": amount,
                                   "Charges (₹)": buy_fees["Total Charges (₹)"], "Amount (₹)": total_debit,
                                   "Realised P&L (₹)": 0.0,
                                   "Reason": "Close below 20-day SMA and 20-day average volume >=20,000; RSI is not a BUY filter"})
                    cashflows[ticker].append((pd.Timestamp(day), -total_debit))
                elif amount > 0:
                    buy_diag[ticker]["BUY signals blocked by insufficient cash"] += 1

        holdings = 0.0
        for ticker, pos in positions.items():
            if pos["units"] > 0:
                prior = frames[ticker].loc[:day, "Close"].dropna()
                if len(prior):
                    gross_mark = pos["units"] * float(prior.iloc[-1])
                    estimated_exit_cost = _maps_delivery_charges(gross_mark, "SELL")["Total Charges (₹)"]
                    holdings += gross_mark - estimated_exit_cost
        daily.append({"Date": day, "Cash (₹)": cash, "Protected Reserve (₹)": cash_reserve,
                      "Holdings (₹)": holdings, "Portfolio Value (₹)": cash + cash_reserve + holdings})

    trade_df = pd.DataFrame(trades)
    # Per-ETF execution diagnostics make a low trade count explainable instead
    # of silently presenting only the final count.
    for item in diagnostics:
        ticker = item.get("ETF")
        if not ticker:
            continue
        ticker_trades = trade_df[trade_df["ETF"] == ticker] if not trade_df.empty else pd.DataFrame()
        item.update(buy_diag.get(ticker, {}))
        item["Initial BUY executions"] = int((ticker_trades["Action"] == "INITIAL BUY").sum()) if not ticker_trades.empty else 0
        item["Dip BUY executions"] = int(ticker_trades["Action"].astype(str).str.startswith("DIP BUY").sum()) if not ticker_trades.empty else 0
        item["Completed SELL trades"] = int(ticker_trades["Action"].astype(str).str.startswith("SELL").sum()) if not ticker_trades.empty else 0
        item["Open position at end"] = bool(positions[ticker]["units"] > 0) if ticker in positions else False
    daily_df = pd.DataFrame(daily)
    open_rows, etf_summary = [], []
    end_date_actual = pd.Timestamp(daily_df["Date"].iloc[-1])
    for ticker, pos in positions.items():
        last_price = float(frames[ticker]["Close"].dropna().iloc[-1])
        gross_market_value = pos["units"] * last_price
        estimated_exit_fee = _maps_delivery_charges(gross_market_value, "SELL")["Total Charges (₹)"] if pos["units"] > 0 else 0.0
        market_value = gross_market_value - estimated_exit_fee
        if pos["units"] > 0:
            open_rows.append({"ETF": ticker, "Units": pos["units"], "Invested (₹)": pos["cost"],
                              "Market value (₹)": market_value, "Estimated Exit Charges (₹)": estimated_exit_fee,
                              "Unrealised P&L (₹)": market_value-pos["cost"],
                              "Days held": (end_date_actual-pd.Timestamp(pos["entry_date"])).days,
                              "Dip buys used": pos["dips"], "Next Initial Buy Budget (₹)": next_initial_budget[ticker]})
        ticker_trades = trade_df[trade_df["ETF"] == ticker] if not trade_df.empty else pd.DataFrame()
        realised_etf = float(ticker_trades.loc[ticker_trades["Action"].str.startswith("SELL"), "Realised P&L (₹)"].sum()) if not ticker_trades.empty else 0.0
        unrealised_etf = market_value-pos["cost"] if pos["units"] > 0 else 0.0
        etf_xirr_flows = list(cashflows.get(ticker, []))
        if pos["units"] > 0 and market_value > 0:
            etf_xirr_flows.append((end_date_actual, market_value))
        etf_xirr = _calculate_xirr(etf_xirr_flows)
        etf_summary.append({"ETF": ticker, "Realised Profit (₹)": realised_etf,
                            "Unrealised P&L (₹)": unrealised_etf, "Total P&L (₹)": realised_etf+unrealised_etf,
                            "XIRR (%)": etf_xirr,
                            "Next Initial Buy Budget (₹)": next_initial_budget[ticker],
                            "Next Dip Amount per Level (₹)": next_dip_budget[ticker][0]})
    open_df = pd.DataFrame(open_rows)
    etf_summary_df = pd.DataFrame(etf_summary).sort_values("Total P&L (₹)", ascending=False)
    realised = float(trade_df.loc[trade_df["Action"].str.startswith("SELL"), "Realised P&L (₹)"].sum()) if not trade_df.empty else 0.0
    unrealised = float(open_df["Unrealised P&L (₹)"].sum()) if not open_df.empty else 0.0
    final_value = float(daily_df["Portfolio Value (₹)"].iloc[-1])
    running_trade_amount = float(open_df["Market value (₹)"].sum()) if not open_df.empty else 0.0
    # User-requested display formula (distinct from reconciled portfolio NAV):
    # Starting Capital + Capital in Open Trades + Earned Beyond Principal.
    net = realised + unrealised
    open_invested_for_total = float(open_df["Invested (₹)"].sum()) if not open_df.empty else 0.0
    total_amount_display = float(starting_capital) + open_invested_for_total + net
    years = max((pd.Timestamp(daily_df["Date"].iloc[-1])-pd.Timestamp(daily_df["Date"].iloc[0])).days/365.25, 1/365.25)
    total_return = final_value/float(starting_capital)-1 if starting_capital else 0.0
    cagr = (final_value/float(starting_capital))**(1/years)-1 if final_value > 0 and starting_capital > 0 else -1.0
    completed = int(trade_df["Action"].str.startswith("SELL").sum()) if not trade_df.empty else 0
    buys = int(trade_df["Action"].str.contains("BUY").sum()) if not trade_df.empty else 0
    invested = float(open_df["Invested (₹)"].sum()) if not open_df.empty else 0.0
    if not trade_df.empty:
        sells = trade_df[trade_df["Action"].str.startswith("SELL")].copy()
        sells["Month"] = pd.to_datetime(sells["Date"]).dt.to_period("M").astype(str)
        monthly_successful = sells.groupby("Month").size().rename("Profitable Trades").to_frame()
    else:
        monthly_successful = pd.DataFrame(columns=["Profitable Trades"])
    all_months = pd.period_range(pd.Timestamp(daily_df["Date"].iloc[0]).to_period("M"),
                                 pd.Timestamp(daily_df["Date"].iloc[-1]).to_period("M"), freq="M").astype(str)
    monthly_successful = monthly_successful.reindex(all_months, fill_value=0).reset_index()
    monthly_successful.columns = ["Month", "Profitable Trades"]
    last_row = daily_df.iloc[-1]
    cash_holdings_difference = float(last_row["Cash (₹)"])+float(last_row["Protected Reserve (₹)"])+float(last_row["Holdings (₹)"])-final_value
    profit_reconciliation_difference = final_value-(float(starting_capital)+net)
    cash_holdings_ok = abs(cash_holdings_difference) < 0.01
    profit_reconciliation_ok = abs(profit_reconciliation_difference) < 0.01
    return {"trades": trade_df, "daily": daily_df, "open": open_df,
            "compounding": pd.DataFrame(comp_log), "monthly_compounding": pd.DataFrame(),
            "etf_profit_carry_forward": pd.DataFrame(profit_ledger), "etf_summary": etf_summary_df,
            "monthly_successful_trades": monthly_successful, "starting_capital": float(starting_capital),
            "protected_cash_reserve": cash_reserve, "trading_capital": trading_capital,
            "final_value": final_value, "total_amount_display": total_amount_display,
            "running_trade_amount": running_trade_amount, "total_return": total_return, "cagr": cagr,
            "realised_pnl": realised, "unrealised_pnl": unrealised, "net_pnl": net,
            "completed_trades": completed, "buy_executions": buys, "open_positions": len(open_rows),
            "open_invested": invested, "diagnostics": pd.DataFrame(diagnostics),
            "total_buy_signals": int(sum(int(x.get("Buy signals", 0) or 0) for x in diagnostics)),
            "symbols_requested": len(tickers), "symbols_tested": len(frames),
            "data_start": min(x.index.min() for x in frames.values()), "data_end": max(x.index.max() for x in frames.values()),
            "accounting_reconciliation_ok": cash_holdings_ok and profit_reconciliation_ok,
            "cash_holdings_reconciliation_ok": cash_holdings_ok, "profit_reconciliation_ok": profit_reconciliation_ok,
            "expected_final_value": float(starting_capital)+net,
            "profit_reconciliation_difference": profit_reconciliation_difference}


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
                target_help = "Yahoo consensus first, then current Top Analyst targets, then recent analyst action targets. The card labels the source used; no target is fabricated."
                c3.metric("Analyst target upside", target_display, help=target_help)
                c4.metric("1Y volatility (annualised)", fmt_num(d["vol"],True))
                verdict_class = "green" if d["color"] == "green" else "red" if d["color"] == "red" else "yellow"
                st.markdown(f'<div class="verdict-panel verdict-{verdict_class}"><div style="font-size:.76rem;letter-spacing:.08em;text-transform:uppercase;font-weight:850;opacity:.8">FINAL STOCK VERDICT</div><h2>{d["verdict"]}</h2><div style="font-size:.84rem;opacity:.85">Rule-based market screen only — not a personalised investment recommendation.</div></div>', unsafe_allow_html=True)
                a1,a2,a3,a4=st.columns(4)
                target_signal = fmt_num(d["upside"], True) if d["upside"] is not None else "Not supplied"
                target_note = (f'{d.get("target_source") or "Provider target"}'
                               + (f' · {int(d["analyst_count"])} analysts' if d.get("analyst_count") is not None else '')
                               if d["upside"] is not None else
                               f'No Yahoo analyst target returned. Data status: {d.get("target_status", "Unavailable")}; no estimate invented')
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
                ath_value = fmt_num(d.get("all_time_high"))
                ath_drawdown = f'{d["down_from_ath_pct"]:.2f}%' if d.get("down_from_ath_pct") is not None else "N/A"
                ath_date_text = pd.Timestamp(d["ath_date"]).strftime("%d %b %Y") if d.get("ath_date") is not None else "Date unavailable"
                st.markdown(f'<div class="signal-card" style="margin-top:12px;max-width:420px"><div class="signal-title">DOWN FROM ALL-TIME HIGH</div><div class="signal-value">{ath_drawdown if d.get("down_from_ath_pct") is not None else "N/A"}</div><div class="signal-note">ATH: {ath_value} · Recorded: {ath_date_text}</div></div>', unsafe_allow_html=True)
                st.markdown("### Distance from Daily Moving Averages")
                dma_distance_cards(d)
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
                    ath_value = fmt_num(fd.get("all_time_high"))
                    ath_drawdown = f'{fd["down_from_ath_pct"]:.2f}%' if fd.get("down_from_ath_pct") is not None else "N/A"
                    ath_date_text = pd.Timestamp(fd["ath_date"]).strftime("%d %b %Y") if fd.get("ath_date") is not None else "Date unavailable"
                    st.markdown(f'<div class="signal-card" style="margin:10px 0 16px;max-width:440px"><div class="signal-title">ETF DOWN FROM ALL-TIME HIGH</div><div class="signal-value">{ath_drawdown if fd.get("down_from_ath_pct") is not None else "N/A"}</div><div class="signal-note">ATH: ₹{ath_value} · Recorded: {ath_date_text}</div></div>', unsafe_allow_html=True)
                    st.markdown("### Distance from Daily Moving Averages")
                    dma_distance_cards(fd)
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
    st.warning("Historical simulation only. No live orders. Estimated MAPS delivery charges are included in the backtest; actual contract-note charges may differ. Spread and slippage are not modelled. The no-loss rule can lock capital in a losing ETF for an extended period.")
    # Exact approved list supplied by the user; do not auto-add other ETFs.
    approved_etf_symbols = ["DIVOPPBEES.NS", "ITBEES.NS", "EVINDIA.NS", "TATAGOLD.NS",
        "ALPHA.NS", "ALPL30IETF.NS", "NV20IETF.NS", "OILIETF.NS", "FMCGIETF.NS",
        "ABSLPSE.NS", "MON100.NS", "CPSEETF.NS", "NEXT50IETF.NS", "CONSUMBEES.NS",
        "METALIETF.NS", "ICICIB22.NS", "MODEFENCE.NS", "MOCAPITAL.NS", "MAKEINDIA.NS",
        "MOSMALL250.NS", "MULTICAP.NS", "PHARMABEES.NS", "MIDCAPETF.NS", "INFRAIETF.NS",
        "MAFANG.NS", "BSLNIFTY.NS", "NIFTYBEES.NS", "HDFCNIFBAN.NS"]
    symbol_to_name = {symbol: symbol.replace(".NS", "") for symbol in approved_etf_symbols}
    selected_symbols = st.multiselect(
        "Choose ETFs from your approved 28-ETF list",
        options=approved_etf_symbols,
        default=approved_etf_symbols,
        format_func=lambda x: f"{symbol_to_name.get(x, x)}",
        max_selections=28,
        help="Only your previously approved 28 Indian ETFs are available in this strategy."
    )
    st.caption(f"Selected ETFs for this backtest: {len(selected_symbols)} / 28. Only the ETFs selected above will be tested.")
    if len(selected_symbols) < 2:
        st.warning("Only one ETF is selected. This backtest will test only that ETF, not the full approved ETF universe.")
    strategy_mode = "Strict (2 of 2)"
    st.info("BUY: close below 20-day SMA and 20-day average volume >=20,000 units (RSI is not a BUY condition). SELL: exit as soon as NET profit reaches 2.75% after estimated charges; MACD is not used. If net-negative for more than 6 months, priority exit at >=1.75% NET profit. No loss selling. Trade-wise compounding is isolated per ETF.")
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
    st.caption(f"₹1,00,000 protected reserve; available trading cash ₹{bt_capital-100000:,.0f}. Each ETF begins with ₹{initial_trade_amount:,.0f} initial budget and five ₹{buy_on_dip_total:,.0f} dip tranches. Dip levels are 5%, 10%, 15%, 20%, and 25% below the first purchase price. After a profitable trade with no dips, 100% of profit increases that ETF's next initial budget. If one or more dips were used, profit is split 50/50: half to that ETF's next initial budget and half equally across its five dip tranches. No ETF's profit is shared with another ETF.")
    st.markdown("**Backtest rules**")
    st.markdown(f"- Approved universe: exactly the 28 ETFs you last supplied; up to 28 can be selected.\n- Entry: Pullback (below SMA20 with a rising close), Breakout (cross above SMA20), or Trend Continuation (above rising SMA20 with a rising close); all require 20-session average volume >=20,000 units. RSI and MACD are not BUY filters.\n- Dip buys: 5 levels at 5%, 10%, 15%, 20%, and 25% below first purchase price; ₹{buy_on_dip_total:,.0f} starting amount per level.\n- Normal exit: >=4% NET profit after estimated charges AND two consecutive positive but declining MACD histogram bars (light green).\n- Priority exit: if ETF has remained net-negative continuously for more than 6 months, sell at >=3% NET profit; highest-net-profit eligible ETF gets priority. Maximum one ETF sale per day.\n- Never sell at a loss. If cash is insufficient, skip the new buy; never use the protected reserve or overspend.\n- Trade-wise compounding is applied after each profitable sale, within that ETF only. Estimated MAPS NSE delivery brokerage, STT, exchange/SEBI charges, stamp duty, GST and sell-side DP charge are included; actual contract-note charges may differ. Slippage is not modelled.")
    if st.button("▶ Run Historical Backtest", type="primary", use_container_width=True, key="run_etf_algo_backtest"):
        if bt_start >= bt_end:
            st.error("Start date must be earlier than end date.")
        elif not selected_symbols:
            st.error("Please select at least one ETF.")
        else:
            with st.spinner("Loading Yahoo Finance historical prices and simulating the strategy..."):
                try:
                    result = run_etf_algo_backtest(tuple(selected_symbols), bt_start.isoformat(), bt_end.isoformat(), bt_capital, strategy_mode, initial_trade_amount, buy_on_dip_total)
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
            st.info(f"Raw completed-candle Buy signals across tested ETFs: {result.get('total_buy_signals', 0):,}. Actual initial buys can be lower when cash is insufficient or an ETF already has an open position. Completed sells are limited by the no-loss rule, the 2.75% net-profit exit, the 6-month priority-exit rule, and the multiple whole-ETF sales per day.")
            if isinstance(result.get("diagnostics"), pd.DataFrame) and not result["diagnostics"].empty:
                with st.expander("ETF-wise data and trade-count diagnostics", expanded=True):
                    st.caption("Raw Buy Signals count every qualifying day. Actionable signals are counted only when the ETF is flat; blocked signals show whether an existing position or insufficient cash prevented a new entry.")
                    st.dataframe(result["diagnostics"], use_container_width=True, hide_index=True)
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
            c9,c10=st.columns(2)
            c9.metric("TOTAL AMOUNT (Requested Formula)", f"₹{result['total_amount_display']:,.2f}")
            c10.metric("Actual Portfolio NAV", f"₹{result['final_value']:,.2f}")
            st.caption("Total Amount = Starting Capital + Capital in Open Trades (invested cost) + Earned Beyond Principal (net realised + unrealised P&L).")
            st.caption(f"Starting Capital: ₹{result['starting_capital']:,.2f} + Open Trade Capital: ₹{result['open_invested']:,.2f} + Earned Beyond Principal: ₹{result['net_pnl']:,.2f}")
            st.caption("Note: Requested Total Amount is a custom cumulative display, not the broker/account NAV. Open-trade capital is already funded from starting capital, so adding it again makes this figure higher than Actual Portfolio NAV.")
            if not result['daily'].empty:
                st.line_chart(result['daily'].set_index('Date')[['Portfolio Value (₹)']], height=220)
            if not result['open'].empty:
                st.markdown("### Running trades")
                st.dataframe(result['open'].style.format({"Units":"{:.4f}","Invested (₹)":"₹{:,.2f}","Market value (₹)":"₹{:,.2f}","Unrealised P&L (₹)":"₹{:,.2f}"}),use_container_width=True,hide_index=True)
            if not result.get("monthly_successful_trades", pd.DataFrame()).empty:
                st.markdown("### Monthly Successful Trades")
                st.dataframe(result["monthly_successful_trades"], use_container_width=True, hide_index=True)
            if not result['compounding'].empty:
                st.markdown("### Trade-wise realised Profit/Loss Ledger")
                st.caption("Each profitable completed trade immediately updates the next trade's budgets for that same ETF. No cross-ETF profit sharing and no month-end pooling.")
                compounding_df = result['compounding'].copy()
                # Format only numeric columns; Date and ETF are text/date fields.
                currency_columns = [c for c in compounding_df.select_dtypes(include=["number"]).columns
                                    if c not in {"Trade #", "Dip Buys used"}]
                st.dataframe(
                    compounding_df.style.format({**{c: "₹{:,.2f}" for c in currency_columns},
                                                 "Trade #": "{:.0f}", "Dip Buys used": "{:.0f}"}),
                    use_container_width=True, hide_index=True
                )
            if not result.get("etf_profit_carry_forward", pd.DataFrame()).empty:
                st.markdown("### ETF-wise Profit Carry-Forward Ledger")
                st.caption("ETF-wise trade profit and the exact next Initial Buy / Dip budgets. Profit is reinvested only within the same ETF according to whether its previous trade used any dip buys.")
                etf_carry_df = result["etf_profit_carry_forward"].copy()
                carry_currency_cols = [c for c in etf_carry_df.select_dtypes(include=["number"]).columns
                                       if c not in {"Trade #", "Dip Buys used"}]
                st.dataframe(etf_carry_df.style.format({**{c: "₹{:,.2f}" for c in carry_currency_cols},
                                                        "Trade #": "{:.0f}", "Dip Buys used": "{:.0f}"}),
                             use_container_width=True, hide_index=True)
            if not result['trades'].empty:
                st.download_button("Download trade history CSV",result['trades'].to_csv(index=False).encode('utf-8'),"etf_trade_history.csv","text/csv")
            if not result.get("etf_summary", pd.DataFrame()).empty:
                st.markdown("### ETF-wise performance — complete backtest")
                st.caption("ETF XIRR is calculated from that ETF's dated buy outflows, sell proceeds and ending open-position value. If the cash-flow pattern produces multiple valid XIRR roots, N/A is shown rather than displaying an arbitrary rate. Portfolio CAGR is a separate whole-portfolio measure.")
                st.dataframe(
                    result["etf_summary"].style.format({
                        "Realised Profit (₹)": "₹{:,.2f}",
                        "Unrealised P&L (₹)": "₹{:,.2f}",
                        "Total P&L (₹)": "₹{:,.2f}",
                        "XIRR (%)": lambda x: "N/A" if pd.isna(x) else f"{x:.2f}%"
                    }, na_rep="N/A"),
                    use_container_width=True, hide_index=True
                )
            if result.get("accounting_reconciliation_ok"):
                st.caption(f"Accounting checks passed: cash + open holdings = final value; starting capital + net P&L = final value (₹{result['expected_final_value']:,.2f}).")
            else:
                st.error("Accounting reconciliation failed. Please do not rely on this backtest result.")
            st.caption("Signals use completed daily candles and execute at the next available session close. Sell checks use the current session close. Multiple ETF sales are allowed per day; 6-month priority exits rank ahead of normal 2.75% exits. No loss exits. Estimated MAPS NSE delivery charges are included in cash, cost basis, realised P&L and compounding; actual contract-note charges may differ. Spread and slippage are not modelled.")

    else:
        st.info("Choose ETFs and a historical date range, then run the backtest. The system will only simulate trades; it will not place real orders.")



# MAPS multi-timeframe data module (paper-trading / research only)
MAPS_API_ROOT = "https://api.miraeassetmaps.in/openapi/typea"
MAPS_INTERVALS = {"5-minute": "5minute", "15-minute": "15minute", "60-minute": "60minute"}

def maps_fetch_candles(api_key, access_token, instrument_token, interval, start_dt, end_dt):
    """Fetch MAPS Type-A historical candles. MAPS limits each request to 1,000 bars."""
    import requests as _requests
    from datetime import timedelta as _td
    url = f"{MAPS_API_ROOT}/instruments/historical/NSE/{instrument_token}/{interval}"
    headers = {"X-Mirae-Version": "1", "Authorization": f"token {api_key}:{access_token}"}
    chunks, cursor = [], start_dt
    # Conservative 5-calendar-day chunks stay well below the 1,000-bar cap for all supported intervals.
    while cursor < end_dt:
        chunk_end = min(cursor + _td(days=5), end_dt)
        params = {"from": cursor.strftime("%Y-%m-%d %H:%M:%S"), "to": chunk_end.strftime("%Y-%m-%d %H:%M:%S")}
        response = _requests.get(url, headers=headers, params=params, timeout=30)
        if response.status_code != 200:
            try: detail = response.json()
            except Exception: detail = response.text[:500]
            raise RuntimeError(f"MAPS {interval} request failed ({response.status_code}): {detail}")
        payload = response.json()
        candles = (payload.get("data") or {}).get("candles") or []
        if payload.get("status") not in ("success", True, "true"):
            raise RuntimeError(f"MAPS returned an error: {payload}")
        chunks.extend(candles)
        cursor = chunk_end
        time.sleep(1.05)  # MAPS historical data API is rate-limited to one request/second.
    if not chunks:
        return pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"])
    df = pd.DataFrame(chunks)
    if df.shape[1] < 6:
        raise RuntimeError("Unexpected MAPS candle format; expected timestamp, OHLC and volume.")
    df = df.iloc[:, :6]
    df.columns = ["Datetime", "Open", "High", "Low", "Close", "Volume"]
    df["Datetime"] = pd.to_datetime(df["Datetime"], errors="coerce")
    for col in ["Open", "High", "Low", "Close", "Volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["Datetime", "Open", "High", "Low", "Close", "Volume"])
    df = df.drop_duplicates(subset=["Datetime"]).sort_values("Datetime").set_index("Datetime")
    return df


def maps_resample_4h(hourly):
    """Build 4-hour bars from 60-minute candles, anchored to NSE 09:15 session open."""
    if hourly.empty:
        return hourly.copy()
    x = hourly.copy()
    # Shift index so 09:15 becomes the resampling origin; incomplete final buckets are retained only if >= 3 bars.
    shifted = x.copy()
    shifted.index = shifted.index - pd.Timedelta(hours=9, minutes=15)
    agg = shifted.resample("4h", origin="start_day", label="left", closed="left").agg(
        {"Open":"first", "High":"max", "Low":"min", "Close":"last", "Volume":"sum"}
    )
    counts = shifted["Close"].resample("4h", origin="start_day", label="left", closed="left").count()
    agg = agg[counts >= 4].dropna(subset=["Open", "High", "Low", "Close"])
    agg.index = agg.index + pd.Timedelta(hours=9, minutes=15)
    return agg


def maps_add_indicators(df):
    x = df.copy()
    if x.empty: return x
    close = x["Close"].astype(float)
    delta = close.diff()
    gain, loss = delta.clip(lower=0), -delta.clip(upper=0)
    avg_gain, avg_loss = gain.ewm(alpha=1/14, min_periods=14, adjust=False).mean(), loss.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    x["RSI"] = 100 - (100 / (1 + rs))
    x["SMA20"] = close.rolling(20).mean()
    x["EMA20"] = close.ewm(span=20, adjust=False).mean()
    x["EMA50"] = close.ewm(span=50, adjust=False).mean()
    x["EMA20_RISING"] = x["EMA20"] > x["EMA20"].shift(1)
    x["AVG_VOL20"] = x["Volume"].rolling(20).mean()
    e12, e26 = close.ewm(span=12, adjust=False).mean(), close.ewm(span=26, adjust=False).mean()
    macd = e12 - e26
    x["MACD_HIST"] = macd - macd.ewm(span=9, adjust=False).mean()
    fading = (x["MACD_HIST"] > 0) & (x["MACD_HIST"] < x["MACD_HIST"].shift(1))
    x["TWO_FADING_GREEN"] = fading & fading.shift(1).fillna(False)
    return x




    st.divider()
    st.markdown("### MAPS Multi-Timeframe Backtesting (Paper / Research)")
    st.caption("MAPS Type-A historical data: 5m + 15m + 60m. The 4-hour chart is constructed from 60-minute candles using the NSE session anchor. No broker orders are placed by this module.")
    with st.expander("MAPS API connection and instrument mapping", expanded=True):
        maps_api_key = st.text_input("MAPS API Key", type="password", key="maps_api_key_input")
        maps_access_token = st.text_input("MAPS Access Token (validity is short; renew as required)", type="password", key="maps_access_token_input")
        maps_token_text = st.text_area("NSE instrument-token mapping (one per line: SYMBOL,TOKEN)",
            placeholder="NIFTYBEES,12345\nITBEES,23456", height=100, key="maps_token_mapping")
        st.caption("Get instrument tokens from the MAPS Script Master CSV. Never share API keys or access tokens. Credentials are used only for this running app session and are not written into this Python file.")
    token_map = {}
    for line in maps_token_text.splitlines():
        bits = [b.strip() for b in line.split(",")]
        if len(bits) >= 2 and bits[0] and bits[1]: token_map[bits[0].upper().replace('.NS','')] = bits[1]
    maps_symbols = [x for x in approved_etf_symbols if x.replace('.NS','') in token_map]
    if maps_symbols:
        maps_symbol = st.selectbox("ETF to fetch from MAPS", maps_symbols, format_func=lambda x: x.replace('.NS',''), key="maps_selected_etf")
    else:
        maps_symbol = None
        st.info("Paste at least one ETF's MAPS instrument token above to enable the historical data test.")
    m1, m2 = st.columns(2)
    with m1: maps_start = st.date_input("MAPS data start", value=datetime(2025, 1, 1).date(), key="maps_start_date")
    with m2: maps_end = st.date_input("MAPS data end", value=datetime.now().date(), key="maps_end_date")
    st.markdown("**Multi-timeframe entry logic (initial research definition)**")
    st.markdown("- 4-hour trend filter: Close above EMA20, EMA20 above EMA50, and EMA20 rising.\n- 15-minute confirmation: Close above EMA20.\n- 5-minute trigger: Close below SMA20 and 20-bar average volume ≥20,000. RSI is not a BUY filter.\n- Signal is evaluated only after the 5-minute candle has completed; simulated fill uses the next available 5-minute candle open, not the already-known signal candle close.")
    if st.button("Fetch MAPS candles & evaluate multi-timeframe signals", type="primary", use_container_width=True, key="maps_fetch_mtf"):
        if not maps_api_key or not maps_access_token:
            st.error("Enter your MAPS API Key and current Access Token first.")
        elif maps_symbol is None:
            st.error("Add a valid MAPS instrument token mapping first.")
        elif maps_start >= maps_end:
            st.error("Start date must be earlier than end date.")
        else:
            try:
                token = token_map[maps_symbol.replace('.NS','').upper()]
                start_dt = pd.Timestamp(maps_start).tz_localize("Asia/Kolkata") + pd.Timedelta(hours=9, minutes=15)
                end_dt = pd.Timestamp(maps_end).tz_localize("Asia/Kolkata") + pd.Timedelta(hours=15, minutes=30)
                with st.spinner("Downloading MAPS 5m, 15m and 60m candles. Historical requests are rate-limited..."):
                    d5 = maps_fetch_candles(maps_api_key, maps_access_token, token, "5minute", start_dt, end_dt)
                    d15 = maps_fetch_candles(maps_api_key, maps_access_token, token, "15minute", start_dt, end_dt)
                    d60 = maps_fetch_candles(maps_api_key, maps_access_token, token, "60minute", start_dt, end_dt)
                h5, h15, h60 = maps_add_indicators(d5), maps_add_indicators(d15), maps_add_indicators(d60)
                h4 = maps_add_indicators(maps_resample_4h(d60))
                if min(len(h5), len(h15), len(h4)) == 0:
                    st.warning("MAPS returned insufficient candles for one or more timeframes. Check token, dates, API permissions and market holidays.")
                else:
                    # Align only completed higher-timeframe bars to each completed 5-minute bar (no look-ahead).
                    a5 = h5.reset_index().rename(columns={h5.index.name or "index":"SignalTime"})
                    a15 = h15.reset_index().rename(columns={h15.index.name or "index":"ConfirmTime"})
                    a4 = h4.reset_index().rename(columns={h4.index.name or "index":"TrendTime"})
                    a5["SignalTime"] = pd.to_datetime(a5.iloc[:,0], errors="coerce") + pd.Timedelta(minutes=5)
                    a15["ConfirmTime"] = pd.to_datetime(a15.iloc[:,0], errors="coerce") + pd.Timedelta(minutes=15)
                    a4["TrendTime"] = pd.to_datetime(a4.iloc[:,0], errors="coerce") + pd.Timedelta(hours=4)
                    a15 = a15[["ConfirmTime","Close","EMA20"]].rename(columns={"Close":"15m_Close","EMA20":"15m_EMA20"}).sort_values("ConfirmTime")
                    a4 = a4[["TrendTime","Close","EMA20","EMA50","EMA20_RISING"]].rename(columns={"Close":"4h_Close","EMA20":"4h_EMA20","EMA50":"4h_EMA50","EMA20_RISING":"4h_EMA20_RISING"}).sort_values("TrendTime")
                    merged = pd.merge_asof(a5.sort_values("SignalTime"), a15, left_on="SignalTime", right_on="ConfirmTime", direction="backward")
                    merged = pd.merge_asof(merged.sort_values("SignalTime"), a4, left_on="SignalTime", right_on="TrendTime", direction="backward")
                    merged["4h_Trend_OK"] = (merged["4h_Close"] > merged["4h_EMA20"]) & (merged["4h_EMA20"] > merged["4h_EMA50"]) & merged["4h_EMA20_RISING"].fillna(False)
                    merged["15m_Confirm_OK"] = merged["15m_Close"] > merged["15m_EMA20"]
                    prev5_close = merged["Close"].shift(1)
                    prev5_sma = merged["SMA20"].shift(1)
                    vol5_ok = merged["AVG_VOL20"] >= 20000
                    merged["5m_Pullback"] = (merged["Close"] < merged["SMA20"]) & (merged["Close"] > prev5_close) & vol5_ok
                    merged["5m_Breakout"] = (prev5_close <= prev5_sma) & (merged["Close"] > merged["SMA20"]) & vol5_ok
                    merged["5m_TrendContinuation"] = (merged["Close"] > merged["SMA20"]) & (merged["SMA20"] > prev5_sma) & (merged["Close"] > prev5_close) & vol5_ok
                    merged["5m_Trigger_OK"] = merged["5m_Pullback"] | merged["5m_Breakout"] | merged["5m_TrendContinuation"]
                    merged["MTF_BUY_SIGNAL"] = merged["4h_Trend_OK"] & merged["15m_Confirm_OK"] & merged["5m_Trigger_OK"]
                    merged["NEXT_5M_OPEN_ENTRY"] = merged["Open"].shift(-1)
                    st.session_state["maps_mtf_result"] = {"symbol":maps_symbol,"5m":h5,"15m":h15,"60m":h60,"4h":h4,"merged":merged}
            except Exception as exc:
                st.error(f"MAPS data request / processing failed: {exc}")
    maps_result = st.session_state.get("maps_mtf_result")
    if maps_result:
        st.markdown(f"#### MAPS data: {maps_result['symbol'].replace('.NS','')}")
        q1,q2,q3,q4 = st.columns(4)
        for col, label, key in [(q1,"5-minute","5m"),(q2,"15-minute","15m"),(q3,"60-minute","60m"),(q4,"Derived 4-hour","4h")]:
            col.metric(label, f"{len(maps_result[key]):,} candles")
        mdf = maps_result["merged"]
        st.metric("Multi-timeframe Buy signals", f"{int(mdf['MTF_BUY_SIGNAL'].sum()):,}")
        show = mdf.loc[mdf["MTF_BUY_SIGNAL"], ["SignalTime","Close","RSI","4h_Trend_OK","15m_Confirm_OK","NEXT_5M_OPEN_ENTRY"]].tail(100)
        if show.empty: st.info("No complete multi-timeframe Buy signals were found in this date range. This is a valid result, not an error.")
        else: st.dataframe(show, use_container_width=True, hide_index=True)
        with st.expander("Latest candles by timeframe"):
            for label,key in [("5-minute","5m"),("15-minute","15m"),("60-minute","60m"),("Derived 4-hour","4h")]:
                st.markdown(f"**{label}**")
                st.dataframe(maps_result[key].tail(20), use_container_width=True)
        st.download_button("Download multi-timeframe signal report CSV", mdf.to_csv(index=False).encode("utf-8"), "maps_multi_timeframe_signals.csv", "text/csv")
        st.warning("Research-only preview. No real or paper orders are executed by this MAPS module yet. Validate instrument tokens, API permissions, completed-candle timing, NSE session alignment and charges before relying on results.")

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
