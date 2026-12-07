import pickle, pandas as pd, numpy as np, json, os, sys, webbrowser
print(">>> Strength build v2  (UTF-8 safe) <<<")
# ---- Strength Finder: local build. Reads your Market Breadth data and rebuilds the 3 dashboards. ----
HERE=os.path.dirname(os.path.abspath(__file__))
DATA=os.path.join(HERE,"data")                       # NSE\data produced by market_breadth.py
OUT=os.path.join(HERE,"strength_output"); os.makedirs(OUT,exist_ok=True)
def _load(n):
    with open(os.path.join(DATA,n),"rb") as f: return pickle.load(f)
sp=_load("stock_prices.pkl"); close=sp['close']; vol=sp['volume']
per=_load("delivery.pkl")['per']
ip=_load("index_prices.pkl")
def idxser(k): s=ip[k]; return (s if isinstance(s,pd.Series) else s.iloc[:,0]).dropna()
nif=idxser("Nifty 50"); mid=idxser("Midcap 150")
def ret(s,n):
    x=s.dropna(); return (x.iloc[-1]/x.iloc[-1-n]-1)*100 if len(x)>n else np.nan
def triple(s): return (ret(s,63),ret(s,126),ret(s,252))
NIF=triple(nif); MID=triple(mid)
MKT={'I3':round(NIF[0],1),'I6':round(NIF[1],1),'I1':round(NIF[2],1)}

