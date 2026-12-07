"""
Master list of companies the scanner knows about.
Used for: (1) matching a headline to a company + sector, (2) seeding the
historical backtest database, (3) populating filter dropdowns, (4) sector
spillover-watch lookups.

There are two tiers:

CURATED_COMPANIES  - the original hand-picked watchlist below. These have a
                     real `sector`, so they get spillover-watch peers and are
                     included in the price-drop report.
MASTER_COMPANIES   - the full NSE+BSE listed-company list (companies_master.py,
                     generated from your Combined_NSE_BSE_Equity.xlsx upload,
                     ~5,000 companies). These have no sector (not in that
                     file), so no spillover peers - but they ARE recognized
                     and tagged by the live scanner, giving near-market-wide
                     name coverage instead of just the curated watchlist.

Add your own watchlist stocks to CURATED_COMPANIES any time - just append a
dict with the same keys. `yf_symbol` is the Yahoo Finance ticker used by
price_history.py to pull up to 20 years of daily OHLC data (NSE tickers use a
".NS" suffix, BSE-only tickers use the numeric BSE code + ".BO").
"""

import re

from companies_master import MASTER_COMPANIES

CURATED_COMPANIES = [
    {"symbol": "PNBHOUSING", "name": "PNB Housing Finance",              "sector": "NBFC / Housing Finance", "yf_symbol": "PNBHOUSING.NS", "aliases": ["PNB Housing"]},
    {"symbol": "SAMMAANCAP", "name": "Sammaan Capital",                  "sector": "NBFC / Housing Finance", "yf_symbol": "SAMMAANCAP.NS"},
    {"symbol": "GRASIM",     "name": "Grasim Industries",                "sector": "Diversified / Cement",   "yf_symbol": "GRASIM.NS"},
    {"symbol": "INDUSINDBK", "name": "IndusInd Bank",                    "sector": "Banking",                 "yf_symbol": "INDUSINDBK.NS", "aliases": ["IndusInd"]},
    {"symbol": "ADANIENT",   "name": "Adani Enterprises",                "sector": "Diversified / Conglomerate","yf_symbol": "ADANIENT.NS"},
    {"symbol": "NIFTY50",    "name": "Nifty 50 Index",                   "sector": "Index",                   "yf_symbol": "^NSEI"},
    {"symbol": "OLAELEC",    "name": "Ola Electric Mobility",            "sector": "Automobile / EV",         "yf_symbol": "OLAELEC.NS"},
    {"symbol": "INDIGO",     "name": "InterGlobe Aviation (IndiGo)",      "sector": "Aviation",                "yf_symbol": "INDIGO.NS"},
    {"symbol": "IEX",        "name": "Indian Energy Exchange",           "sector": "Power Exchange",          "yf_symbol": "IEX.NS"},
    {"symbol": "POLYCAB",    "name": "Polycab India",                    "sector": "Cables & Wires",          "yf_symbol": "POLYCAB.NS"},
    {"symbol": "IDFCFIRSTB", "name": "IDFC First Bank",                  "sector": "Banking",                 "yf_symbol": "IDFCFIRSTB.NS"},
    {"symbol": "ABSLAMC",    "name": "Aditya Birla Sun Life AMC",        "sector": "Asset Management",        "yf_symbol": "ABSLAMC.NS"},
    {"symbol": "RRKABEL",    "name": "RR Kabel",                         "sector": "Cables & Wires",          "yf_symbol": "RRKABEL.NS"},
    {"symbol": "KEI",        "name": "KEI Industries",                   "sector": "Cables & Wires",          "yf_symbol": "KEI.NS"},
    {"symbol": "HAVELLS",    "name": "Havells India",                    "sector": "Consumer Electricals",    "yf_symbol": "HAVELLS.NS"},
    {"symbol": "OLECTRA",    "name": "Olectra Greentech",                "sector": "Automobile / EV",         "yf_symbol": "OLECTRA.NS"},
    {"symbol": "PAYTM",      "name": "One97 Communications (Paytm)",     "sector": "Fintech",                 "yf_symbol": "PAYTM.NS"},
    {"symbol": "GLAND",      "name": "Gland Pharma",                     "sector": "Pharmaceuticals",         "yf_symbol": "GLAND.NS"},
    {"symbol": "DEEPAKNTR",  "name": "Deepak Nitrite",                   "sector": "Chemicals",               "yf_symbol": "DEEPAKNTR.NS"},
    {"symbol": "INFY",       "name": "Infosys",                          "sector": "IT Services",             "yf_symbol": "INFY.NS"},
    {"symbol": "CGPOWER",    "name": "CG Power and Industrial Solutions","sector": "Power Equipment",         "yf_symbol": "CGPOWER.NS", "aliases": ["CG Power"]},
    {"symbol": "PNB",        "name": "Punjab National Bank",             "sector": "Banking",                 "yf_symbol": "PNB.NS"},
    {"symbol": "IDEA",       "name": "Vodafone Idea",                    "sector": "Telecom",                 "yf_symbol": "IDEA.NS"},
    {"symbol": "TARIL",      "name": "Transformers and Rectifiers (India)","sector": "Power Equipment",       "yf_symbol": "TARIL.NS"},
    {"symbol": "SOUTHBANK",  "name": "South Indian Bank",                "sector": "Banking",                 "yf_symbol": "SOUTHBANK.NS"},
    {"symbol": "VEDL",       "name": "Vedanta",                          "sector": "Metals & Mining",         "yf_symbol": "VEDL.NS"},

    # Extra well-known peers added so sector spillover-flagging has something
    # to point to even for sectors that only had one watchlist stock above.
    # Add/remove freely - these don't affect the historical seed events.
    {"symbol": "HDFCBANK",   "name": "HDFC Bank",                       "sector": "Banking",                 "yf_symbol": "HDFCBANK.NS"},
    {"symbol": "ICICIBANK",  "name": "ICICI Bank",                      "sector": "Banking",                 "yf_symbol": "ICICIBANK.NS"},
    {"symbol": "SBIN",       "name": "State Bank of India",              "sector": "Banking",                 "yf_symbol": "SBIN.NS"},
    {"symbol": "SPICEJET",   "name": "SpiceJet",                        "sector": "Aviation",                "yf_symbol": "SPICEJET.NS"},
    {"symbol": "TCS",        "name": "Tata Consultancy Services",       "sector": "IT Services",             "yf_symbol": "TCS.NS"},
    {"symbol": "WIPRO",      "name": "Wipro",                           "sector": "IT Services",             "yf_symbol": "WIPRO.NS"},
    {"symbol": "HCLTECH",    "name": "HCLTech",                         "sector": "IT Services",             "yf_symbol": "HCLTECH.NS"},
    {"symbol": "SUNPHARMA",  "name": "Sun Pharmaceutical Industries",   "sector": "Pharmaceuticals",         "yf_symbol": "SUNPHARMA.NS"},
    {"symbol": "CIPLA",      "name": "Cipla",                           "sector": "Pharmaceuticals",         "yf_symbol": "CIPLA.NS"},
    {"symbol": "BHARTIARTL", "name": "Bharti Airtel",                   "sector": "Telecom",                 "yf_symbol": "BHARTIARTL.NS"},
    {"symbol": "TATASTEEL",  "name": "Tata Steel",                      "sector": "Metals & Mining",         "yf_symbol": "TATASTEEL.NS"},
    {"symbol": "HINDALCO",   "name": "Hindalco Industries",             "sector": "Metals & Mining",         "yf_symbol": "HINDALCO.NS"},
    {"symbol": "POLICYBZR",  "name": "PB Fintech (Policybazaar)",       "sector": "Fintech",                 "yf_symbol": "POLICYBZR.NS"},
    {"symbol": "HDFCAMC",    "name": "HDFC Asset Management Company",   "sector": "Asset Management",        "yf_symbol": "HDFCAMC.NS"},
    {"symbol": "NAM-INDIA",  "name": "Nippon Life India Asset Management","sector": "Asset Management",       "yf_symbol": "NAM-INDIA.NS"},
    {"symbol": "RELIANCE",   "name": "Reliance Industries",             "sector": "Diversified / Conglomerate","yf_symbol": "RELIANCE.NS"},
    {"symbol": "ULTRACEMCO", "name": "UltraTech Cement",                "sector": "Diversified / Cement",    "yf_symbol": "ULTRACEMCO.NS"},
    {"symbol": "ACC",        "name": "ACC Limited",                     "sector": "Diversified / Cement",    "yf_symbol": "ACC.NS"},
    {"symbol": "AMBUJACEM",  "name": "Ambuja Cements",                  "sector": "Diversified / Cement",    "yf_symbol": "AMBUJACEM.NS"},

    # Added after user feedback that recent real stories (CG Power + Hitachi
    # Energy China-policy news, Mumbai water-shortage/real-estate impact,
    # jewelry-demand news) weren't being matched - these sectors had zero
    # companies tracked before. Ticker "POWERINDIA" for Hitachi Energy India
    # is best-effort (formerly ABB Power Products & Systems India, renamed
    # after the Hitachi Energy stake acquisition) - verify on nseindia.com
    # and fix here if yfinance returns no data for it.
    {"symbol": "POWERINDIA", "name": "Hitachi Energy India",            "sector": "Power Equipment",          "yf_symbol": "POWERINDIA.NS", "aliases": ["Hitachi Energy"]},
    {"symbol": "DLF",        "name": "DLF Limited",                     "sector": "Real Estate",              "yf_symbol": "DLF.NS"},
    {"symbol": "GODREJPROP", "name": "Godrej Properties",                "sector": "Real Estate",              "yf_symbol": "GODREJPROP.NS"},
    {"symbol": "OBEROIRLTY", "name": "Oberoi Realty",                    "sector": "Real Estate",              "yf_symbol": "OBEROIRLTY.NS"},
    {"symbol": "PRESTIGE",   "name": "Prestige Estates Projects",        "sector": "Real Estate",              "yf_symbol": "PRESTIGE.NS"},
    {"symbol": "SOBHA",      "name": "Sobha Limited",                    "sector": "Real Estate",              "yf_symbol": "SOBHA.NS"},
    {"symbol": "LODHA",      "name": "Macrotech Developers",             "sector": "Real Estate",              "yf_symbol": "LODHA.NS",  "aliases": ["Lodha", "Lodha Developers"]},
    {"symbol": "TITAN",      "name": "Titan Company",                    "sector": "Jewelry / Gold",           "yf_symbol": "TITAN.NS"},
    {"symbol": "KALYANKJIL", "name": "Kalyan Jewellers India",           "sector": "Jewelry / Gold",           "yf_symbol": "KALYANKJIL.NS"},
    {"symbol": "PCJEWELLER", "name": "PC Jeweller",                      "sector": "Jewelry / Gold",           "yf_symbol": "PCJEWELLER.NS"},
    {"symbol": "SENCO",      "name": "Senco Gold",                       "sector": "Jewelry / Gold",           "yf_symbol": "SENCO.NS"},

    # Added for the 20-year historical bad-news research pass - well-known
    # past events (fraud/promoter/regulatory shocks) needed these companies
    # in the watchlist so they get a sector + are seedable in seed_events.py.
    {"symbol": "YESBANK",    "name": "Yes Bank",                        "sector": "Banking",                 "yf_symbol": "YESBANK.NS"},
    {"symbol": "ZEEL",       "name": "Zee Entertainment Enterprises",    "sector": "Media & Entertainment",   "yf_symbol": "ZEEL.NS", "aliases": ["Zee Entertainment", "Zee"]},
    {"symbol": "FORTIS",     "name": "Fortis Healthcare",                "sector": "Healthcare / Hospitals",  "yf_symbol": "FORTIS.NS"},
    {"symbol": "ADANIPORTS", "name": "Adani Ports and Special Economic Zone", "sector": "Diversified / Conglomerate", "yf_symbol": "ADANIPORTS.NS", "aliases": ["Adani Ports"]},
    {"symbol": "ASHOKLEY",   "name": "Ashok Leyland",                    "sector": "Automobile / Commercial Vehicles", "yf_symbol": "ASHOKLEY.NS", "aliases": ["Ashok Leyland"]},
]

