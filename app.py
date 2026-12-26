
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
    st.caption("Data source: Yahoo Finance via yfinance (unofficial access). Not exchange-certified real-time data.")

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

@st.cache_data(ttl=1800, show_spinner=False)
def run_etf_algo_backtest(symbols, start_date, end_date, starting_capital=200000, strategy_mode="Strict (2 of 2)", initial_trade_amount=3000, buy_on_dip_total=500):
    """Flexible ETF strategy: enter when at least 2 of 4 technical conditions pass and daily volume exceeds 20,000; four 5%-step averaging buys and +4% full exits."""
    if not symbols:
        return {"error": "Select at least one ETF."}
    tickers = [str(x) for x in symbols]
    raw = yf.download(tickers=tickers, start=start_date, end=end_date, auto_adjust=True,
                      group_by="ticker", progress=False, threads=True, timeout=25)
    if raw is None or raw.empty:
        return {"error": "Historical price data was unavailable for the selected ETFs."}


    frames = {}
    diagnostics = []
    for ticker in tickers:
        try:
            # yfinance may return either (Ticker, Price) or (Price, Ticker)
            # MultiIndex columns depending on version and download shape.
            if isinstance(raw.columns, pd.MultiIndex):
                hist = None
                for level in range(raw.columns.nlevels):
                    if ticker in raw.columns.get_level_values(level):
                        try:
                            hist = raw.xs(ticker, axis=1, level=level, drop_level=True).copy()
                            break
                        except Exception:
                            pass
                if hist is None:
                    diagnostics.append({"ETF": ticker, "Rows": 0, "Buy signals": 0, "Status": "Ticker columns not found in Yahoo response"})
                    continue
            else:
                if len(tickers) != 1:
                    diagnostics.append({"ETF": ticker, "Rows": 0, "Buy signals": 0, "Status": "Yahoo returned flat columns for multiple tickers"})
                    continue
                hist = raw.copy()
            # Normalize column labels (some provider versions vary in casing).
            hist.columns = [str(c).title() for c in hist.columns]
            needed = {"Close", "High", "Low", "Volume"}
            if not needed.issubset(set(hist.columns)):
                diagnostics.append({"ETF": ticker, "Rows": 0, "Buy signals": 0, "Status": "Missing required OHLCV columns"})
                continue
            hist = hist.dropna(subset=["Close", "Volume"]).copy()
            if len(hist) < 60:
                diagnostics.append({"ETF": ticker, "Rows": len(hist), "Buy signals": 0, "Status": "Insufficient history (need at least 60 sessions)"})
                continue
            close = hist["Close"].astype(float)
            delta = close.diff()
            gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
            loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
            rs = gain / loss.replace(0, np.nan)
            hist["RSI"] = 100 - (100 / (1 + rs))
            ema12 = close.ewm(span=12, adjust=False).mean()
            ema26 = close.ewm(span=26, adjust=False).mean()
            hist["MACD"] = ema12 - ema26
            hist["MACD_SIGNAL"] = hist["MACD"].ewm(span=9, adjust=False).mean()
            # Two-condition strategy: both remaining technical conditions must pass.
            # 1) RSI >35, 2) MACD line above Signal Line.
            rsi_ok = hist["RSI"] > 35
            macd_bullish = hist["MACD"] > hist["MACD_SIGNAL"]
            conditions_passed = rsi_ok.astype(int) + macd_bullish.astype(int)
            daily_volume_ok = hist["Volume"] > 20000
            hist["BUY_SIGNAL"] = (conditions_passed == 2) & daily_volume_ok
            hist["CONDITIONS_PASSED"] = conditions_passed
            hist["COND_RSI"] = rsi_ok
            hist["COND_MACD"] = macd_bullish
            hist["VOLUME_OK"] = daily_volume_ok
            hist["BUY_REASON"] = "Both technical conditions passed (2 of 2); daily volume >20,000"
            frames[ticker] = hist
            diagnostics.append({"ETF": ticker, "Rows": len(hist),
                                "RSI >35": int(rsi_ok.sum()),
                                "MACD bullish": int(macd_bullish.sum()),
                                "Days with both conditions (2/2)": int((conditions_passed == 2).sum()),
                                "Daily volume >20k": int(daily_volume_ok.sum()),
                                "Buy signals after volume filter": int(hist["BUY_SIGNAL"].sum()),
                                "Status": "OK"})
        except Exception as exc:
            diagnostics.append({"ETF": ticker, "Rows": 0, "Buy signals": 0, "Status": f"Processing error: {str(exc)[:120]}"})

    if not frames:
        return {"error": "No selected ETF returned enough usable history. Check symbols/date range or Yahoo Finance response.", "diagnostics": pd.DataFrame(diagnostics)}

    all_dates = sorted(set().union(*(set(df.index) for df in frames.values())))
    cash = float(starting_capital)
    positions = {ticker: {"units": 0.0, "cost": 0.0, "last_buy": None, "dip_count": 0,
                          "buy_count": 0} for ticker in frames}
    # Running per-ETF budgets: they never reset after a quiet month or a completed trade.
    # Monthly positive realised profit is shared across the selected ETF universe;
    # 50% raises the next initial-buy amount and 50% raises the averaging reserve.
    initial_buy_amounts = {ticker: float(initial_trade_amount) for ticker in frames}
    # User-entered Buy on Dip amount is the total reserve across four equal dip tranches.
    dip_buy_amounts = {ticker: float(buy_on_dip_total) / 4.0 for ticker in frames}
    monthly_realised_pnl = 0.0
    active_month = None
    compounding_log = []
    trades, daily = [], []
    for day in all_dates:
        this_month = pd.Timestamp(day).to_period("M")
        if active_month is None:
            active_month = this_month
        elif this_month != active_month:
            # Apply prior month's positive realised profit at the next month's start.
            # A month with no trades adds zero; existing running budgets carry forward.
            if monthly_realised_pnl > 0 and len(frames) > 0:
                per_etf_share = monthly_realised_pnl / len(frames)
                for ticker in frames:
                    initial_buy_amounts[ticker] += per_etf_share * 0.50
                    dip_buy_amounts[ticker] += (per_etf_share * 0.50) / 4.0
                compounding_log.append({"Month": str(active_month),
                                        "Net realised profit (₹)": monthly_realised_pnl,
                                        "Profit share per ETF (₹)": per_etf_share,
                                        "Next initial buy (₹)": initial_buy_amounts[next(iter(frames))],
                                        "Each dip buy (₹)": dip_buy_amounts[next(iter(frames))]})
            monthly_realised_pnl = 0.0
            active_month = this_month
        # Exit first, then consider new entries/dip purchases on this close.
        for ticker, hist in frames.items():
            if day not in hist.index:
                continue
            row = hist.loc[day]
            price = safe_num(row.get("Close"))
            if price is None or price <= 0:
                continue
            pos = positions[ticker]
            exited_today = False
            if pos["units"] > 0:
                avg_cost = pos["cost"] / pos["units"]
                if price >= avg_cost * 1.04:
                    proceeds = pos["units"] * price
                    pnl = proceeds - pos["cost"]
                    cash += proceeds
                    monthly_realised_pnl += pnl
                    trades.append({"Date": day, "ETF": ticker, "Action": "SELL ALL (4% target)",
                                   "Price (₹)": price, "Units": pos["units"], "Amount (₹)": proceeds,
                                   "Realised P&L (₹)": pnl, "Reason": "Price reached 4% above weighted average cost"})
                    positions[ticker] = {"units": 0.0, "cost": 0.0, "last_buy": None, "dip_count": 0,
                                         "buy_count": 0}
                    pos = positions[ticker]
                    exited_today = True
            if exited_today:
                continue
            if pos["units"] > 0 and pos["dip_count"] < 4 and pos["last_buy"] is not None:
                if price <= pos["last_buy"] * 0.95:
                    amount = min(dip_buy_amounts[ticker], cash)
                    units = amount / price if amount > 0 else 0
                    if units > 0:
                        cash -= amount; pos["units"] += units; pos["cost"] += amount
                        pos["last_buy"] = price; pos["dip_count"] += 1; pos["buy_count"] += 1
                        trades.append({"Date": day, "ETF": ticker, "Action": f"DIP BUY {pos['dip_count']}/4",
                                       "Price (₹)": price, "Units": units, "Amount (₹)": amount,
                                       "Realised P&L (₹)": 0.0, "Reason": "5% below previous buy price"})
            elif pos["units"] == 0 and bool(row.get("BUY_SIGNAL", False)):
                amount = min(initial_buy_amounts[ticker], cash)
                units = amount / price if amount > 0 else 0
                if units > 0:
                    cash -= amount; pos["units"] = units; pos["cost"] = amount
                    pos["last_buy"] = price; pos["buy_count"] = 1; pos["dip_count"] = 0
                    trades.append({"Date": day, "ETF": ticker, "Action": "INITIAL BUY", "Price (₹)": price,
                                   "Units": units, "Amount (₹)": amount, "Realised P&L (₹)": 0.0,
                                   "Conditions Passed": int(row.get("CONDITIONS_PASSED", 0)),
                                   "RSI >35": "PASS" if bool(row.get("COND_RSI", False)) else "FAIL",
                                   "MACD Bullish": "PASS" if bool(row.get("COND_MACD", False)) else "FAIL",
                                   "Volume >20k": "PASS" if bool(row.get("VOLUME_OK", False)) else "FAIL",
                                   "Reason": str(row.get("BUY_REASON", "Selected strategy buy signal"))})
        market_value = 0.0
        for ticker, hist in frames.items():
            pos = positions[ticker]
            if pos["units"] <= 0:
                continue
            prior = hist.loc[:day, "Close"].dropna()
            if not prior.empty:
                market_value += pos["units"] * float(prior.iloc[-1])
        daily.append({"Date": day, "Cash (₹)": cash, "Holdings (₹)": market_value,
                      "Portfolio Value (₹)": cash + market_value})

    open_rows = []
    for ticker, pos in positions.items():
        if pos["units"] > 0:
            hist = frames[ticker]
            last_price = float(hist["Close"].dropna().iloc[-1])
            avg_cost = pos["cost"] / pos["units"]
            open_rows.append({"ETF": ticker, "Units": pos["units"], "Average Cost (₹)": avg_cost,
                              "Last Close (₹)": last_price, "Unrealised P&L (₹)": pos["units"] * last_price - pos["cost"],
                              "Dip Buys Used": pos["dip_count"]})
    trade_df = pd.DataFrame(trades)
    compounding_df = pd.DataFrame(compounding_log)
    daily_df = pd.DataFrame(daily)
    open_df = pd.DataFrame(open_rows)
    # Per-ETF trade-cycle report. A cycle begins at INITIAL BUY and ends at SELL ALL.
    # Averaging buys remain executions within that cycle, not separate completed trades.
    execution_rows = []
    for ticker in frames:
        etf_trades = trade_df[trade_df["ETF"] == ticker].sort_values("Date") if not trade_df.empty else pd.DataFrame()
        initial_entries = int((etf_trades["Action"] == "INITIAL BUY").sum()) if not etf_trades.empty else 0
        dip_entries = int(etf_trades["Action"].astype(str).str.startswith("DIP BUY").sum()) if not etf_trades.empty else 0
        sell_mask = etf_trades["Action"].astype(str).str.startswith("SELL ALL") if not etf_trades.empty else pd.Series(dtype=bool)
        completed_exits = int(sell_mask.sum()) if not etf_trades.empty else 0
        profit_exits = completed_exits  # Every SELL ALL in this simulator is the +4% target exit.
        holding_days = []
        open_cycle_start = None
        if not etf_trades.empty:
            for _, event in etf_trades.iterrows():
                action = str(event["Action"])
                event_date = pd.Timestamp(event["Date"])
                if action == "INITIAL BUY":
                    open_cycle_start = event_date
                elif action.startswith("SELL ALL") and open_cycle_start is not None:
                    holding_days.append(max(0, (event_date - open_cycle_start).days))
                    open_cycle_start = None
        currently_open = bool(positions[ticker]["units"] > 0)
        realised_etf_pnl = float(etf_trades.loc[sell_mask, "Realised P&L (₹)"].sum()) if not etf_trades.empty else 0.0
        execution_rows.append({"ETF": ticker, "Completed trades (full exits)": completed_exits,
                               "4% profit-target exits": profit_exits,
                               "Initial BUY executions": initial_entries,
                               "5% dip / averaging triggers": dip_entries,
                               "Averaging BUY executions": dip_entries,
                               "Total BUY executions": initial_entries + dip_entries,
                               "Average holding days (completed trades)": round(float(np.mean(holding_days)), 1) if holding_days else 0.0,
                               "Realised P&L (₹)": realised_etf_pnl,
                               "Currently open position": "YES" if currently_open else "NO",
                               "Trade cycles incl. open position": completed_exits + int(currently_open)})
    execution_summary_df = pd.DataFrame(execution_rows)
    final_value = float(daily_df["Portfolio Value (₹)"].iloc[-1]) if not daily_df.empty else cash
    realised = float(trade_df.loc[trade_df["Action"].str.startswith("SELL"), "Realised P&L (₹)"].sum()) if not trade_df.empty else 0.0
    unrealised = float(open_df["Unrealised P&L (₹)"].sum()) if not open_df.empty else 0.0
    net_pnl = realised + unrealised
    # Reconcile ending equity to starting capital plus realised and unrealised P&L.
    # Keep cash + marked-to-market holdings as the authoritative portfolio value.
    reconciled_value = float(starting_capital) + net_pnl
    reconciliation_difference = final_value - reconciled_value
    return {"trades": trade_df, "daily": daily_df, "open": open_df, "execution_summary": execution_summary_df, "cash": cash,
            "compounding": compounding_df,
            "starting_capital": float(starting_capital), "final_value": final_value,
            "total_return": (final_value / starting_capital - 1) if starting_capital else 0.0,
            "realised_pnl": realised, "unrealised_pnl": unrealised, "net_pnl": net_pnl,
            "reconciliation_difference": reconciliation_difference,
            "symbols_requested": len(tickers), "symbols_tested": len(frames),
            "data_start": min(df.index.min() for df in frames.values()),
            "data_end": max(df.index.max() for df in frames.values()),
            "diagnostics": pd.DataFrame(diagnostics)}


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
    st.warning("Historical simulation only. Underlying-index confirmation, brokerage/taxes and MAPS integration are not included. Monthly positive realised profits are compounded into running per-ETF buy budgets; months without trades do not reset those budgets.")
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
                                     value=200000, step=10000, key="etf_bt_capital")
    amount_col1, amount_col2 = st.columns(2)
    with amount_col1:
        initial_trade_amount = st.number_input("Initial trade amount per ETF (₹)", min_value=100, max_value=1000000, value=3000, step=500, key="etf_initial_trade_amount")
    with amount_col2:
        buy_on_dip_total = st.number_input("Total Buy on Dip reserve per ETF (₹)", min_value=100, max_value=1000000, value=500, step=100, key="etf_buy_on_dip_total")
    st.caption(f"Each of the 4 dip buys starts with ₹{buy_on_dip_total / 4:,.2f}. Monthly positive realised profit is split 50:50: half increases principal/initial-buy budget, half increases the dip reserve and is divided equally across 4 dip levels.")
    st.markdown("**Rules used in this preliminary test**")
    st.markdown("\n".join([
        f"- Initial simulated buy starts at the user-entered ₹{initial_trade_amount:,.2f} per ETF; its running amount increases through compounding.",
        "- Entry: both remaining technical conditions must pass on the same session (2 of 2).",
        "- Condition 1: RSI (14) greater than 35.",
        "- Condition 2: MACD line above its Signal Line.",
        "- Additional mandatory liquidity filter: current day's traded volume must be greater than 20,000 units.",
        f"- Buy on Dip reserve starts at ₹{buy_on_dip_total:,.2f} per ETF, split equally across four 5% dip buys (₹{buy_on_dip_total / 4:,.2f} each); its running amount also compounds.",
        "- Monthly positive realised profit is divided across selected ETFs: 50% increases principal/initial-buy budget and 50% increases Buy on Dip reserve, split equally across four dip levels.",
        "- No-trade months do not reset budgets; compounding carries forward and repeated re-entries use the latest running amount.",
        "- Exit: sell the full simulated holding when price reaches 4% above weighted average cost.",
        "- Every INITIAL BUY card shows PASS/FAIL for RSI >35 and MACD bullish, plus the 2/2 count and volume filter.",
        "- Shared cash balance: simulated purchases cannot exceed available cash."
    ]))
    if st.button("▶ Run Historical Backtest", type="primary", use_container_width=True, key="run_etf_algo_backtest"):
        if bt_start >= bt_end:
            st.error("Start date must be earlier than end date.")
        elif not selected_symbols:
            st.error("Please select at least one ETF.")
        else:
            with st.spinner("Downloading historical ETF data and simulating the strategy..."):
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
            st.caption(f"Strategy: {strategy_mode} · Data window: {pd.Timestamp(result['data_start']).date()} to {pd.Timestamp(result['data_end']).date()} · ETFs requested: {result['symbols_requested']} · ETFs with usable history: {result['symbols_tested']}")
            if isinstance(result.get("diagnostics"), pd.DataFrame) and not result["diagnostics"].empty:
                with st.expander("Why are there zero trades? — ETF-wise diagnostics", expanded=result["trades"].empty):
                    st.dataframe(result["diagnostics"], use_container_width=True, hide_index=True)
            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("Starting capital", f"₹{result['starting_capital']:,.0f}")
            k2.metric("Final portfolio value", f"₹{result['final_value']:,.0f}")
            k3.metric("Total return", f"{result['total_return']*100:.2f}%")
            k4.metric("Realised P&L", f"₹{result['realised_pnl']:,.0f}")
            k5.metric("Unrealised P&L", f"₹{result['unrealised_pnl']:,.0f}")
            st.caption(f"P&L reconciliation: Realised ₹{result['realised_pnl']:,.2f} + Unrealised ₹{result['unrealised_pnl']:,.2f} = Net P&L ₹{result['net_pnl']:,.2f}. Final value = Starting capital + Net P&L. Reconciliation difference: ₹{result['reconciliation_difference']:,.2f}.")
            if isinstance(result.get("diagnostics"), pd.DataFrame) and not result["diagnostics"].empty:
                st.markdown("### Condition trigger counts")
                st.caption("Each count is the number of historical trading sessions on which that individual condition was true, shown ETF-wise. These are condition triggers, not completed buy orders.")
                trigger_cols = [c for c in ["ETF", "Rows", "RSI >35", "MACD bullish", "Days with both conditions (2/2)", "Daily volume >20k", "Buy signals after volume filter"] if c in result["diagnostics"].columns]
                if trigger_cols:
                    st.dataframe(result["diagnostics"][trigger_cols], use_container_width=True, hide_index=True)
            if not result.get("execution_summary", pd.DataFrame()).empty:
                st.markdown("### ETF-wise trade execution count")
                st.caption("Har completed trade ek INITIAL BUY se shuru hokar 4% target par full SELL tak count hota hai. 5% dip buys alag executions hain, completed trades nahi. Holding days calendar days mein hain.")
                st.dataframe(result["execution_summary"].style.format({"Realised P&L (₹)": "₹{:,.2f}"}), use_container_width=True, hide_index=True)
            if not result["daily"].empty:
                chart = result["daily"].set_index("Date")[["Portfolio Value (₹)"]]
                st.markdown("### Portfolio value over time")
                st.line_chart(chart, height=260)
            if not result["open"].empty:
                st.markdown("### Open simulated positions")
                st.dataframe(result["open"].style.format({"Units":"{:.4f}", "Average Cost (₹)":"₹{:,.2f}", "Last Close (₹)":"₹{:,.2f}", "Unrealised P&L (₹)":"₹{:,.2f}"}), use_container_width=True, hide_index=True)
            else:
                st.info("No open simulated positions at the end of this test period.")
            st.markdown("### BUY signal cards — two-condition breakdown")
            if not result["trades"].empty and "Conditions Passed" in result["trades"].columns:
                buy_cards = result["trades"].loc[result["trades"]["Action"] == "INITIAL BUY"].sort_values("Date", ascending=False)
                if buy_cards.empty:
                    st.info("No INITIAL BUY signals occurred in this test period, so there are no condition cards to show.")
                else:
                    for _, buy in buy_cards.head(30).iterrows():
                        with st.container(border=True):
                            st.markdown(f"**{buy['ETF']}** · {pd.Timestamp(buy['Date']).date()} · ₹{float(buy['Price (₹)']):,.2f}")
                            st.markdown(f"**{int(buy['Conditions Passed'])}/2 conditions passed** · Volume filter: **{buy.get('Volume >20k', 'PASS')}**")
                            c1, c2 = st.columns(2)
                            for col, label, key in ((c1, "RSI >35", "RSI >35"), (c2, "MACD bullish", "MACD Bullish")):
                                status = buy.get(key, "FAIL")
                                col.success(label + " · PASS") if status == "PASS" else col.error(label + " · FAIL")
            else:
                st.info("Run a backtest to see condition-wise BUY cards.")
            st.markdown("### Simulated transaction log")
            if not result["trades"].empty:
                st.dataframe(result["trades"].style.format({"Price (₹)":"₹{:,.2f}", "Units":"{:.4f}", "Amount (₹)":"₹{:,.2f}", "Realised P&L (₹)":"₹{:,.2f}"}), use_container_width=True, hide_index=True)
                st.download_button("Download backtest transactions (CSV)", result["trades"].to_csv(index=False).encode("utf-8"), "etf_algo_backtest_trades.csv", "text/csv", key="download_etf_algo_trades")
            if not result.get("compounding", pd.DataFrame()).empty:
                st.markdown("### Monthly compounding log")
                st.dataframe(result["compounding"].style.format({"Net realised profit (₹)":"₹{:,.2f}", "Profit share per ETF (₹)":"₹{:,.2f}", "Next initial buy (₹)":"₹{:,.2f}", "Each dip buy (₹)":"₹{:,.2f}"}), use_container_width=True, hide_index=True)
            else:
                st.info("No simulated trades occurred. This may mean both technical conditions did not pass together, the volume filter failed, or data was incomplete.")
            st.caption("Important: This is a simplified historical simulation using daily closing prices. It does not model intraday execution, bid–ask spread, slippage, brokerage, taxes or corporate actions beyond adjusted prices. Monthly compounding uses positive realised P&L only and is applied from the following month. Historical results do not predict future performance.")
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