META_LARGE=[
('ADANIENT','Adani Enterprises','Metals & Mining','Nifty 50'),
('ADANIPORTS','Adani Ports & SEZ','Services','Nifty 50'),
('APOLLOHOSP','Apollo Hospitals','Healthcare','Nifty 50'),
('ASIANPAINT','Asian Paints','Consumer Durables','Nifty 50'),
('AXISBANK','Axis Bank','Financial Services','Nifty 50'),
('BAJAJ-AUTO','Bajaj Auto','Automobile','Nifty 50'),
('BAJFINANCE','Bajaj Finance','Financial Services','Nifty 50'),
('BAJAJFINSV','Bajaj Finserv','Financial Services','Nifty 50'),
('BEL','Bharat Electronics','Capital Goods','Nifty 50'),
('BHARTIARTL','Bharti Airtel','Telecommunication','Nifty 50'),
('CIPLA','Cipla','Healthcare','Nifty 50'),
('COALINDIA','Coal India','Oil, Gas & Consumable Fuels','Nifty 50'),
('DRREDDY',"Dr Reddy's Laboratories",'Healthcare','Nifty 50'),
('EICHERMOT','Eicher Motors','Automobile','Nifty 50'),
('ETERNAL','Eternal (Zomato)','Consumer Services','Nifty 50'),
('GRASIM','Grasim Industries','Construction Materials','Nifty 50'),
('HCLTECH','HCLTech','Information Technology','Nifty 50'),
('HDFCBANK','HDFC Bank','Financial Services','Nifty 50'),
('HDFCLIFE','HDFC Life','Financial Services','Nifty 50'),
('HINDALCO','Hindalco Industries','Metals & Mining','Nifty 50'),
('HINDUNILVR','Hindustan Unilever','FMCG','Nifty 50'),
('ICICIBANK','ICICI Bank','Financial Services','Nifty 50'),
('INDIGO','InterGlobe Aviation','Services','Nifty 50'),
('INFY','Infosys','Information Technology','Nifty 50'),
('ITC','ITC','FMCG','Nifty 50'),
('JIOFIN','Jio Financial Services','Financial Services','Nifty 50'),
('JSWSTEEL','JSW Steel','Metals & Mining','Nifty 50'),
('KOTAKBANK','Kotak Mahindra Bank','Financial Services','Nifty 50'),
('LT','Larsen & Toubro','Construction','Nifty 50'),
('M&M','Mahindra & Mahindra','Automobile','Nifty 50'),
('MARUTI','Maruti Suzuki India','Automobile','Nifty 50'),
('MAXHEALTH','Max Healthcare','Healthcare','Nifty 50'),
('NESTLEIND','Nestle India','FMCG','Nifty 50'),
('NTPC','NTPC','Power','Nifty 50'),
('ONGC','ONGC','Oil, Gas & Consumable Fuels','Nifty 50'),
('POWERGRID','Power Grid Corp','Power','Nifty 50'),
('RELIANCE','Reliance Industries','Oil, Gas & Consumable Fuels','Nifty 50'),
('SBILIFE','SBI Life Insurance','Financial Services','Nifty 50'),
('SHRIRAMFIN','Shriram Finance','Financial Services','Nifty 50'),
('SBIN','State Bank of India','Financial Services','Nifty 50'),
('SUNPHARMA','Sun Pharmaceutical','Healthcare','Nifty 50'),
('TCS','Tata Consultancy Services','Information Technology','Nifty 50'),
('TATACONSUM','Tata Consumer Products','FMCG','Nifty 50'),
('TMPV','Tata Motors Pass. Vehicles','Automobile','Nifty 50'),
('TATASTEEL','Tata Steel','Metals & Mining','Nifty 50'),
('TECHM','Tech Mahindra','Information Technology','Nifty 50'),
('TITAN','Titan Company','Consumer Durables','Nifty 50'),
('TRENT','Trent','Consumer Services','Nifty 50'),
('ULTRACEMCO','UltraTech Cement','Construction Materials','Nifty 50'),
('WIPRO','Wipro','Information Technology','Nifty 50'),
('ABB','ABB India','Capital Goods','Next 50'),
('ADANIENSOL','Adani Energy Solutions','Power','Next 50'),
('ADANIGREEN','Adani Green Energy','Power','Next 50'),
('ADANIPOWER','Adani Power','Power','Next 50'),
('AMBUJACEM','Ambuja Cements','Construction Materials','Next 50'),
('BAJAJHLDNG','Bajaj Holdings','Financial Services','Next 50'),
('BANKBARODA','Bank of Baroda','Financial Services','Next 50'),
('BPCL','Bharat Petroleum','Oil, Gas & Consumable Fuels','Next 50'),
('BRITANNIA','Britannia Industries','FMCG','Next 50'),
('BOSCHLTD','Bosch','Automobile','Next 50'),
('CANBK','Canara Bank','Financial Services','Next 50'),
('CGPOWER','CG Power','Capital Goods','Next 50'),
('CHOLAFIN','Cholamandalam Invest.','Financial Services','Next 50'),
('CUMMINSIND','Cummins India','Capital Goods','Next 50'),
('DIVISLAB',"Divi's Laboratories",'Healthcare','Next 50'),
('DLF','DLF','Realty','Next 50'),
('DMART','Avenue Supermarts','Consumer Services','Next 50'),
('GAIL','GAIL (India)','Oil, Gas & Consumable Fuels','Next 50'),
('GODREJCP','Godrej Consumer','FMCG','Next 50'),
('HDFCAMC','HDFC AMC','Financial Services','Next 50'),
('HAL','Hindustan Aeronautics','Capital Goods','Next 50'),
('HINDZINC','Hindustan Zinc','Metals & Mining','Next 50'),
('HYUNDAI','Hyundai Motor India','Automobile','Next 50'),
('INDHOTEL','Indian Hotels','Consumer Services','Next 50'),
('IOC','Indian Oil Corp','Oil, Gas & Consumable Fuels','Next 50'),
('IRFC','Indian Railway Finance','Financial Services','Next 50'),
('JINDALSTEL','Jindal Steel & Power','Metals & Mining','Next 50'),
('LODHA','Lodha (Macrotech)','Realty','Next 50'),
('LTM','LTIMindtree','Information Technology','Next 50'),
('MAZDOCK','Mazagon Dock','Capital Goods','Next 50'),
('MUTHOOTFIN','Muthoot Finance','Financial Services','Next 50'),
('PIDILITIND','Pidilite Industries','Chemicals','Next 50'),
('PFC','Power Finance Corp','Financial Services','Next 50'),
('PNB','Punjab National Bank','Financial Services','Next 50'),
('RECLTD','REC','Financial Services','Next 50'),
('MOTHERSON','Samvardhana Motherson','Automobile','Next 50'),
('SHREECEM','Shree Cement','Construction Materials','Next 50'),
('SIEMENS','Siemens','Capital Goods','Next 50'),
('ENRIN','Siemens Energy India','Capital Goods','Next 50'),
('SOLARINDS','Solar Industries','Chemicals','Next 50'),
('TATACAP','Tata Capital','Financial Services','Next 50'),
('TMCV','Tata Motors (CV)','Automobile','Next 50'),
('TATAPOWER','Tata Power','Power','Next 50'),
('TORNTPHARM','Torrent Pharma','Healthcare','Next 50'),
('TVSMOTOR','TVS Motor','Automobile','Next 50'),
('UNIONBANK','Union Bank of India','Financial Services','Next 50'),
('UNITDSPR','United Spirits','FMCG','Next 50'),
('VBL','Varun Beverages','FMCG','Next 50'),
('VEDL','Vedanta','Metals & Mining','Next 50'),
('ZYDUSLIFE','Zydus Lifesciences','Healthcare','Next 50')
]