# Merge in the full NSE+BSE master list - curated entries win on symbol clashes
# (they carry sector/alias info the master list doesn't have).
#
# Mutual-fund / ETF scheme entries are EXCLUDED entirely (found during a
# self-audit, 2026-07-09). The uploaded master list includes ~240 mutual
# fund scheme rows (Mirae Asset, HDFC, SBI, ICICI Prudential, Motilal Oswal,
# etc.) that all share one generic name per fund house (e.g. every single
# Mirae Asset scheme is named just "Mirae Asset Mutual Fund" in the sheet)
# but each has its OWN short ticker symbol - and those symbols are very
# often plain English words used as fund-scheme shorthand: DIVIDEND, ENERGY,
# VALUE, METAL, INFRA, CONSUMER, HEALTHCARE, INTERNET, DEFENCE, and so on.
# match_company()'s last-resort symbol-regex fallback was matching these
# words wherever they appeared in a completely unrelated headline - e.g.
# "TCS announces interim DIVIDEND of Rs 12 per share" got matched to Mirae
# Asset Mutual Fund's "DIVIDEND"-symbol scheme instead of real TCS, because
# name-matching failed first (the headline doesn't say "Tata Consultancy
# Services") and the symbol fallback then hit "DIVIDEND" before it ever
# tried "TCS" (patterns are checked longest-symbol-first). Since a fund
# scheme has no operating-company "bad news" of its own, keeping these in
# the match list only ever produced false positives, never a true one - so
# they are dropped completely rather than patched around.
_curated_symbols = {c["symbol"] for c in CURATED_COMPANIES}
COMPANIES = CURATED_COMPANIES + [
    m for m in MASTER_COMPANIES
    if m["symbol"] not in _curated_symbols and "mutual fund" not in m["name"].lower()
]

