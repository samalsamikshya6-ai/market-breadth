"""
Bad News / Event-Opportunity Dashboard - Flask backend.

Run:
    python app.py
Then open http://127.0.0.1:5000 in your browser.

Routes
------
GET  /                    dashboard page
GET  /backtest            historical events / backtest page
GET  /api/news            JSON list of live news (supports filters)
GET  /api/news/<id>       JSON detail of one news item
POST /api/news/<id>/status  update the Status column (New/Reviewed/Traded/Ignored)
GET  /api/stats           header stats (total/critical/high/today)
GET  /api/filters         distinct values for the filter dropdowns
POST /api/scan            runs the scanner right now
GET  /api/events          historical backtest events
GET  /api/events/<sym>    price history for one ticker (for charting)
GET  /api/companies       company master list
"""

import datetime
import json

from flask import Flask, Response, jsonify, render_template, request

import db
import market_stage
import scanner
import sector_indices
from companies import COMPANIES

app = Flask(__name__)


@app.before_request
def _ensure_db():
    db.init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/backtest")
def backtest_page():
    return render_template("backtest.html")


@app.route("/strategy")
def strategy_page():
    return render_template("strategy.html")


@app.route("/export")
def export_snapshot():
    """Downloads the whole Backtest page as ONE self-contained HTML file
    (data + interactive charts embedded) that can be shared with anyone -
    they just open it in a browser, nothing else needed."""
    import export_backtest
    html = export_backtest.build_html()
    fname = f"backtest_snapshot_{datetime.date.today().isoformat()}.html"
    return Response(html, mimetype="text/html",
                    headers={"Content-Disposition": f"attachment; filename={fname}"})


@app.route("/api/checklists")
def api_checklists():
    return jsonify(db.list_strategy_checklists())


@app.route("/api/checklist/<int:event_id>", methods=["GET", "POST"])
def api_checklist(event_id):
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        db.save_strategy_checklist(
            event_id, json.dumps(data),
            datetime.datetime.now().isoformat(timespec="seconds"),
        )
        return jsonify({"ok": True})
    row = db.get_strategy_checklist(event_id)
    if not row:
        return jsonify({"data": None, "updated_at": None})
    return jsonify({"data": json.loads(row["data"] or "{}"), "updated_at": row["updated_at"]})


@app.route("/api/news")
def api_news():
    filters = {k: request.args.get(k) for k in
               ("date", "date_from", "date_to", "sector", "company", "event_type",
                "source", "severity", "status", "q")}
    return jsonify(db.query_news(filters))


@app.route("/api/news/<int:news_id>")
def api_news_detail(news_id):
    item = db.get_news_by_id(news_id)
    if not item:
        return jsonify({"error": "not found"}), 404
    return jsonify(item)


@app.route("/api/news/<int:news_id>/status", methods=["POST"])
def api_update_status(news_id):
    status = (request.json or {}).get("status", "New")
    db.update_news_status(news_id, status)
    return jsonify({"ok": True})


@app.route("/api/news/<int:news_id>", methods=["DELETE"])
def api_delete_news(news_id):
    db.delete_news(news_id)
    return jsonify({"ok": True})


@app.route("/api/stats")
def api_stats():
    return jsonify(db.get_stats())


@app.route("/api/filters")
def api_filters():
    return jsonify(db.get_filter_options())


@app.route("/api/scan", methods=["POST"])
def api_scan():
    body = request.get_json(silent=True) or {}
    # mode="all" -> All News (every tracked-stock headline, good/bad/neutral,
    # with a real price-reaction %); anything else -> Bad News Only (default)
    bad_news_only = body.get("mode") != "all"
    result = scanner.run_scan(bad_news_only=bad_news_only)
    return jsonify(result)


@app.route("/api/events")
def api_events():
    # each event row gets a "market_stage" dict (the stock's Weinstein stage,
    # the Nifty 50's stage, price action into the event) and a
    # "sector_context" dict (which sectors were strong/average/weak that day)
    events = market_stage.annotate_events(db.list_events())
    return jsonify(sector_indices.annotate_events(events))


@app.route("/api/events/<int:event_id>", methods=["DELETE"])
def api_delete_event(event_id):
    db.delete_event(event_id)
    return jsonify({"ok": True})


@app.route("/api/events/<int:event_id>/notes", methods=["POST"])
def api_update_event_notes(event_id):
    notes = (request.json or {}).get("notes", "")
    db.update_event_notes(event_id, notes)
    return jsonify({"ok": True})


@app.route("/api/events/<yf_symbol>")
def api_event_prices(yf_symbol):
    return jsonify(db.get_price_history(yf_symbol))


@app.route("/api/stages/<path:yf_symbol>")
def api_stages(yf_symbol):
    """Per-trading-day Weinstein stage for one symbol - used by the chart
    modal to paint the colored regime bands behind the candles."""
    return jsonify(market_stage.get_stage_series(yf_symbol))


@app.route("/api/companies")
def api_companies():
    return jsonify(COMPANIES)


if __name__ == "__main__":
    db.init_db()
    # use_reloader=False: Flask's debug auto-reloader restarts the whole
    # server the instant ANY .py file in this folder changes - which
    # includes updates Claude writes into this project while the dashboard
    # is running. A restart mid-request drops the connection, and the
    # browser reports it as "Failed to fetch". Keeping debug=True still
    # gives helpful error pages; disabling the reloader just stops the
    # server from restarting itself unexpectedly during normal use.
    app.run(debug=True, port=5000, use_reloader=False)