def clean(nm):
    nm=str(nm).strip()
    for suf in [' Ltd.',' Ltd',' Limited']:
        if nm.endswith(suf): nm=nm[:-len(suf)]
    return nm.strip()
def meta_large():
    byname={s:(n,sec) for s,n,sec,g in META_LARGE}
    return [(s,n,sec,g) for s,n,sec,g in META_LARGE if (s+'.NS') in close.columns]
def meta_csv(fn,label):
    d=pd.read_csv(os.path.join(DATA,fn))[['Symbol','Company Name','Industry']].dropna()
    return [(str(s).strip(),clean(n),str(i).strip(),label) for s,n,i in d.itertuples(index=False,name=None)]

def compute(meta, bench):
    # bench = (b3,b6,b1) index triple, or None -> use this segment's peer median
    rows=[]
    for sym,name,sector,grp in meta:
        c=close.get(sym+".NS")
        if c is None: continue
        c=c.dropna()
        if len(c)<210: continue
        px=c.iloc[-1]
        r3,r6,r1=ret(c,63),ret(c,126),ret(c,252)
        s150s=c.rolling(150).mean(); s200s=c.rolling(200).mean()
        s150=s150s.iloc[-1]; s150p=s150s.iloc[-21]; s200=s200s.iloc[-1]
        slope150=(s150/s150p-1)*100
        stage2=bool(px>s150 and px>s200 and slope150>0)
        from_high=(px/c.iloc[-252:].max()-1)*100
        w=c.iloc[-120:]; dd=((w/w.cummax()-1)*100).min(); rng=(w.max()-w.min())/w.mean()*100
        base_weeks=int(round((w>=0.85*w.max()).sum()/5))
        dper=per.get(sym); dp=(dper.dropna().iloc[-5:].mean() if dper is not None and dper.dropna().size>=5 else np.nan)
        vv=vol.get(sym+".NS"); t55=np.nan
        if vv is not None:
            tn=(c*vv.reindex(c.index)/1e7).dropna()
            if len(tn)>=20: t55=tn.iloc[-55:].mean()
        rows.append(dict(sym=sym,name=name,sector=sector,grp=grp,px=round(px,1),
            r3m=r3,r6m=r6,r1y=r1,stage2=stage2,from_high=from_high,
            slope150=slope150,maxdd=dd,rng120=rng,base_weeks=base_weeks,dp=dp,t55=t55))
    df=pd.DataFrame(rows)
    if bench is None:
        b3,b6,b1=df['r3m'].median(),df['r6m'].median(),df['r1y'].median()
    else:
        b3,b6,b1=bench
    df['RS3']=df['r3m']-b3; df['RS6']=df['r6m']-b6; df['RS1']=df['r1y']-b1
    def pr(s,inv=False):
        r=s.rank(pct=True)*100; return (100-r) if inv else r
    df['rs_score']=(0.5*pr(df['RS3'])+0.3*pr(df['RS6'])+0.2*pr(df['RS1'])).round(1)
    df['base_score']=(0.30*pr(df['maxdd'])+0.25*pr(df['rng120'],inv=True)+0.25*pr(df['from_high'])+0.20*pr(df['base_weeks'])).round(1)
    df['lead']=(0.55*df['rs_score']+0.30*df['base_score']+0.15*df['stage2'].map({True:100,False:35})).round(1)
    df=df.sort_values('lead',ascending=False).reset_index(drop=True); df['rank']=df.index+1
    sec=df.groupby('sector').agg(RS3=('RS3','mean'),RS6=('RS6','mean'),n=('sym','count'),stage2=('stage2','sum')).round(1).sort_values('RS3',ascending=False).reset_index()
    keep=['rank','sym','name','sector','grp','px','lead','rs_score','base_score','stage2','RS3','RS6','r3m','from_high','slope150','base_weeks','dp','t55']
    return df[keep].round(1), sec, round(b3,1)