BY_SYMBOL = {c["symbol"]: c for c in COMPANIES}


def get_related_companies(sector: str, exclude_symbol: str = None):
    """Other companies in the same sector - used to flag likely spillover
    ("if this NBFC had a fraud scare, keep an eye on these other NBFCs too").
    Only CURATED_COMPANIES carry a sector, so this only ever returns curated
    peers (master-list entries have sector=None and are skipped both as
    inputs and outputs here).
    """
    if not sector:
        return []
    return [c for c in COMPANIES if c["sector"] == sector and c["symbol"] != exclude_symbol]


# Pre-built once at import time (not per-call) since COMPANIES is static and
# now has ~5,000 entries - sorting/rebuilding this on every single headline
# match would be wasteful. Each entry is (matchable_text, company_dict);
# names and aliases are mixed together and sorted longest-first so a longer,
# more specific match (e.g. "PNB Housing Finance") always wins over a
# shorter one that happens to also be contained in the text.
_NAME_CANDIDATES = []
for _c in COMPANIES:
    _NAME_CANDIDATES.append((_c["name"], _c))
    for _alias in _c.get("aliases", []):
        _NAME_CANDIDATES.append((_alias, _c))
_NAME_CANDIDATES.sort(key=lambda pair: -len(pair[0]))
_NAME_CANDIDATES = [(text.lower(), c) for text, c in _NAME_CANDIDATES]

