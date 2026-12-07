"""
Best-effort BSE corporate-announcements source.

Like NSE, BSE does not publish a documented, stable public API - this uses
the same undocumented endpoint several open-source BSE scrapers rely on
(api.bseindia.com/BseIndiaAPI/api/AnnGetData). BSE can and does change this
without notice, and blocks obvious bot traffic, so - same as NSE - treat this
purely as a bonus source. If it stops returning anything, that's expected;
RSS is the reliable backbone of this scanner.
"""

import datetime
import requests

BASE = "https://api.bseindia.com/BseIndiaAPI/api/AnnGetData/w"

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://www.bseindia.com/corporates/ann.html",
}


def fetch_bse_announcements(timeout=10):
    items = []
    today = datetime.date.today()
    from_date = (today - datetime.timedelta(days=2)).strftime("%Y%m%d")
    to_date = today.strftime("%Y%m%d")
    params = {
        "pageno": 1, "strCat": -1, "strPrevDate": from_date, "strScrip": "",
        "strSearch": "P", "strToDate": to_date, "strType": "C",
    }
    try:
        resp = requests.get(BASE, headers=HEADERS, params=params, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        rows = data.get("Table", []) if isinstance(data, dict) else []
        for row in rows:
            headline = row.get("NEWSSUB") or row.get("HEADLINE") or ""
            company = row.get("SLONGNAME") or row.get("SCRIP_CD") or ""
            date_raw = row.get("News_submission_dt") or row.get("DissemDT") or ""
            date_str, time_str = _split_datetime(date_raw)
            if headline:
                items.append({
                    "source": "BSE Announcements",
                    "headline": f"{company}: {headline}".strip(": "),
                    "link": "https://www.bseindia.com/corporates/ann.html",
                    "summary": "",
                    "date": date_str,
                    "time": time_str,
                })
    except Exception as exc:
        print(f"[bse_source] BSE fetch skipped (blocked, unavailable, or endpoint changed): {exc}")
    return items


def _split_datetime(raw):
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y%m%d%H%M%S", "%Y-%m-%d %H:%M:%S"):
        try:
            dt = datetime.datetime.strptime(raw, fmt)
            return dt.date().isoformat(), dt.strftime("%H:%M:%S")
        except (ValueError, TypeError):
            continue
    now = datetime.datetime.now()
    return now.date().isoformat(), now.strftime("%H:%M:%S")
