"""
Rule-based "AI Classification" engine.

This is a keyword/regex classifier - no external AI API, no cost, works the
moment you install requirements.txt. It is deliberately transparent (every
decision comes from a keyword list below) so you can tune it as you watch it
work on real headlines. It fills in the same fields the design PDF asked for:

    category          -> the news "theme" tag (Fraud, RBI, SEBI, Management, ...)
    event_type        -> the AI-classification nature-of-event
                         (Regulatory / Management / Accounting / Legal / Macro /
                          Global / Natural Disaster / Sentiment)
    severity          -> Critical / High / Medium / Low
    temp_structural   -> Temporary / Structural / Needs Review
    opportunity_score -> 0-100

Upgrade path (V2+): if you want real LLM-based classification instead of
keywords, swap out `classify()` for a call to the Claude API (or any LLM) -
keep the same return shape so nothing else in the app has to change.
"""

import re

CATEGORY_KEYWORDS = {
    "Fraud":          ["fraud", "forgery", "scam", "embezzle", "siphon", "unaccounted", "fir ", "cbi"],
    "Court":          ["supreme court", "high court", "tribunal", "court order", "litigation", "lawsuit"],
    "RBI":            ["rbi", "reserve bank of india"],
    "SEBI":           ["sebi"],
    "Government":     ["government", "ministry", "govt ", "policy", "subsidy cut", "pib"],
    "Management":     ["ceo", "cfo", " md ", "chairman", "director", "resign", "resignation", "exit",
                        "step down", "steps down", "stepped down", "steps aside", "stepping down",
                        "quits", "sacked", "sacks", "terminated", "removed as", "ousted", "ouster",
                        "shown the door", "successor", "reappointment", "whistle-blower", "whistleblower"],
    "Promoter":       ["promoter", "family feud", "family dispute", "promoter dispute", "promoter feud",
                        "promoter pledge", "pledged shares", "shares pledged", "promoter stake sale",
                        "promoter exit", "promoter arrested", "promoter held", "promoter raid"],
    "Weather":        ["cyclone", "flood", "drought", "monsoon", "rainfall", "heatwave"],
    "Water":          ["water shortage", "reservoir"],
    "Gold":           ["gold price", "gold import"],
    "Oil":            ["crude oil", "oil price", "opec"],
    "Defence":        ["defence", "military", "army", "navy", "air force", "border tension"],
    "Railway":        ["railway", "train derail", "rail accident"],
    "Semiconductor":  ["semiconductor", "chip shortage", "foundry"],
    "Banking":        ["bank", "npa", "bad loan", "derivative", "deposit"],
    "Pharma":         ["usfda", "drug", "pharma", "clinical trial", "recall", "production shutdown"],
    "Auto":           ["auto ", "vehicle", "electric vehicle", " ev "],
    "Chemical":       ["chemical", "plant fire", "blast", "explosion"],
    "IT":             ["it services", "outsourcing"],
    "Realty":         ["real estate", "realty", "property"],
    "Infrastructure": ["infrastructure", "project delay", "order cancel"],
    "Ports":          [" port ", " ports ", "port congestion", "shipping"],
    "Tariff":         ["tariff", "import duty", "export duty", "trade war"],
    "Election":       ["election", "poll result"],
    "Inflation":      ["inflation", "cpi ", "wpi "],
    "Commodity":      ["commodity", "copper price", "steel price"],
    "Security":       ["bomb threat", "hoax", "hijack", "terror"],
}

# order matters: first match wins for event_type
EVENT_TYPE_RULES = [
    ("Accounting",      ["accounting", "derivative", "discrepanc", "restate", "understated", "overstated",
                          "unaccounted", "irregularit"]),
    ("Legal",           ["fraud", "forgery", "fir ", "cbi", "supreme court", "high court", "tribunal",
                          "court order", "lawsuit", "litigation", " ban ", "banned", "banning", "bans ",
                          "ban on", "probe"]),
    ("Regulatory",      ["rbi ", "sebi", "halts", "halt ", "license cancel", "regulator", "market coupling"]),
    ("Management",      ["ceo", "cfo", " md ", "chairman", "director", "resign", "resignation", "exit",
                          "step down", "steps down", "stepped down", "steps aside", "stepping down",
                          "quits", "sacked", "sacks", "terminated", "removed as", "ousted", "ouster",
                          "shown the door", "successor", "reappointment", "whistle-blower", "whistleblower",
                          "promoter", "family feud", "family dispute", "promoter dispute", "promoter feud",
                          "promoter pledge", "pledged shares", "shares pledged", "promoter stake sale",
                          "promoter exit", "promoter arrested", "promoter held", "promoter raid"]),
    ("Natural Disaster",["fire", "flood", "cyclone", "earthquake", "blast", "explosion"]),
    ("Global",          ["fed ", "federal reserve", "war ", "recession", "covid", "lockdown", "global"]),
    ("Macro",           ["interest rate", "crude oil", "tariff", "gdp", "inflation", "circuit"]),
]