_SYMBOL_CANDIDATES = sorted(COMPANIES, key=lambda x: -len(x["symbol"]))
_SYMBOL_PATTERNS = [(re.compile(r"\b" + re.escape(c["symbol"].lower()) + r"\b"), c) for c in _SYMBOL_CANDIDATES]


def match_company(text: str):
    """Match a headline/summary against known companies. Returns the matching
    company dict, or None.

    Company *names* (and any short-form `aliases`, e.g. "CG Power" for "CG
    Power and Industrial Solutions") are checked first, longest text first, so
    e.g. 'PNB Housing Finance' wins over 'Punjab National Bank' even though
    the latter's symbol ("PNB") is a literal prefix of the former's name.
    Real headlines very often use a shortened public-facing name rather than
    the full registered company name or the exact NSE ticker - aliases exist
    to catch those ("CG Power", "Hitachi Energy", "IndusInd", "PNB Housing",
    "Paytm", etc.). Symbols are only used as a last-resort fallback, and only
    as a whole word (regex \\b boundaries) so a short ticker like "PNB" or
    "IEX" doesn't accidentally match inside an unrelated word.
    """
    if not text:
        return None
    lower = text.lower()

    for name_or_alias, c in _NAME_CANDIDATES:
        if name_or_alias in lower:
            return c

    for pattern, c in _SYMBOL_PATTERNS:
        if pattern.search(lower):
            return c

    return None