CSS='''<style>
/* Layout: strength ledger — market band, industry panel, one ranked table */
:root{--bg:#f3f5f2;--panel:#fff;--panel2:#f7f9f6;--ink:#17201a;--muted:#657065;--line:#e3e7e1;
 --accent:#1d6b43;--accent-soft:#e6f1ea;--n50:#1d6b43;--nx50:#8a6d1f;
 --pos:#1d8a5e;--neg:#b4473a;--mono:'IBM Plex Mono',ui-monospace,Menlo,monospace;--sans:'IBM Plex Sans','Segoe UI',system-ui,sans-serif;}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#10130f;--panel:#191d17;--panel2:#1e221b;--ink:#e7ece5;--muted:#95a094;--line:#2a2f28;
 --accent:#59b985;--accent-soft:#1b2a21;--n50:#59b985;--nx50:#d3ad52;--pos:#53c48c;--neg:#e0756a;color-scheme:dark;}}
:root[data-theme="dark"]{--bg:#10130f;--panel:#191d17;--panel2:#1e221b;--ink:#e7ece5;--muted:#95a094;--line:#2a2f28;
 --accent:#59b985;--accent-soft:#1b2a21;--n50:#59b985;--nx50:#d3ad52;--pos:#53c48c;--neg:#e0756a;color-scheme:dark;}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font-family:var(--sans);line-height:1.5;font-variant-numeric:tabular-nums}
.wrap{max-width:1080px;margin:0 auto;padding-inline:16px;padding-block:26px 56px}
h1{font-family:var(--mono);font-weight:600;font-size:1.6rem;letter-spacing:-.01em;margin:0 0 4px}
.seg-nav{display:flex;gap:7px;margin:0 0 10px;flex-wrap:wrap}
.seg-nav b{font-family:var(--mono);font-size:.72rem;text-transform:uppercase;letter-spacing:.04em;padding:3px 9px;border-radius:999px;border:1px solid var(--line);color:var(--muted)}
.seg-nav b.on{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
.sub{color:var(--muted);font-size:.9rem;max-width:74ch;margin:0}
.band{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:10px;margin:16px 0 6px}
.tile{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:11px 13px}
.tile .v{font-family:var(--mono);font-size:1.3rem;font-weight:600}.tile .v.neg{color:var(--neg)}.tile .v.pos{color:var(--pos)}
.tile .k{color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;margin-top:2px}
.section-h{font-family:var(--mono);font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:22px 0 8px;font-weight:600}
.sectors{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.srow{display:grid;grid-template-columns:150px 1fr 60px;gap:10px;align-items:center;padding:3px 0;font-size:.82rem}
.sname{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sbar-wrap{position:relative;height:16px;background:linear-gradient(90deg,transparent 49.5%,var(--line) 49.5%,var(--line) 50.5%,transparent 50.5%)}
.sbar{position:absolute;top:2px;height:12px;border-radius:3px}.sbar.pos{left:50%;background:var(--pos)}.sbar.neg{right:50%;background:var(--neg)}
.sval{font-family:var(--mono);text-align:right;font-size:.78rem}.sval.pos{color:var(--pos)}.sval.neg{color:var(--neg)}
.scount{color:var(--muted);font-size:.68rem}
.bar{position:sticky;top:env(safe-area-inset-top,0px);z-index:6;background:var(--bg);padding-block:12px;margin-top:16px;display:flex;flex-wrap:wrap;gap:9px;align-items:center;border-bottom:1px solid var(--line)}
.search{flex:1 1 180px;min-width:0;display:flex;gap:8px;align-items:center;background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 11px}
.search input{border:0;background:transparent;color:var(--ink);font:inherit;width:100%;outline:none}
.search svg{flex:none;color:var(--muted)}
select,.tg{font:inherit;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 11px;cursor:pointer}
.tg[aria-pressed="true"]{background:var(--accent-soft);border-color:var(--accent);color:var(--accent);font-weight:600}
.count{color:var(--muted);font-size:.8rem;font-family:var(--mono);margin-left:auto;white-space:nowrap}
.tablewrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;margin-top:14px;background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:.85rem;min-width:760px}
th,td{padding:10px 12px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap;vertical-align:middle}
th.num,td.num{text-align:right;font-family:var(--mono)}
tbody tr:last-child td{border-bottom:0}
thead th{position:sticky;top:0;background:var(--panel);z-index:1;font-size:.68rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600}
th button{all:unset;cursor:pointer;display:inline-flex;gap:4px;align-items:center}th.num button{flex-direction:row-reverse}
th button .ar{opacity:.35;font-size:.68rem}th button[aria-sort] .ar{opacity:1;color:var(--accent)}
tbody tr:hover{background:var(--panel2)}
tr.lead td:first-child{box-shadow:inset 3px 0 0 var(--accent)}
.rk{font-family:var(--mono);color:var(--muted);font-weight:600}.sym{font-family:var(--mono);font-weight:600}
.nm{color:var(--muted);font-size:.76rem}
.lwrap{display:flex;align-items:center;gap:8px;min-width:104px}
.lbar{flex:1;height:7px;border-radius:4px;background:var(--line);overflow:hidden;min-width:44px}
.lfill{height:100%;border-radius:4px;background:var(--accent)}
.lnum{font-family:var(--mono);font-weight:600}
.rs{font-family:var(--mono);font-weight:600}.rs.pos{color:var(--pos)}.rs.neg{color:var(--neg)}
.badge{font-size:.6rem;font-weight:700;letter-spacing:.03em;padding:2px 6px;border-radius:5px;background:var(--accent-soft);color:var(--accent)}
.pill{font-family:var(--mono);font-size:.6rem;font-weight:600;padding:1px 6px;border-radius:999px;border:1px solid currentColor}
.pill.n50{color:var(--n50)}.pill.nx50{color:var(--nx50)}.pill.seg{color:var(--muted)}
.wk{display:inline-block;font-family:var(--mono);font-size:.78rem}.wk b{color:var(--ink)}
.tv{display:inline-flex;gap:4px;align-items:center;color:var(--accent);text-decoration:none;font-weight:600;font-size:.8rem}.tv:hover{text-decoration:underline}
.empty{padding:24px;color:var(--muted);text-align:center}
details.method{margin-top:18px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
details.method summary{cursor:pointer;font-weight:600}details.method li,details.method p{font-size:.84rem;color:var(--muted)}
.note{margin-top:14px;font-size:.8rem;color:var(--muted);max-width:76ch}.note b{color:var(--ink)}
</style>'''
FONT='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">'

