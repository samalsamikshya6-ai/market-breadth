"""
One-time cleanup for the "matched wrong company" bug (now fixed at the
source in scanner.py - company matching used to check headline+summary
combined, and RSS summaries, especially from Economic Times, often carry
unrelated boilerplate that caused wrong matches, e.g. a Kalyan Jewellers
story getting tagged "Aditya Birla Sun Life Mutual Fund").

What it does:
  - Re-checks every news row and every Backtest event that has a company
    tagged: re-matches using the headline alone (the fixed logic). If the
    result disagrees with what's stored, the news row is corrected; the
    Backtest event is deleted (safer than guessing which fields to fix on a
    historical row).

Deliberately does NOT re-check severity/category/"is this really bad news"
- that would require running the live-scanner's keyword filter against
headlines that were manually researched and verified (CG Power, HDFC Bank,
IEX, Infosys, Ashok Leyland, etc.), and some of those legitimately don't
contain an exact trigger word (e.g. "market coupling" or "whistle-blower"
aren't in the bad-news keyword list) even though they're 100% real,
confirmed events - an earlier draft of this script tried that check and
would have wrongly deleted 2 of your verified events. If you spot a
correctly-matched-but-wrongly-classified row (e.g. a rally mislabeled as bad
news), use the Delete button on that specific row instead.

Safe to run more than once - it's a pure re-validation, not a one-way
destructive operation on anything that's actually correct.

Run:
    python cleanup_bad_matches.py
"""

import db
from companies import match_company, get_related_companies


def run():
    conn = db.get_conn()
    cur = conn.cursor()

    # --- news table ---
    news_rows = [dict(r) for r in cur.execute(
        "SELECT id, headline, company FROM news WHERE company IS NOT NULL"
    ).fetchall()]
    news_fixed = 0
    for row in news_rows:
        correct = match_company(row["headline"])
        correct_name = correct["name"] if correct else None
        if correct_name != row["company"]:
            related = get_related_companies(correct["sector"], correct["symbol"]) if correct else []
            related_str = ", ".join(c["name"] for c in related) if related else None
            cur.execute(
                "UPDATE news SET company = ?, sector = ?, related_stocks = ? WHERE id = ?",
                (correct_name, correct["sector"] if correct else None, related_str, row["id"]),
            )
            news_fixed += 1

    # --- events (backtest) table ---
    event_rows = [dict(r) for r in cur.execute(
        "SELECT id, headline, company FROM events"
    ).fetchall()]
    events_deleted = 0
    for row in event_rows:
        correct = match_company(row["headline"])
        correct_name = correct["name"] if correct else None
        if correct_name != row["company"]:
            cur.execute("DELETE FROM events WHERE id = ?", (row["id"],))
            events_deleted += 1

    conn.commit()
    conn.close()

    print(f"News rows checked: {len(news_rows)}, corrected: {news_fixed}")
    print(f"Backtest events checked: {len(event_rows)}, removed as bad matches: {events_deleted}")


if __name__ == "__main__":
    run()