SEVERITY_WORDS_HIGH = ["crash", "crashes", "plunge", "plunges", "tank", "tanks", "tanked", "slump", "collapse",
                       "crumble", "crumbles"]
SEVERITY_WORDS_MED = ["slide", "slides", "fall", "falls", "dip", "dips", "decline", "declines", "drop", "drops"]

# A percentage alone doesn't tell you direction - "shares rally 8%" and
# "shares crash 8%" both contain "8%", but only one is bad news. Without this
# check, a genuine RALLY headline was getting "High"/"Critical" severity
# just because a big number appeared in it (found via real examples: Vedanta,
# Eternal, and Cupid rally stories all got mis-flagged this way). If a rise
# word appears and NO decline word appears anywhere in the text, treat it as
# not-bad-news regardless of the percentage size.
RISE_WORDS = ["rally", "rallies", "rallied", "rise", "rises", "risen", "rising",
              "gain", "gains", "gained", "gaining", "jump", "jumps", "jumped",
              "soar", "soars", "soared", "surge", "surges", "surged",
              "climb", "climbs", "climbed", "rebound", "rebounds", "rebounded",
              "recover", "recovers", "recovered", "recovery"]

STRUCTURAL_CATEGORIES = {"Fraud", "Court"}
STRUCTURAL_EVENT_TYPES = {"Accounting", "Legal"}
TEMPORARY_EVENT_TYPES = {"Sentiment", "Global", "Macro"}
TEMPORARY_CATEGORIES = {"Security", "Weather"}


def _find_percent(text):
    m = re.search(r"(\d{1,3}(?:\.\d+)?)\s?(?:%|per\s?cent|percent)", text)
    return float(m.group(1)) if m else None


def _match_any(text, keywords):
    return any(k in text for k in keywords)


def classify(headline: str, summary: str = ""):
    # padded with a leading/trailing space so " keyword " style entries can
    # also match when the keyword sits at the very start/end of the text
    text = f" {headline} {summary} ".lower()

    # --- category (theme tag) ---
    category = "General"
    for cat, kws in CATEGORY_KEYWORDS.items():
        if _match_any(text, kws):
            category = cat
            break

    # --- event_type (AI classification / nature of event) ---
    event_type = "Sentiment"
    for etype, kws in EVENT_TYPE_RULES:
        if _match_any(text, kws):
            event_type = etype
            break

    # --- severity ---
    has_decline_word = _match_any(text, SEVERITY_WORDS_HIGH) or _match_any(text, SEVERITY_WORDS_MED)
    is_rise_only = _match_any(text, RISE_WORDS) and not has_decline_word

    pct = _find_percent(text)
    if is_rise_only:
        # A rally/gain/rebound with no fall/crash/decline word anywhere in
        # the text - not bad news, regardless of how big the percentage is.
        severity = "Low"
    elif pct is not None:
        if pct >= 15:
            severity = "Critical"
        elif pct >= 8:
            severity = "High"
        elif pct >= 3:
            severity = "Medium"
        else:
            severity = "Low"
    elif _match_any(text, SEVERITY_WORDS_HIGH):
        severity = "High"
    elif _match_any(text, SEVERITY_WORDS_MED):
        severity = "Medium"
    else:
        severity = "Low"

    # bump categories that are inherently serious even without an explicit %
    if category in ("Fraud",) and severity in ("Low", "Medium"):
        severity = "High"

    # --- temporary vs structural ---
    if category in STRUCTURAL_CATEGORIES or event_type in STRUCTURAL_EVENT_TYPES:
        temp_structural = "Structural"
    elif category in TEMPORARY_CATEGORIES or event_type in TEMPORARY_EVENT_TYPES:
        temp_structural = "Temporary"
    elif event_type == "Management":
        temp_structural = "Needs Review"
    else:
        temp_structural = "Needs Review"

    # --- opportunity score /100 ---
    score = 50
    score += {"Critical": 25, "High": 15, "Medium": 5, "Low": 0}[severity]
    score += {"Temporary": 20, "Needs Review": 0, "Structural": -20}[temp_structural]
    if category in ("Fraud", "Court"):
        score -= 15
    if event_type == "Accounting":
        score -= 15
    if category in ("Security", "Weather"):
        score += 10
    if event_type in ("Global", "Macro"):
        score += 5
    score = max(0, min(100, score))

    return {
        "category": category,
        "event_type": event_type,
        "severity": severity,
        "temp_structural": temp_structural,
        "opportunity_score": score,
    }
