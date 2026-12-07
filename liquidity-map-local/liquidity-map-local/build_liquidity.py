#!/usr/bin/env python3
"""
Liquidity Map - local builder.

Fetches NSE end-of-day data, recomputes every figure on the dashboard and
writes a standalone HTML page. Python 3.8+, standard library only -- nothing
to pip install.

Usage:   python build_liquidity.py [--date DD-MM-YYYY] [--no-open] [--refetch]
"""
import csv, json, os, re, ssl, sys, time, datetime, statistics
import urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT  = os.path.join(HERE, "output")
ARCH = os.path.join(OUT, "archive")
TEMPLATE = os.path.join(HERE, "template.html")
MAPFILE  = os.path.join(HERE, "industry_map.json")

WINDOW = 21          # sessions in the "month" window
WEEK   = 6           # sessions in the "week" window
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36")

def log(*a):
    print(*a); sys.stdout.flush()

# ---------------------------------------------------------------- fetching
def fetch(url, dest, tries=3, pause=4):
    """Download url to dest. Returns True on success, False on 403/404."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/csv,text/plain,*/*",
        "Accept-Language": "en-US,en;q=0.9",
    })
    ctx = ssl.create_default_context()
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
                body = r.read()
            if len(body) < 200:
                raise IOError("suspiciously small response (%d bytes)" % len(body))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as fh:
                fh.write(body)
            return True
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return False          # holiday / not published
            last = e
        except Exception as e:
            last = e
        if i < tries - 1:
            time.sleep(pause)
    log("   ! failed: %s (%s)" % (url.rsplit('/', 1)[-1], last))
    return False

def bhav_url(d):  return ("https://nsearchives.nseindia.com/products/content/"
                          "sec_bhavdata_full_%s.csv" % d.strftime("%d%m%Y"))
def idx_url(d):   return ("https://nsearchives.nseindia.com/content/indices/"
                          "ind_close_all_%s.csv" % d.strftime("%d%m%Y"))

def bhav_path(d): return os.path.join(DATA, "sec_%s.csv" % d.strftime("%d%m%Y"))
def idx_path(d):  return os.path.join(DATA, "idx_%s.csv" % d.strftime("%d%m%Y"))

def first_data_date(path):
    """DATE1 of the first row -- guards against NSE serving a stale duplicate."""
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        rd = csv.DictReader(fh, skipinitialspace=True)
        for row in rd:
            return (row.get("DATE1") or "").strip()
    return ""

def collect_sessions(start, need):
    """Walk back from `start`, returning `need` real trading dates, newest last."""
    found, off = [], 0
    while len(found) < need and off < need * 3 + 20:
        d = start - datetime.timedelta(days=off); off += 1
        if d.weekday() >= 5:                      # Sat/Sun
            continue
        p = bhav_path(d)
        if not fetch(bhav_url(d), p):
            log("   holiday/absent  %s" % d.strftime("%d-%b-%Y")); continue
        want = d.strftime("%d-%b-%Y")
        got  = first_data_date(p)
        if got != want:                           # stale duplicate of a prior day
            log("   STALE  %s (file contains %s) - skipped" % (want, got))
            try: os.remove(p)
            except OSError: pass
            continue
        found.append(d)
        log("   ok  %s   (%d/%d)" % (want, len(found), need))
    found.reverse()
    return found

# ---------------------------------------------------------------- loading
def load_bhav(d):
    out = {}
    with open(bhav_path(d), newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh, skipinitialspace=True):
            if r.get("SERIES") != "EQ":
                continue
            try:
                out[r["SYMBOL"].strip()] = dict(
                    pc=float(r["PREV_CLOSE"]), cl=float(r["CLOSE_PRICE"]),
                    to=float(r["TURNOVER_LACS"]) / 100.0, dp=float(r["DELIV_PER"]))
            except (ValueError, KeyError):
                pass
    return out

def load_idx(d):
    out = {}
    with open(idx_path(d), newline="", encoding="utf-8", errors="replace") as fh:
        for r in csv.DictReader(fh):
            try:
                out[r["Index Name"].strip()] = dict(
                    cl=float(r["Closing Index Value"]), ch=float(r["Change(%)"]),
                    pe=r.get("P/E", "").strip(), pb=r.get("P/B", "").strip())
            except (ValueError, KeyError):
                pass
    return out

CONS_URLS = [
    ("c_total.csv", "https://niftyindices.com/IndexConstituent/ind_niftytotalmarket_list.csv"),
    ("c_micro.csv", "https://niftyindices.com/IndexConstituent/ind_niftymicrocap250_list.csv"),
    ("c_500.csv",   "https://niftyindices.com/IndexConstituent/ind_nifty500list.csv"),
]
SECTOR_SHORT = {
    "Automobile and Auto Components": "Auto & Components",
    "Fast Moving Consumer Goods": "FMCG",
    "Media Entertainment & Publication": "Media & Entertainment",
    "Oil Gas & Consumable Fuels": "Oil, Gas & Fuels",
}
PANEL_SHORT = {
    "Financial Services": "Financials", "Telecommunication": "Telecom",
    "Oil, Gas & Fuels": "Oil & Gas", "Auto & Components": "Auto",
    "Consumer Services": "Cons Services", "Information Technology": "IT",
    "Metals & Mining": "Metals", "Capital Goods": "Cap Goods",
    "Consumer Durables": "Cons Durables", "Media & Entertainment": "Media",
    "Construction Materials": "Cement", "Forest Materials": "Forest",
}
QMAP = [("IT","Nifty IT"),("Capital Markets","Nifty Capital Markets"),
 ("Services","Nifty Services Sector"),("Infrastructure","Nifty Infrastructure"),
 ("Media","Nifty Media"),("Oil & Gas","Nifty Oil & Gas"),("FMCG","Nifty FMCG"),
 ("PSU Bank","Nifty PSU Bank"),("Pharma","Nifty Pharma"),
 ("FinServices","Nifty Financial Services"),("Auto","Nifty Auto"),
 ("Pvt Bank","Nifty Private Bank"),("Healthcare","Nifty Healthcare Index"),
 ("Transport & Log","Nifty Transportation & Logistics"),
 ("Cons Services","Nifty Consumer Services"),("Bank","Nifty Bank"),
 ("Power","Nifty Power"),("Realty","Nifty Realty"),
 ("Cons Durables","Nifty Consumer Durables"),("Chemicals","Nifty Chemicals"),
 ("Metal","Nifty Metal"),("Capital Goods","Nifty Capital Goods")]
LADDER = [("Nifty 50","Nifty 50"),("Nifty 500","Nifty 500"),
 ("Nifty Midcap 150","Midcap 150"),("Nifty Smallcap 250","Smallcap 250"),
 ("Nifty Microcap 250","Microcap 250")]

# ---------------------------------------------------------------- computing
def window_agg(sym, sessions):
    tot = dv = 0.0; first = last = None
    for s in sessions:
        r = s.get(sym)
        if not r: continue
        tot += r["to"]; dv += r["to"] * r["dp"] / 100.0
        if first is None: first = r
        last = r
    if first is None: return None
    dp = (dv / tot * 100.0) if tot > 0 else 0.0
    ch = ((last["cl"] - first["pc"]) / first["pc"] * 100.0) if first["pc"] else 0.0
    return round(tot, 1), round(dp, 1), round(ch, 2)

def compute(dates, sess, idx_now, idx_wref, idx_mref, mapping, fno, n500):
    S, I = mapping["S"], mapping["I"]
    SI = {n: i for i, n in enumerate(S)}; II = {n: i for i, n in enumerate(I)}
    mp, latest = mapping["map"], sess[-1]
    rows = []
    for sym in latest:
        m = mp.get(sym)
        if not m: continue
        d = window_agg(sym, sess[-1:])
        if d is None: continue
        w = window_agg(sym, sess[-WEEK:]); mo = window_agg(sym, sess)
        prev = [sess[i].get(sym) for i in range(len(sess) - WEEK, len(sess) - 1)]
        prev = [p["to"] for p in prev if p]
        rel = None
        if len(prev) == WEEK - 1 and statistics.mean(prev) > 0:
            rel = round(latest[sym]["to"] / statistics.mean(prev), 2)
        rows.append([sym, SI[m["sec"]], II[m["ind"]], 1 if sym in fno else 0,
                     d[0], d[1], d[2], w[0], w[1], w[2], mo[0], mo[1], mo[2], rel])
    rows.sort(key=lambda r: -r[4])

    def dfmt(x): return "%d %s" % (x.day, x.strftime("%b"))
    flat = {"S": S, "I": I, "D": rows,
            "N": {"d": 1, "w": WEEK, "m": len(sess)},
            "R": {"d": "%s %d %s close" % (dates[-1].strftime("%a"), dates[-1].day,
                                           dates[-1].strftime("%b")),
                  "w": "%d sessions, %s – %s" % (WEEK, dfmt(dates[-WEEK]), dfmt(dates[-1])),
                  "m": "%d sessions, %s – %s" % (len(sess), dfmt(dates[0]), dfmt(dates[-1]))}}

    tot_to = sum(r[4] for r in rows)
    tot_dv = sum(r[4] * r[5] / 100 for r in rows)
    mkt_dp = tot_dv / tot_to * 100 if tot_to else 0.0

    adv = dec = 0
    for s in n500:
        r = latest.get(s)
        if not r: continue
        if r["cl"] > r["pc"]: adv += 1
        elif r["cl"] < r["pc"]: dec += 1

    def pct(name, ref):
        if name not in idx_now or name not in ref: return 0.0
        return (idx_now[name]["cl"] - ref[name]["cl"]) / ref[name]["cl"] * 100
    raw_w, raw_m = pct("Nifty 500", idx_wref), pct("Nifty 500", idx_mref)
    bm = {"d": round(idx_now["Nifty 500"]["ch"], 2),
          "w": round(raw_w, 2), "m": round(raw_m, 2)}
    lad = [dict(n=lab, m=round(pct(nm, idx_mref), 2),
                d=round(idx_now.get(nm, {}).get("ch", 0.0), 2), bench=(nm == "Nifty 500"))
           for nm, lab in LADDER]
    Q = [dict(s=lab, m=round(pct(nm, idx_mref) - raw_m, 2),
              w=round(pct(nm, idx_wref) - raw_w, 2),
              c=round(idx_now.get(nm, {}).get("ch", 0.0), 2))
         for lab, nm in QMAP if nm in idx_now]
    Q.sort(key=lambda q: -q["m"])

    big  = [r for r in rows if r[4] >= 300]
    conv = [[r[0], PANEL_SHORT.get(S[r[1]], S[r[1]]), int(round(r[4] * r[5] / 100)), r[5]]
            for r in sorted(big, key=lambda r: -(r[4] * r[5] / 100))[:14]]
    churn = [[r[0], int(round(r[4])), r[5], r[6]]
             for r in sorted([r for r in big if r[5] <= 17.0], key=lambda r: -r[4])]
    vix = idx_now.get("India VIX", {})
    return dict(FLAT=flat, rows=rows, S=S, I=I, MKT_DP=round(mkt_dp, 1),
                LAD=lad, Q=Q, CONV=conv, CHURN=churn, adv=adv, dec=dec,
                n500=adv + dec, tot_to=tot_to, tot_dv=tot_dv, bm=bm,
                vix=vix.get("cl", 0.0), vixch=vix.get("ch", 0.0),
                pe=idx_now.get("Nifty 500", {}).get("pe", ""),
                pb=idx_now.get("Nifty 500", {}).get("pb", ""), dates=dates)

def group(rows, key, tot_to, tot_m):
    g = {}
    for r in rows:
        k = key(r)
        d = g.setdefault(k, dict(to=0.0, dv=0.0, up=0, n=0, mto=0.0))
        d["to"] += r[4]; d["dv"] += r[4] * r[5] / 100; d["n"] += 1; d["mto"] += r[10]
        if r[6] > 0: d["up"] += 1
    for k, d in g.items():
        d["dp"]   = d["dv"] / d["to"] * 100 if d["to"] else 0.0
        d["br"]   = d["up"] / d["n"] * 100 if d["n"] else 0.0
        d["sh"]   = d["to"] / tot_to * 100 if tot_to else 0.0
        d["flow"] = d["sh"] - (d["mto"] / tot_m * 100 if tot_m else 0.0)
    return g

# ---------------------------------------------------------------- prose
def inr(n):
    """1,46,714 -- Indian digit grouping."""
    n = int(round(n)); s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return ("-" if n < 0 else "") + s

def pc(v, dp=2):  return ("+" if v > 0 else "") + ("%." + str(dp) + "f") % v

def prose(C, sess, S, I):
    rows, tot = C["rows"], C["tot_to"]
    tot_m = sum(r[10] for r in rows)
    secs = group(rows, lambda r: S[r[1]], tot, tot_m)
    inds = group(rows, lambda r: I[r[2]], tot, tot_m)
    by_to = sorted(secs.items(), key=lambda x: -x[1]["to"])
    brd   = C["adv"] / C["n500"] * 100 if C["n500"] else 0.0
    name  = {r[0]: r for r in rows}

    # previous session, for a like-for-like comparison
    prev = sess[-2] if len(sess) > 1 else None
    pstat = None
    if prev:
        syms = [r[0] for r in rows if r[0] in prev]
        pt = sum(prev[s]["to"] for s in syms)
        pd = sum(prev[s]["to"] * prev[s]["dp"] / 100 for s in syms)
        if pt: pstat = (pt, pd / pt * 100)

    P = []
    # 1 -- headline
    t = ("<strong>₹%s cr traded across %d classified stocks and %.1f%% of it was "
         "delivery.</strong> " % (inr(tot), len(rows), C["MKT_DP"]))
    if pstat:
        t += ("Turnover %s %.0f%% on the previous session's ₹%s cr, and delivery %s from %.1f%%. "
              % ("rose" if tot >= pstat[0] else "fell", abs(tot / pstat[0] - 1) * 100,
                 inr(pstat[0]), "rose" if C["MKT_DP"] >= pstat[1] else "slipped", pstat[1]))
    t += ("The Nifty 500 closed %s%%, the Nifty 50 %s%%. Breadth was %d of %d Nifty 500 names up "
          "against %d down, %.1f%%." % (pc(C["bm"]["d"]), pc(C["LAD"][0]["d"]), C["adv"],
                                        C["n500"], C["dec"], brd))
    small = C["LAD"][-1]["d"]; large = C["LAD"][0]["d"]
    if abs(large - small) >= 0.4:
        t += (" The cap ladder tilts %s: Nifty 50 %s%% against Microcap 250 %s%%."
              % ("to the large caps" if large > small else "to the small caps",
                 pc(large), pc(small)))
    P.append(t)

    # 2 -- where the turnover went
    sn, sd = by_to[0]
    tops = [r for r in rows if S[r[1]] == sn][:3]
    t = ("<strong>%s took the most turnover</strong> — %.1f%% of the day at %.1f%% delivery "
         "with %.0f%% of its names up, a Flow of %s against its %d-session share. "
         % (sn, sd["sh"], sd["dp"], sd["br"], pc(sd["flow"]), C["FLAT"]["N"]["m"]))
    t += "The weight sits in " + ", ".join(
        "%s (₹%s cr at %.1f%% delivery, %s%%)" % (r[0], inr(r[4]), r[5], pc(r[6]))
        for r in tops) + "."
    P.append(t)

    # 3 -- cleanest accumulation
    cand = [(k, v) for k, v in secs.items() if v["sh"] >= 0.8 and v["br"] >= 55]
    if cand:
        an, ad = max(cand, key=lambda x: x[1]["dp"])
        best = sorted([r for r in rows if S[r[1]] == an and r[4] >= 100],
                      key=lambda r: -(r[4] * r[5] / 100))[:3]
        t = ("<strong>The cleanest accumulation is %s</strong> — %.1f%% delivery on %.0f%% "
             "breadth across ₹%s cr, against a %.1f%% market line. "
             % (an, ad["dp"], ad["br"], inr(ad["to"]), C["MKT_DP"]))
        if best:
            t += "Largest delivered value: " + ", ".join(
                "%s (₹%s cr at %.1f%%)" % (r[0], inr(r[4]), r[5]) for r in best) + "."
        P.append(t)

    # 4 -- flow disagreement
    fl = sorted(secs.items(), key=lambda x: -x[1]["flow"])
    pos, neg = fl[0], fl[-1]
    t = ("<strong>Liquidity moved toward %s and away from %s.</strong> %s shows Flow %s at "
         "%.1f%% delivery and %.0f%% breadth; %s reads %s"
         % (pos[0], neg[0], pos[0], pc(pos[1]["flow"]), pos[1]["dp"], pos[1]["br"],
            neg[0], pc(neg[1]["flow"])))
    t += (" while its price breadth is %.0f%%, so %s. "
          % (neg[1]["br"],
             "money is leaving a tape that still looks healthy" if neg[1]["br"] >= 55
             else "price and liquidity are leaving together"))
    if pos[1]["dp"] < C["MKT_DP"] - 8:
        t += ("Treat the inflow with care: at %.1f%% delivery, most of what arrived in %s did not stay."
              % (pos[1]["dp"], pos[0]))
    P.append(t)

    # 5 -- churn
    ch = C["CHURN"][:5]
    ext = sorted([r for r in rows if r[13] and r[13] >= 6 and r[4] >= 80],
                 key=lambda r: -r[13])[:4]
    if ch or ext:
        t = "<strong>Where the turnover was not kept.</strong> "
        if ch:
            t += "Above ₹300 cr, the thinnest delivery was " + ", ".join(
                "%s (₹%s cr, %.1f%% delivered, %s%%)" % (c[0], inr(c[1]), c[2], pc(c[3]))
                for c in ch) + ". "
        if ext:
            t += "On its own five-day average, " + ", ".join(
                "%s ran %.0f× at %.1f%% delivery (%s%%)" % (r[0], r[13], r[5], pc(r[6]))
                for r in ext) + "."
        P.append(t)

    # 6 -- big moves on heavy volume
    mv = sorted([r for r in rows if r[4] >= 400], key=lambda r: -abs(r[6]))[:4]
    if mv:
        t = "<strong>Largest moves on heavy turnover.</strong> " + ", ".join(
            "%s %s%% on ₹%s cr at %.1f%% delivery%s"
            % (r[0], pc(r[6]), inr(r[4]), r[5],
               (" (%.1f× its average)" % r[13]) if r[13] and r[13] >= 2 else "")
            for r in mv) + ". "
        t += ("Delivery near or above the %.1f%% market line means stock genuinely changed hands; "
              "well below it means the move was traded, not taken." % C["MKT_DP"])
        P.append(t)

    ind_hi = sorted([(k, v) for k, v in inds.items() if v["to"] >= 500],
                    key=lambda x: x[1]["dp"])
    if ind_hi:
        k, v = ind_hi[0]
        P.append("<strong>At industry level</strong> the thinnest conviction is %s — ₹%s cr "
                 "at %.1f%% delivery on %.0f%% breadth. The widest is %s at %.1f%%."
                 % (k, inr(v["to"]), v["dp"], v["br"], ind_hi[-1][0], ind_hi[-1][1]["dp"]))
    return "\n    ".join("<p>%s</p>" % p for p in P)

# ---------------------------------------------------------------- rendering
def render(C, body_prose, dates, univ_share):
    h = open(TEMPLATE, encoding="utf-8").read()
    d = dates[-1]
    stamp = "%s %d %s %d" % (d.strftime("%a"), d.day, d.strftime("%b"), d.year)
    brd = C["adv"] / C["n500"] * 100 if C["n500"] else 0.0

    h = re.sub(r"(NSE cash market · close<br>)[^<]*", r"\g<1>" + stamp, h, count=1)

    i = h.index('<div class="eyebrow" style="margin-bottom:6px">The read</div>')
    i = h.index("<p>", i); j = h.index('</div>\n\n  <div class="gauges">')
    h = h[:i] + body_prose + "\n  " + h[j:]

    gi = h.index('<div class="gauges">'); gj = h.index('</div>\n</div>\n\n<div class="sec">', gi)
    vixbar = max(5, min(100, C["vix"] / 45 * 100))
    h = h[:gi] + """<div class="gauges">
    <div class="g">
      <div class="g-top"><span class="g-lab">Breadth · Nifty 500</span><span class="g-val %s">%.1f%%</span></div>
      <div class="bar"><i style="width:%.1f%%"></i></div>
      <div class="g-sub">%d adv · %d dec · computed from bhavcopy</div>
    </div>
    <div class="g">
      <div class="g-top"><span class="g-lab">Market delivery</span><span class="g-val">%.1f%%</span></div>
      <div class="bar solo"><i style="width:%.1f%%"></i></div>
      <div class="g-sub">₹%s cr of ₹%s cr turnover</div>
    </div>
    <div class="g">
      <div class="g-top"><span class="g-lab">India VIX</span><span class="g-val" style="color:var(--warn)">%.2f</span></div>
      <div class="bar solo"><i style="width:%.0f%%"></i></div>
      <div class="g-sub">%s%% · Nifty 500 P/E %s · P/B %s</div>
    </div>
  """ % ("up" if brd >= 50 else "down", brd, brd, C["adv"], C["dec"],
         C["MKT_DP"], C["MKT_DP"], inr(C["tot_dv"]), inr(C["tot_to"]),
         C["vix"], vixbar, pc(C["vixch"]), C["pe"], C["pb"]) + h[gj:]

    def swap(start, text):
        a = h.index(start); b = h.index("];", a) + 2
        return h[:a] + text + h[b:]

    h = swap("const LAD=[", "const LAD=[\n" + ",\n".join(
        ' {n:"%s",m:%.2f,d:%.2f%s}' % (r["n"], r["m"], r["d"], ",bench:true" if r["bench"] else "")
        for r in C["LAD"]) + "];")
    h = re.sub(r"const BM=[-\d.]+;", "const BM=%.2f;" % C["bm"]["m"], h, count=1)

    a = h.index("const FLAT="); b = h.index("};", a) + 2
    h = h[:a] + "const FLAT=" + json.dumps(C["FLAT"], separators=(",", ":"),
                                           ensure_ascii=False) + ";" + h[b:]
    h = re.sub(r"const MKT_DP=[-\d.]+;", "const MKT_DP=%.1f;" % C["MKT_DP"], h, count=1)
    h = swap("const CONV=[", "const CONV=[" + ",\n".join(
        '["%s","%s",%d,%.1f]' % tuple(c) for c in C["CONV"]) + "];")
    h = swap("const CHURN=[", "const CHURN=[" + ",\n".join(
        '["%s",%d,%.1f,%.2f]' % tuple(c) for c in C["CHURN"]) + "];")
    h = swap("const Q=[", "const Q=[\n" + ",\n".join(
        '{s:"%s",m:%.2f,w:%.2f,c:%.2f}' % (q["s"], q["m"], q["w"], q["c"]) for q in C["Q"]) + "];")

    ms = [q["m"] for q in C["Q"]] or [0]; ws = [q["w"] for q in C["Q"]] or [0]
    import math
    h = re.sub(r"const xs=\[[^\]]*\],ys=\[[^\]]*\];",
               "const xs=[%.1f,%.1f],ys=[%.1f,%.1f];" % (
                   math.floor((min(ms) - 1.2) * 10) / 10, math.ceil((max(ms) + 1.2) * 10) / 10,
                   math.floor((min(ws) - 1.2) * 10) / 10, math.ceil((max(ws) + 1.2) * 10) / 10),
               h, count=1)
    h = re.sub(r"RS vs Nifty 500 \(1W [^,]*, 1M [^)]*\)",
               "RS vs Nifty 500 (1W %s%%, 1M %s%%)" % (pc(C["bm"]["w"]), pc(C["bm"]["m"])), h, count=1)

    iso = d.strftime("%d-%b-%Y")
    h = re.sub(r"NSE full securities bhavcopy \([^)]*\)",
               "NSE full securities bhavcopy (%s)" % iso, h, count=1)
    h = re.sub(r"official ind_close_all index files \([^)]*\)",
               "official ind_close_all index files (%s, %s, %s)" % (
                   d.strftime("%d-%b"), dates[-WEEK - 1].strftime("%d-%b"),
                   dates[0].strftime("%d-%b")), h, count=1)
    h = re.sub(r"Universe is \d+ EQ-series stocks carrying an NSE sector classification — [\d.]+% of total EQ turnover",
               "Universe is %d EQ-series stocks carrying an NSE sector classification — %.1f%% of total EQ turnover"
               % (len(C["rows"]), univ_share), h, count=1)
    h = re.sub(r"Today is the .*? session; This week aggregates six bhavcopies, .*? to .*?; "
               r"This month aggregates \d+ sessions, .*? to [^(.]*",
               "Today is the %s session; This week aggregates six bhavcopies, %s to %s; "
               "This month aggregates %d sessions, %s to %s " % (
                   "%d %s" % (d.day, d.strftime("%b")),
                   "%d %s" % (dates[-WEEK].day, dates[-WEEK].strftime("%b")),
                   "%d %s" % (d.day, d.strftime("%b")), len(dates),
                   "%d %s" % (dates[0].day, dates[0].strftime("%b")),
                   "%d %s" % (d.day, d.strftime("%b"))), h, count=1)
    return h

# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    if "--refetch" in args and os.path.isdir(DATA):
        for f in os.listdir(DATA):
            if f.startswith(("sec_", "idx_")): os.remove(os.path.join(DATA, f))
    start = datetime.date.today()
    if "--date" in args:
        start = datetime.datetime.strptime(args[args.index("--date") + 1], "%d-%m-%Y").date()
    for p in (DATA, OUT, ARCH): os.makedirs(p, exist_ok=True)

    log("Liquidity Map - local build")
    log("Looking for the latest NSE session at or before %s" % start.strftime("%d-%b-%Y"))
    if not fetch(bhav_url(start), bhav_path(start)) and start == datetime.date.today():
        log("\nToday's bhavcopy is not published yet (NSE usually posts it 6-7 PM IST),")
        log("or the market was closed. Building from the most recent session instead.\n")

    log("\nFetching bhavcopies (need %d sessions + 1 reference):" % WINDOW)
    dates = collect_sessions(start, WINDOW + 1)
    if len(dates) < WINDOW + 1:
        log("\nERROR: only found %d trading sessions. Aborting." % len(dates)); return 2
    mref, dates = dates[0], dates[1:]           # oldest is the month reference only
    log("\nWindow: %s to %s (%d sessions)" % (dates[0].strftime("%d-%b"),
                                              dates[-1].strftime("%d-%b"), len(dates)))

    log("\nFetching index closes and reference files:")
    for d in (dates[-1], dates[-WEEK - 1], mref):
        log("   %s  %s" % (d.strftime("%d-%b-%Y"),
                           "ok" if fetch(idx_url(d), idx_path(d)) else "MISSING"))
    fetch("https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv",
          os.path.join(DATA, "fo_mktlots.csv"))
    for fn, u in CONS_URLS:
        fetch(u, os.path.join(DATA, fn))

    sess = [load_bhav(d) for d in dates]
    idx_now, idx_wref, idx_mref = (load_idx(dates[-1]), load_idx(dates[-WEEK - 1]), load_idx(mref))

    mapping = json.load(open(MAPFILE, encoding="utf-8"))
    cons = {}
    for fn, _ in CONS_URLS:
        p = os.path.join(DATA, fn)
        if not os.path.exists(p): continue
        for r in csv.DictReader(open(p, encoding="utf-8", errors="replace")):
            s = (r.get("Symbol") or "").strip()
            if s: cons.setdefault(s, (r.get("Industry") or "").strip())
    new = [s for s in sess[-1] if s not in mapping["map"] and s in cons]
    if new:
        log("\n%d newly classified listing(s): %s" % (len(new), ", ".join(sorted(new)[:10])))
        log("   (sector only -- industry tier needs a mapping refresh)")
    unmapped = len([s for s in sess[-1] if s not in mapping["map"] and s not in cons])

    fno = set()
    fp = os.path.join(DATA, "fo_mktlots.csv")
    if os.path.exists(fp):
        for i, row in enumerate(csv.reader(open(fp, encoding="utf-8", errors="replace"))):
            if i and len(row) > 1:
                s = row[1].strip()
                if s and s.upper() != "SYMBOL": fno.add(s)
    n500 = set()
    p5 = os.path.join(DATA, "c_500.csv")
    if os.path.exists(p5):
        n500 = {(r.get("Symbol") or "").strip()
                for r in csv.DictReader(open(p5, encoding="utf-8", errors="replace"))}

    log("\nComputing...")
    C = compute(dates, sess, idx_now, idx_wref, idx_mref, mapping, fno, n500)
    all_eq = sum(v["to"] for v in sess[-1].values())
    share = C["tot_to"] / all_eq * 100 if all_eq else 0.0

    # sanity checks
    bad = [r[0] for r in C["rows"] if not all(0 <= r[i] <= 100 for i in (5, 8, 11))]
    assert not bad, "delivery %% out of range: %s" % bad[:5]
    assert abs(sum(r[4] for r in C["rows"]) - C["tot_to"]) < 1e-6
    json.loads(json.dumps(C["FLAT"]))
    log("   %d stocks, ₹%s cr, delivery %.1f%%, breadth %d/%d"
        % (len(C["rows"]), inr(C["tot_to"]), C["MKT_DP"], C["adv"], C["n500"]))

    html = render(C, prose(C, sess, C["S"], C["I"]), dates, share)
    out_index = os.path.join(OUT, "index.html")
    out_arch  = os.path.join(ARCH, "%s.html" % dates[-1].strftime("%Y-%m-%d"))
    for p in (out_index, out_arch):
        with open(p, "w", encoding="utf-8") as fh: fh.write(html)
    log("\nWrote %s" % out_index)
    log("Wrote %s" % out_arch)
    if unmapped: log("(%d unclassified listings left out of the universe)" % unmapped)

    if "--no-open" not in args:
        try:
            import webbrowser; webbrowser.open("file:///" + out_index.replace("\\", "/"))
        except Exception: pass
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        import traceback; traceback.print_exc()
        print("\nBuild failed: %s" % e)
        sys.exit(1)