def build(title, universe_word, bench_label, bench_r3, stocks_json, sectors_json, segname):
    nav={'Large':'','Mid':'','Small':''}; nav[segname]='on'
    body=f'''<title>{title}</title>
{CSS}
<div class="wrap">
<h1>{title}</h1>
<div class="seg-nav"><b class="{nav['Large']}">Large-cap</b><b class="{nav['Mid']}">Midcap</b><b class="{nav['Small']}">Small-cap</b></div>
<p class="sub">Your mentor’s rule as a live screen for <b>{universe_word}</b>: <b>relative strength</b> and <b>long consolidations</b> (resisting weakness), with a <b>Stage 2</b> badge. Relative strength (“RS”) is measured against <b>{bench_label}</b> — each stock vs its own pond — so you find the leaders <i>within</i> the segment, not just the segment’s wave. Data as of 1 Oct 2026. Not investment advice.</p>
<div class="band">
 <div class="tile"><div class="v neg">{MKT['I3']}%</div><div class="k">Nifty 50 · 3 months</div></div>
 <div class="tile"><div class="v {'neg' if bench_r3<0 else 'pos'}">{bench_r3}%</div><div class="k">{bench_label} · 3 months</div></div>
 <div class="tile"><div class="v neg">{MKT['I1']}%</div><div class="k">Nifty 50 · 1 year</div></div>
 <div class="tile"><div class="v" id="leadcount">—</div><div class="k">Beating their segment</div></div>
</div>
<div class="section-h">Which industries are resisting (avg relative strength, 3-mo)</div>
<div class="sectors" id="sectors"></div>
<div class="bar">
 <label class="search"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
  <input id="q" type="search" placeholder="Search symbol or name…" autocomplete="off"></label>
 <select id="sec" aria-label="Sector"></select>
 <button class="tg" id="s2" type="button" aria-pressed="false">Stage 2 only</button>
 <button class="tg" id="beat" type="button" aria-pressed="false">Outperforming</button>
 <button class="tg" id="theme" type="button" aria-label="Theme">◐</button>
 <span class="count" id="count"></span>
</div>
<div class="tablewrap"><table><thead><tr>
 <th><button data-k="rank" type="button">#<span class="ar">▲</span></button></th>
 <th>Stock</th><th>Sector</th>
 <th class="num"><button data-k="lead" type="button">Leader<span class="ar">↕</span></button></th>
 <th class="num"><button data-k="RS3" type="button">RS 3mo<span class="ar">↕</span></button></th>
 <th class="num"><button data-k="RS6" type="button">RS 6mo<span class="ar">↕</span></button></th>
 <th class="num"><button data-k="base_weeks" type="button">Base<span class="ar">↕</span></button></th>
 <th>Stage 2</th>
 <th class="num"><button data-k="from_high" type="button">From high<span class="ar">↕</span></button></th>
 <th class="num"><button data-k="t55" type="button">Turn ₹cr<span class="ar">↕</span></button></th>
 <th class="num"><button data-k="dp" type="button">Deliv %<span class="ar">↕</span></button></th>
 <th>Chart</th>
</tr></thead><tbody id="rows"></tbody></table></div>
<p class="empty" id="empty" hidden>No stocks match.</p>
<details class="method"><summary>How to read this</summary>
<ul>
<li><b>RS 3mo / 6mo</b> = relative strength: % the stock beat <b>{bench_label}</b> by. Positive = outperforming its own segment = a genuine leader, not just riding the segment. Mentor’s point 1.</li>
<li><b>Base</b> = weeks held near its highs (a long consolidation resisting weakness). Mentor’s point 2.</li>
<li><b>Stage 2</b> = price above a <i>rising</i> 150-day average (trend confirmed).</li>
<li><b>Turn ₹cr</b> = 55-day average daily turnover (liquidity / money flow). <b>Deliv %</b> = recent delivery percentage (conviction behind the volume); green when 55%+.</li>
<li><b>Leader</b> = 55% relative strength + 30% base + 15% Stage 2. Green rail = top 15.</li>
<li>The two left tiles show the broad market (Nifty 50) vs this segment — the regime backdrop.</li>
</ul>
<p>Each market-cap is compared to its own index/peers: large-caps vs Nifty 50, midcaps vs Nifty Midcap 150, small-caps vs their own small-cap peer group.</p>
</details>
<p class="note"><b>Not investment advice.</b> Ranks relative strength and consolidation from historical price data to focus research, per your mentor’s method. Verify each name on the chart and with your mentor. Very recently listed stocks are excluded (need ~1 year of history).</p>
</div>
{FONT}
<script>
const DATA={stocks_json}, SECTORS={sectors_json};
const $=s=>document.querySelector(s);
const rowsEl=$("#rows"),qEl=$("#q"),secEl=$("#sec"),s2El=$("#s2"),beatEl=$("#beat"),countEl=$("#count"),emptyEl=$("#empty");
let sortK="rank",dir=1,s2only=false,beatonly=false;
function esc(s){{return (""+s).replace(/[&<>"]/g,c=>({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]));}}
const sectors=[...new Set(DATA.map(d=>d.sector))].sort();
secEl.innerHTML='<option value="">All sectors</option>'+sectors.map(s=>`<option>${{esc(s)}}</option>`).join("");
$("#leadcount").textContent=DATA.filter(d=>d.RS3>0).length+" of "+DATA.length;
const tv=s=>"https://www.tradingview.com/chart/?symbol=NSE%3A"+encodeURIComponent(s);
const sgn=v=>v==null?"—":(v>0?"+":"")+v.toFixed(1);
function pillOf(g){{return g==="Nifty 50"?["N50","n50"]:g==="Next 50"?["NXT","nx50"]:g==="Midcap 150"?["MID","seg"]:g==="Smallcap 250"?["SML","seg"]:["","seg"];}}
(function(){{const mx=Math.max(...SECTORS.map(s=>Math.abs(s.RS3)))||1;
 $("#sectors").innerHTML=SECTORS.map(s=>{{const pos=s.RS3>=0,w=Math.abs(s.RS3)/mx*50;
  return `<div class="srow"><span class="sname" title="${{esc(s.sector)}}">${{esc(s.sector)}}</span>
   <span class="sbar-wrap"><span class="sbar ${{pos?'pos':'neg'}}" style="width:${{w}}%"></span></span>
   <span class="sval ${{pos?'pos':'neg'}}">${{sgn(s.RS3)}}%<br><span class="scount">${{s.n}} st · ${{s.stage2}} S2</span></span></div>`;}}).join("");}})();
function render(){{
 const q=qEl.value.trim().toLowerCase(),sec=secEl.value;
 let list=DATA.filter(d=>(!sec||d.sector===sec)&&(!s2only||d.stage2)&&(!beatonly||d.RS3>0)&&(!q||d.sym.toLowerCase().includes(q)||d.name.toLowerCase().includes(q)));
 list.sort((a,b)=>{{let x=a[sortK],y=b[sortK];x=x==null?-1e9:x;y=y==null?-1e9:y;return x<y?-dir:x>y?dir:0;}});
 rowsEl.innerHTML=list.map(d=>{{const tier=d.rank<=15?" lead":"";const p=pillOf(d.grp);
  return `<tr class="${{tier}}"><td class="rk">${{d.rank}}</td>
   <td><span class="sym">${{esc(d.sym)}}</span> <span class="pill ${{p[1]}}">${{p[0]}}</span><br><span class="nm">${{esc(d.name)}}</span></td>
   <td>${{esc(d.sector)}}</td>
   <td class="num"><div class="lwrap"><span class="lnum">${{d.lead.toFixed(0)}}</span><span class="lbar"><span class="lfill" style="width:${{d.lead}}%"></span></span></div></td>
   <td class="num rs ${{d.RS3>=0?'pos':'neg'}}">${{sgn(d.RS3)}}%</td>
   <td class="num rs ${{d.RS6>=0?'pos':'neg'}}">${{sgn(d.RS6)}}%</td>
   <td class="num"><span class="wk"><b>${{d.base_weeks}}</b>w</span></td>
   <td>${{d.stage2?'<span class="badge">S2</span>':''}}</td>
   <td class="num rs ${{d.from_high>=-8?'pos':''}}">${{sgn(d.from_high)}}%</td>
   <td class="num">${{d.t55==null?'—':Math.round(d.t55).toLocaleString('en-IN')}}</td>
   <td class="num ${{d.dp>=55?'rs pos':''}}">${{d.dp==null?'—':d.dp.toFixed(0)+'%'}}</td>
   <td><a class="tv" href="${{tv(d.sym)}}" target="_blank" rel="noopener">Chart ↗</a></td></tr>`;}}).join("");
 emptyEl.hidden=list.length>0;countEl.textContent=`${{list.length}} of ${{DATA.length}}`;}}
qEl.oninput=render;secEl.onchange=render;
s2El.onclick=()=>{{s2only=!s2only;s2El.setAttribute("aria-pressed",s2only);render();}};
beatEl.onclick=()=>{{beatonly=!beatonly;beatEl.setAttribute("aria-pressed",beatonly);render();}};
document.querySelectorAll("th button").forEach(b=>b.onclick=()=>{{const k=b.dataset.k;if(sortK===k)dir*=-1;else{{sortK=k;dir=k==="rank"?1:-1;}}
 document.querySelectorAll("th button").forEach(x=>x.removeAttribute("aria-sort"));b.setAttribute("aria-sort",dir===1?"ascending":"descending");render();}});
const root=document.documentElement,tb=$("#theme");
try{{const t=localStorage.getItem("sf-theme");if(t)root.setAttribute("data-theme",t);}}catch(e){{}}
tb.onclick=()=>{{const cur=root.getAttribute("data-theme");const nx=cur==="dark"?"light":cur==="light"?"dark":(matchMedia("(prefers-color-scheme:dark)").matches?"light":"dark");
 root.setAttribute("data-theme",nx);try{{localStorage.setItem("sf-theme",nx);}}catch(e){{}}}};
render();
</script>'''
    return body

jobs=[
 ("Large-Cap Strength","the Nifty 100 large-caps","Nifty 50",NIF,meta_large(),"Large",os.path.join(OUT,"strength_largecap.html")),
 ("Midcap Strength","the Nifty Midcap 150","Nifty Midcap 150",MID,meta_csv("constituents_midcap_150.csv","Midcap 150"),"Mid",os.path.join(OUT,"strength_midcap.html")),
 ("Small-Cap Strength","the Nifty Smallcap 250","its small-cap peers",None,meta_csv("constituents_smallcap_250.csv","Smallcap 250"),"Small",os.path.join(OUT,"strength_smallcap.html")),
]
for title,word,blabel,bench,meta,seg,out in jobs:
    df,sec,b3=compute(meta, bench)
    sj=json.dumps(df.where(pd.notna(df),None).to_dict(orient='records'))
    kj=json.dumps(sec.where(pd.notna(sec),None).to_dict(orient='records'))
    html=build(title,word,blabel,b3,sj,kj,seg)
    open(out,"w",encoding="utf-8").write("<!doctype html>\n<meta charset=\"utf-8\">\n"+html)
    print(f"\n### {title}  (vs {blabel}; {len(df)} stocks, {int(df['stage2'].sum())} S2, {(df['RS3']>0).sum()} outperforming)")
    print(df.head(10)[['rank','sym','sector','lead','RS3','base_weeks','stage2']].to_string(index=False))

print("\nBuilt 3 dashboards in:",OUT)
for fn in ["strength_largecap.html","strength_midcap.html","strength_smallcap.html"]:
    try: webbrowser.open("file:///"+os.path.join(OUT,fn).replace("\\","/"))
    except Exception as e: print("open failed",fn,e)
