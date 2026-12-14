import streamlit as st, json, os, hashlib, base64, datetime as dt, random
import functools, mimetypes, re, difflib, math, urllib.request
import pandas as pd, plotly.express as px, plotly.graph_objects as go
try:
    from hijridate import Gregorian
except ImportError:
    from hijri_converter import Gregorian

st.set_page_config(page_title="Zakhira", page_icon="🪙", layout="wide")
DB = "db.json"; TODAY = dt.date.today()
PAL = ["#0b8a63", "#e2b653", "#7fb99f", "#e27d60", "#5d6f78", "#c8921f", "#8e6bbf", "#4aa3c7"]
ASSET_TYPES = ["Cash", "Bank balance", "Gold (grams)", "Silver (grams)", "Shares / funds", "Business inventory", "Property for trade"]
EXP_CATS = ["Food", "Rent", "Bills", "Transport", "Education", "Health", "Family", "Fun", "Other"]
fmt = lambda x: f"Rs {x:,.0f}"
DARK = st.session_state.get("theme") == "Dark"

@functools.lru_cache(maxsize=None)
def img_b64(stem):
    """Optional artwork: put hero_bg, login_art, tile_e, tile_g, tile_s, tile_b, tile_r (.png/.jpg/.webp) next to app.py or in assets/."""
    for folder in ("assets", "."):
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            p = os.path.join(folder, stem + ext)
            if os.path.exists(p):
                return f"data:{mimetypes.guess_type(p)[0]};base64," + base64.b64encode(open(p, "rb").read()).decode()
    return None


# ---------------- storage (demo JSON file; use Supabase for production) ----------------
def load(): return json.load(open(DB)) if os.path.exists(DB) else {}
def save(): json.dump(db, open(DB, "w"))
def hp(p, s): return hashlib.pbkdf2_hmac("sha256", p.encode(), s.encode(), 100000).hex()
db = load()

# ---------------- look and feel ----------------
PATTERN = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><g fill='none' stroke='%230b6e4f' stroke-opacity='.09' stroke-width='1.2'><rect x='40' y='40' width='40' height='40'/><rect x='40' y='40' width='40' height='40' transform='rotate(45 60 60)'/><circle cx='60' cy='60' r='30'/></g></svg>"
SKYLINE = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 160' preserveAspectRatio='xMaxYMax meet'><g fill='%23f3e3b3' fill-opacity='.33'><rect x='40' y='60' width='12' height='100'/><polygon points='40,60 46,30 52,60'/><rect x='90' y='85' width='60' height='75'/><path d='M90 85a30 30 0 0 1 60 0z'/><rect x='210' y='95' width='190' height='65'/><path d='M240 95a60 55 0 0 1 120 0z'/><rect x='296' y='24' width='8' height='22'/><circle cx='300' cy='20' r='5'/><rect x='425' y='50' width='14' height='110'/><polygon points='425,50 432,18 439,50'/><rect x='480' y='72' width='80' height='88'/><path d='M480 72a40 38 0 0 1 80 0z'/><rect x='540' y='40' width='12' height='120'/><polygon points='540,40 546,10 552,40'/></g></svg>"
CSS = """<style>
.stApp{background-color:#f4efe3;background-image:url("PATTERN");}
[data-testid="stHeader"]{background:transparent}
section[data-testid="stSidebar"]>div:first-child{background:rgba(255,255,255,.78);backdrop-filter:blur(14px);border-radius:26px;margin:12px 0 12px 12px;height:calc(100vh - 24px);box-shadow:0 10px 36px rgba(6,64,50,.18);border:1px solid rgba(255,255,255,.7)}
section[data-testid="stSidebar"]{background:transparent}
[data-testid="stSidebar"] [role=radiogroup]{gap:2px}
[data-testid="stSidebar"] [role=radiogroup] label{padding:7px 12px;border-radius:14px;width:100%;border-left:4px solid transparent}
[data-testid="stSidebar"] [role=radiogroup] label>div:first-child{display:none}
[data-testid="stSidebar"] [role=radiogroup] label:has(input:checked){background:rgba(11,138,99,.13);border-left-color:#0b8a63;font-weight:600}
[data-testid="stSidebar"] .stButton>button{background:linear-gradient(135deg,#b3263e,#d6455d);color:#fff;border:0;border-radius:999px;width:100%;padding:.6rem}
.stButton>button[kind="primary"],.stDownloadButton>button{background:linear-gradient(135deg,#b3263e,#d6455d);color:#fff;border:0;border-radius:999px;padding:.55rem 1.6rem;font-weight:600;box-shadow:0 6px 16px rgba(179,38,62,.3)}
.stButton>button{border-radius:999px}
.hero{background:url("SKYLINE") no-repeat right bottom/auto 92%,linear-gradient(110deg,#063f2e,#0b8a63 60%,#c9b24a);border-radius:26px;padding:26px 34px;color:#fff;display:flex;gap:26px;align-items:center;flex-wrap:wrap;margin-bottom:16px;box-shadow:0 12px 30px rgba(6,64,50,.28)}
.hero h1{margin:0;font-size:2.2rem;color:#fff;font-weight:800}.hero p{margin:6px 0 0;opacity:.95;font-size:1.02rem;max-width:640px;color:#fff}
.tile{position:relative;overflow:hidden;border-radius:22px;padding:16px 18px;color:#fff;margin-bottom:10px;box-shadow:0 8px 20px rgba(0,0,0,.14);min-height:96px}
.tile small{opacity:.92;font-size:.92rem}.tile b{font-size:1.75rem;display:block;color:inherit}
.tile .art{position:absolute;right:12px;bottom:8px;font-size:3rem;opacity:.9;max-height:76px;filter:drop-shadow(0 4px 6px rgba(0,0,0,.25))}
.g{background:linear-gradient(135deg,#8a6d2f,#d9b24c);border:2px solid #f3d37a;box-shadow:0 0 0 3px rgba(226,182,83,.25),0 8px 20px rgba(0,0,0,.14)}
.s{background:linear-gradient(135deg,#6f8089,#b9c6cd);border:2px solid #fff}
.e{background:linear-gradient(135deg,#064a37,#2bb585);border:2px solid #7ee2bd;box-shadow:0 0 0 3px rgba(43,181,133,.25),0 8px 20px rgba(0,0,0,.14)}
.r{background:linear-gradient(135deg,#7a2b3a,#e27d60)}.b{background:linear-gradient(135deg,#1f5f7a,#6cc3e0)}
.card{background:rgba(255,255,255,.7);border:1px solid rgba(11,138,99,.18);border-radius:20px;padding:14px 18px;margin:6px 0;backdrop-filter:blur(6px)}
.tip{background:linear-gradient(120deg,rgba(226,182,83,.3),rgba(226,182,83,.08));border-radius:20px;padding:16px 20px;margin-top:10px}
.rem{border-left:6px solid #0b8a63;background:rgba(11,138,99,.09);padding:9px 14px;border-radius:12px;margin:5px 0}
.rem.late{border-color:#c0392b;background:rgba(192,57,43,.1)}.rem.soon{border-color:#e2b653;background:rgba(226,182,83,.18)}
.av{width:72px;height:72px;border-radius:50%;object-fit:cover;border:3px solid #e2b653}
.loginart svg,.loginart img{width:100%;max-width:460px;border-radius:30px;display:block;margin:auto;filter:drop-shadow(0 12px 24px rgba(6,64,50,.25))}
</style>""".replace("PATTERN", PATTERN).replace("SKYLINE", SKYLINE)
DARK_CSS = """<style>
.stApp{background-color:#0a1f1a !important;background-image:none !important}
.stApp,.stApp p,.stApp label,.stApp li,.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp span,[data-testid="stMetricValue"],[data-testid="stMetricLabel"]{color:#eaf3ef}
.hero h1,.hero p,.tile,.tile *{color:#fff !important}
section[data-testid="stSidebar"]>div:first-child{background:rgba(17,48,42,.88);border-color:rgba(255,255,255,.08)}
.card{background:rgba(17,48,42,.8);border-color:rgba(255,255,255,.1)}
input,textarea,[data-baseweb=select]>div,[data-baseweb=input]{background:#11302a !important;color:#eaf3ef !important}
[data-testid="stExpander"],[data-testid="stVerticalBlockBorderWrapper"]{border-color:rgba(255,255,255,.12)}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)
if DARK: st.markdown(DARK_CSS, unsafe_allow_html=True)

ART = """<svg width="230" height="110" viewBox="0 0 240 115"><defs>
<linearGradient id="a" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff2b0"/><stop offset="1" stop-color="#c8921f"/></linearGradient>
<radialGradient id="b" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#9aa7ae"/></radialGradient></defs>
<polygon points="4,100 26,58 126,58 148,100" fill="url(#a)" stroke="#8a6d2f"/><text x="76" y="88" font-size="14" text-anchor="middle" fill="#6b4e12" font-weight="800">GOLD</text>
<circle cx="168" cy="58" r="48" fill="url(#b)" stroke="#7d8c94" stroke-width="3"/><circle cx="168" cy="58" r="40" fill="none" stroke="#8d9aa1" stroke-width="2" stroke-dasharray="3 3"/>
<text x="168" y="64" font-size="17" text-anchor="middle" fill="#445" font-weight="800">Rs 5000</text></svg>"""
TILE_ART = {"e": "🌳", "g": "🤲", "s": "🥇", "b": "🐷", "r": "🕌"}
LOGIN_SVG = """<div class="loginart"><svg viewBox="0 0 400 400"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b8a63"/><stop offset="1" stop-color="#064032"/></linearGradient></defs>
<circle cx="200" cy="200" r="190" fill="url(#lg)"/><circle cx="285" cy="105" r="40" fill="#f3d37a"/><circle cx="302" cy="95" r="36" fill="#0a7a58"/>
<rect x="105" y="170" width="16" height="130" fill="#f3e3b3"/><polygon points="105,170 113,130 121,170" fill="#e2b653"/><rect x="279" y="170" width="16" height="130" fill="#f3e3b3"/><polygon points="279,170 287,130 295,170" fill="#e2b653"/>
<rect x="145" y="200" width="110" height="100" fill="#f3e3b3"/><path d="M145 200a55 55 0 0 1 110 0z" fill="#e2b653"/><rect x="198" y="130" width="4" height="30" fill="#e2b653"/>
<rect x="188" y="245" width="24" height="55" rx="12" fill="#0b6e4f"/>
<ellipse cx="200" cy="332" rx="70" ry="14" fill="#c8921f"/><ellipse cx="200" cy="322" rx="70" ry="14" fill="#e2b653"/><ellipse cx="200" cy="312" rx="70" ry="14" fill="#f3d37a"/></svg></div>"""
def hero(sub, title="🪙 Zakhira"):
    bg = img_b64("hero_bg")
    style_ = f' style="background-image:linear-gradient(100deg,rgba(6,64,50,.93),rgba(6,64,50,.25)),url({bg});background-size:cover;background-position:right"' if bg else ""
    st.markdown(f'<div class="hero"{style_}><div>{ART}</div><div><h1>{title}</h1><p>{sub}</p></div></div>', unsafe_allow_html=True)
def tile(label, value, cls, icon=""):
    im = img_b64(f"tile_{cls}")
    art = f'<img class="art" src="{im}">' if im else f'<span class="art">{TILE_ART.get(cls, "")}</span>'
    return f'<div class="tile {cls}"><small>{icon} {label}</small><b>{value}</b>{art}</div>'
def style(fig, h=300):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=45, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", colorway=PAL, font_color=("#eaf3ef" if DARK else "#1e2a27"))
    st.plotly_chart(fig, width="stretch")

# ---------------- auth ----------------
if "me" not in st.session_state: st.session_state.me = None
if not st.session_state.me:
    hero("Your all-in-one halal money companion: wealth, zakat, budgeting, goals, investing and giving.")
    ca, cb = st.columns([1, 1.1], gap="large")
    with ca:
        la = img_b64("login_art")
        st.markdown(f'<div class="loginart"><img src="{la}"></div>' if la else LOGIN_SVG, unsafe_allow_html=True)
    with cb:
        t1, t2 = st.tabs(["Log in", "Create account"])
        with t1:
            e = st.text_input("Email", key="le").strip().lower(); p = st.text_input("Password", type="password", key="lp")
            if st.button("Log in", type="primary"):
                u = db.get(e)
                if u and u["pw"] == hp(p, u["salt"]): st.session_state.me = e; st.rerun()
                else: st.error("Email or password is incorrect.")
        with t2:
            n = st.text_input("Full name"); e2 = st.text_input("Email", key="re").strip().lower()
            p2 = st.text_input("Password (6+ characters)", type="password", key="rp")
            c1, c2 = st.columns(2)
            fiqh = c1.selectbox("Fiqh", ["Hanafi", "Shafi", "Maliki", "Hanbali", "Jafari"]); zd = c2.date_input("Your zakat date", TODAY)
            if st.button("Create account", type="primary"):
                if not n or "@" not in e2 or len(p2) < 6: st.error("Enter your name, a valid email and a 6+ character password.")
                elif e2 in db: st.error("This email is already registered.")
                else:
                    s_ = os.urandom(8).hex(); db[e2] = {"name": n, "pw": hp(p2, s_), "salt": s_, "fiqh": fiqh, "zdate": str(zd), "photo": ""}
                    save(); st.session_state.me = e2; st.rerun()
    st.stop()

me = st.session_state.me; u = db[me]
for k, v in {"assets": [], "txs": [], "rem": [], "flow": [], "goals": [], "qarz": [], "hist": [], "rates": {"gold": 30000, "silver": 350}}.items(): u.setdefault(k, v)

def val(a): return a["amt"] * (u["rates"]["gold"] if a["type"].startswith("Gold") else u["rates"]["silver"] if a["type"].startswith("Silver") else 1)
def calc():
    pos = sum(val(a) for a in u["assets"]) + sum(q["amt"] for q in u["qarz"] if q["dir"] == "Owed to me" and not q["done"])
    debt = sum(q["amt"] for q in u["qarz"] if q["dir"] == "I owe" and not q["done"])
    nisab = 612.36 * u["rates"]["silver"]; net = pos - debt
    return pos, debt, net, nisab, (net * 0.025 if net >= nisab else 0)
pos, debt, net, nisab, due = calc()
if not u["hist"] or u["hist"][-1]["d"] != str(TODAY):
    u["hist"].append({"d": str(TODAY), "v": net}); save()
def next_zakat():
    d = dt.date.fromisoformat(u["zdate"])
    while d < TODAY: d += dt.timedelta(days=354)
    return d
def paid(): return sum(t["amt"] for t in u["txs"] if t["kind"] == "Zakat")
def month_df():
    if not u["flow"]: return pd.DataFrame(columns=["date", "kind", "cat", "amt", "m"])
    df = pd.DataFrame(u["flow"]); df["m"] = df["date"].str[:7]; return df
def barakah_score():
    df = month_df(); inc = df[df.kind == "Income"].amt.sum(); exp = df[df.kind == "Expense"].amt.sum()
    sv = max(0, min(1, (inc - exp) / inc)) * 40 if inc else 0
    gv = 30 if due == 0 else min(1, paid() / due) * 30
    gl = (sum(min(1, g["saved"] / g["target"]) for g in u["goals"]) / len(u["goals"]) * 30) if u["goals"] else 0
    return round(sv + gv + gl)

def demo_data():
    r = random.Random(7)
    u["assets"] = [{"type": "Cash", "amt": 250000, "note": "Home"}, {"type": "Bank balance", "amt": 900000, "note": "Islamic savings"},
                   {"type": "Gold (grams)", "amt": 45, "note": "Jewellery"}, {"type": "Silver (grams)", "amt": 300, "note": ""}, {"type": "Shares / funds", "amt": 600000, "note": "Halal fund"}]
    u["flow"] = []
    for i in range(6):
        ds = str(TODAY.replace(day=1) - dt.timedelta(days=30 * i))
        u["flow"].append({"kind": "Income", "cat": "Salary", "amt": 180000, "date": ds})
        for c, a in zip(EXP_CATS, [30000, 45000, 15000, 12000, 10000, 6000, 14000, 8000, 5000]): u["flow"].append({"kind": "Expense", "cat": c, "amt": a + r.randint(-3000, 5000), "date": ds})
    u["goals"] = [{"name": "Hajj", "icon": "🕋", "target": 1400000, "saved": 520000}, {"name": "Qurbani", "icon": "🐐", "target": 150000, "saved": 90000}, {"name": "Emergency fund", "icon": "🛟", "target": 600000, "saved": 310000}]
    u["qarz"] = [{"who": "Ali (friend)", "dir": "Owed to me", "amt": 50000, "due": str(TODAY + dt.timedelta(days=20)), "done": False}, {"who": "Shop supplier", "dir": "I owe", "amt": 30000, "due": str(TODAY + dt.timedelta(days=5)), "done": False}]
    u["txs"] = [{"kind": "Zakat", "amt": 20000, "to": "Charity A", "date": str(TODAY)}, {"kind": "Sadaqah", "amt": 5000, "to": "Local masjid", "date": str(TODAY)}, {"kind": "Sadaqah", "amt": 3000, "to": "Orphanage", "date": str(TODAY)}]
    u["rem"] = [{"t": "Pay electricity bill", "d": str(TODAY + dt.timedelta(days=3))}, {"t": "Qurbani saving transfer", "d": str(TODAY + dt.timedelta(days=12))}]
    u["hist"] = [{"d": str(TODAY - dt.timedelta(days=30 * (5 - i))), "v": 1450000 + i * 160000 + r.randint(-40000, 40000)} for i in range(6)]
    save()

PAGES = ["🏠 Dashboard", "💰 Assets", "🧮 Zakat", "💸 Income & Expenses", "🎯 Goals", "🤝 Qarz (Loans)", "📈 Invest", "🤲 Giving", "🌙 Seasonal", "⚖️ Inheritance", "⏰ Reminders", "📚 Learn", "📄 Reports", "⚙️ Profile", "💬 Ask Zakhira"]
KEYS = {"gold": 1, "silver": 1, "nisab": 2, "zakat": 2, "budget": 3, "expense": 3, "income": 3, "hajj": 4, "umrah": 4, "goal": 4, "saving": 4, "loan": 5, "qarz": 5, "bc": 5, "committee": 5, "debt": 5, "sip": 6, "invest": 6, "halal": 6,
        "sadaqah": 7, "charity": 7, "fitrana": 8, "qurbani": 8, "ramadan": 8, "inherit": 9, "faraid": 9, "will": 9, "remind": 10, "learn": 11, "riba": 11, "report": 12, "photo": 13, "profile": 13, "help": 14, "chat": 14, "faq": 14, "question": 14, "assistant": 14}
with st.sidebar:
    c1, c2 = st.columns([1, 3])
    if u["photo"]: c1.markdown(f'<img class="av" style="width:44px;height:44px" src="data:image/png;base64,{u["photo"]}">', unsafe_allow_html=True)
    else: c1.markdown('<div style="font-size:2rem">🪙</div>', unsafe_allow_html=True)
    c2.markdown(f"**{u['name'].split()[0]}**<br><small>Assalamualaikum</small>", unsafe_allow_html=True)
    page = st.radio("Menu", PAGES, key="page", label_visibility="collapsed")
    st.segmented_control("Theme", ["Light", "Dark"], default="Light", key="theme", label_visibility="collapsed")
    q = st.text_input("Search", placeholder="Search (gold, hajj, bc, sip...)", label_visibility="collapsed").lower().strip()
    for k, i in KEYS.items():
        if q and q in k: st.info(f"Try → {PAGES[i]}"); break
    if st.button("Log out"): st.session_state.me = None; st.rerun()

# ---------------- pages ----------------
def dashboard():
    nz = next_zakat(); days = (nz - TODAY).days; h = Gregorian(nz.year, nz.month, nz.day).to_hijri()
    hero(f"Next zakat date in {days} days ({h.day} {h.month_name()} {h.year} AH). Here is how your money is doing.", f"Welcome back, {u['name'].split()[0]} ✨")
    if not u["assets"] and not u["flow"]:
        st.info("Your dashboard is empty. Add your own data, or load sample data to see how it looks.")
        if st.button("✨ Load sample data", type="primary"): demo_data(); st.rerun()
    df = month_df(); inc = df[df.kind == "Income"].amt.sum(); exp = df[df.kind == "Expense"].amt.sum()
    metal = sum(val(a) for a in u["assets"] if a["type"][:4] in ("Gold", "Silv"))
    for col, args in zip(st.columns(5), [("Net worth", fmt(net), "e", "💰"), ("Zakat due", fmt(due), "g", "🕌"), ("Gold + silver", fmt(metal), "s", "🪙"), ("Saved (all time)", fmt(inc - exp), "b", "🐷"), ("Given", fmt(sum(t["amt"] for t in u["txs"])), "r", "🤲")]):
        col.markdown(tile(*args), unsafe_allow_html=True)
    a, b, c3 = st.columns([1, 1.1, 1.4])
    with a:
        f = go.Figure(go.Indicator(mode="gauge+number", value=barakah_score(), title={"text": "Barakah score ✨"}, gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#0b8a63"},
            "steps": [{"range": [0, 40], "color": "#f3d6cf"}, {"range": [40, 70], "color": "#f7e8b8"}, {"range": [70, 100], "color": "#cdeedd"}]})); style(f, 280)
        st.caption("Mixes savings rate, zakat paid and goal progress.")
    with b:
        rows = [(a_["type"], val(a_)) for a_ in u["assets"]]
        if rows: style(px.pie(pd.DataFrame(rows, columns=["t", "v"]).groupby("t").sum().reset_index(), names="t", values="v", hole=.55, title="Where your wealth sits"), 280)
    with c3:
        if len(u["hist"]) > 1:
            f = px.area(pd.DataFrame(u["hist"]), x="d", y="v", title="Net worth over time"); f.update_traces(line_color="#0b8a63", fillcolor="rgba(11,138,99,.25)"); style(f, 280)
    a, b = st.columns(2)
    with a:
        if len(df): style(px.bar(df.groupby(["m", "kind"]).amt.sum().reset_index(), x="m", y="amt", color="kind", barmode="group", title="Income vs expenses", color_discrete_map={"Income": "#0b8a63", "Expense": "#e27d60"}))
    with b:
        e = df[df.kind == "Expense"]
        if len(e): style(px.treemap(e.groupby("cat").amt.sum().reset_index(), path=["cat"], values="amt", title="Where your money goes"))
    a, b, c3 = st.columns(3)
    with a:
        st.markdown("##### 🎯 Goals")
        for g in u["goals"]: st.write(f"{g['icon']} **{g['name']}**: {fmt(g['saved'])} / {fmt(g['target'])}"); st.progress(min(1.0, g["saved"] / g["target"]))
        if not u["goals"]: st.caption("No goals yet.")
    with b:
        st.markdown("##### ⏰ Coming up")
        items = [("🪙 Zakat due", str(nz))] + [(r["t"], r["d"]) for r in u["rem"]] + [(f"🤝 {x['who']}", x["due"]) for x in u["qarz"] if not x["done"]]
        for t, d in sorted(items, key=lambda x: x[1])[:5]:
            left = (dt.date.fromisoformat(d) - TODAY).days; st.markdown(f'<div class="rem {"late" if left < 0 else "soon" if left <= 7 else ""}"><b>{t}</b><br>{d} · {left} days</div>', unsafe_allow_html=True)
    with c3:
        if u["txs"]: style(px.bar(pd.DataFrame(u["txs"]).groupby("kind").amt.sum().reset_index(), x="kind", y="amt", color="kind", title="Your giving"), 260)
    tips = ["Pay zakat as soon as it is due. Do not delay without reason.", "Save first, spend second: move savings out on payday.", "Avoid riba: choose Islamic savings and halal-screened funds.", "A small regular sadaqah beats a big occasional one.", "Write down every loan. It protects friendships."]
    st.markdown(f'<div class="tip">💡 <b>Tip of the day:</b> {tips[TODAY.toordinal() % len(tips)]}</div>', unsafe_allow_html=True)

def assets():
    st.header("💰 Assets"); c1, c2, c3 = st.columns([2, 2, 3])
    t = c1.selectbox("Type", ASSET_TYPES); amt = c2.number_input("Amount (Rs, or grams)", min_value=0.0, step=100.0); note = c3.text_input("Note")
    if st.button("Add asset", type="primary") and amt > 0: u["assets"].append({"type": t, "amt": amt, "note": note}); save(); st.rerun()
    for i, a in enumerate(u["assets"]):
        x, y = st.columns([6, 1]); x.markdown(f'<div class="card"><b>{a["type"]}</b> {a["note"]}: {fmt(val(a))}</div>', unsafe_allow_html=True)
        if y.button("Remove", key=f"a{i}"): u["assets"].pop(i); save(); st.rerun()

def zakat():
    st.header("🧮 Zakat"); c1, c2 = st.columns(2)
    g = c1.number_input("Gold rate per gram (Rs)", value=float(u["rates"]["gold"])); s = c2.number_input("Silver rate per gram (Rs)", value=float(u["rates"]["silver"]))
    if st.button("Update rates"): u["rates"] = {"gold": g, "silver": s}; save(); st.rerun()
    a, b, c = st.columns(3); a.metric("Assets + loans owed to you", fmt(pos)); b.metric("Debts", fmt(debt)); c.metric("Nisab (silver)", fmt(nisab))
    style(go.Figure(go.Waterfall(x=["Assets", "Debts", "Net", "Zakat 2.5%"], y=[pos, -debt, 0, due], measure=["relative", "relative", "total", "relative"])), 280)
    if net >= nisab: st.success(f"Zakat due: {fmt(due)}. Paid so far: {fmt(paid())}. Remaining: {fmt(max(0, due - paid()))}")
    else: st.warning("Your net wealth is below nisab, so no zakat is due.")
    st.caption("A calculation guide, not a fatwa. Confirm with your scholar.")

def flow():
    st.header("💸 Income & Expenses"); c1, c2, c3, c4 = st.columns(4)
    k = c1.selectbox("Kind", ["Income", "Expense"]); cat = c2.selectbox("Category", ["Salary", "Business", "Other income"] if k == "Income" else EXP_CATS)
    amt = c3.number_input("Amount (Rs)", min_value=0.0, step=500.0); d = c4.date_input("Date", TODAY)
    if st.button("Add entry", type="primary") and amt > 0: u["flow"].append({"kind": k, "cat": cat, "amt": amt, "date": str(d)}); save(); st.rerun()
    df = month_df()
    if len(df):
        m = df[df.m == df.m.max()]; inc = m[m.kind == "Income"].amt.sum(); exp = m[m.kind == "Expense"].amt.sum()
        a, b, c = st.columns(3); a.metric("Income (latest month)", fmt(inc)); b.metric("Expenses", fmt(exp)); c.metric("Saved", fmt(inc - exp))
        if inc:
            needs = m[(m.kind == "Expense") & m.cat.isin(["Food", "Rent", "Bills", "Transport", "Education", "Health"])].amt.sum()
            style(px.pie(names=["Needs", "Wants", "Savings + giving"], values=[needs, exp - needs, max(0, inc - exp)], hole=.5, title="Latest month: needs / wants / savings"), 260)
        st.dataframe(df.drop(columns="m").sort_values("date", ascending=False), width="stretch")

def goals():
    st.header("🎯 Goals"); c1, c2, c3, c4 = st.columns(4)
    pre = c1.selectbox("Preset", ["Hajj", "Umrah", "Qurbani", "Emergency fund", "House", "Education", "Custom"]); name = c2.text_input("Name", pre)
    tg = c3.number_input("Target (Rs)", min_value=0.0, step=10000.0); sv = c4.number_input("Saved so far", min_value=0.0, step=5000.0)
    icon = {"Hajj": "🕋", "Umrah": "🕌", "Qurbani": "🐐", "Emergency fund": "🛟", "House": "🏠", "Education": "🎓"}.get(pre, "⭐")
    if st.button("Add goal", type="primary") and tg > 0: u["goals"].append({"name": name, "icon": icon, "target": tg, "saved": sv}); save(); st.rerun()
    for i, g in enumerate(u["goals"]):
        p = min(1.0, g["saved"] / g["target"]); st.markdown(f"### {g['icon']} {g['name']}"); st.progress(p, text=f"{p:.0%}: {fmt(g['saved'])} of {fmt(g['target'])}")
        a, b, c = st.columns([2, 1, 1]); add = a.number_input("Add savings", min_value=0.0, step=1000.0, key=f"ga{i}")
        if b.button("Save", key=f"gs{i}"): g["saved"] += add; save(); st.rerun()
        if c.button("Delete", key=f"gd{i}"): u["goals"].pop(i); save(); st.rerun()
        mo = st.slider("Months to reach it", 1, 120, 24, key=f"gm{i}"); st.caption(f"Save about {fmt(max(0, g['target'] - g['saved']) / mo)} per month.")

def qarz():
    st.header("🤝 Qarz (Loans)"); st.caption("Loans owed to you count as assets for zakat, and debts you owe are deducted.")
    c1, c2, c3, c4 = st.columns(4); who = c1.text_input("Person"); dr = c2.selectbox("Direction", ["Owed to me", "I owe"]); amt = c3.number_input("Amount (Rs)", min_value=0.0, step=1000.0); dd = c4.date_input("Due date", TODAY + dt.timedelta(days=30))
    if st.button("Add loan", type="primary") and amt > 0 and who: u["qarz"].append({"who": who, "dir": dr, "amt": amt, "due": str(dd), "done": False}); save(); st.rerun()
    for i, x in enumerate(u["qarz"]):
        c, y = st.columns([6, 1]); c.markdown(f'<div class="card">{"🟢" if x["dir"] == "Owed to me" else "🔴"} <b>{x["who"]}</b> · {x["dir"]} · {fmt(x["amt"])} · due {x["due"]} {"✅ settled" if x["done"] else ""}</div>', unsafe_allow_html=True)
        if y.button("Reopen" if x["done"] else "Settle", key=f"q{i}"): x["done"] = not x["done"]; save(); st.rerun()

def invest():
    st.header("📈 Invest"); st.caption("Education only. Not a recommendation to buy or sell anything.")
    t1, t2, t3 = st.tabs(["Growth calculator", "Compare options", "Halal screen"])
    with t1:
        a, b, c, d = st.columns(4); m = a.number_input("Monthly amount (Rs)", 1000.0, value=20000.0, step=1000.0); yrs = b.slider("Years", 1, 40, 15)
        r = c.slider("Expected yearly return %", 0.0, 30.0, 12.0); inf = d.slider("Inflation %", 0.0, 30.0, 8.0); rows = []; bal = 0.0
        for y in range(1, yrs + 1):
            for _ in range(12): bal = (bal + m) * (1 + r / 1200)
            rows.append({"Year": y, "Invested": m * 12 * y, "Nominal value": bal, "Today's money": bal / (1 + inf / 100) ** y})
        df = pd.DataFrame(rows); style(px.line(df, x="Year", y=["Invested", "Nominal value", "Today's money"], title="What your monthly savings could become"), 340)
        real = df.iloc[-1]["Today's money"]; st.success(f"After {yrs} years: {fmt(bal)} (about {fmt(real)} in today's money)")
    with t2:
        inf = st.slider("Inflation %", 0.0, 30.0, 8.0, key="i2"); base = {"Gold": 10.0, "Islamic savings": 9.0, "Islamic fund": 14.0, "Property": 12.0}
        rr = {k: st.slider(f"{k}: assumed yearly return %", -10.0, 30.0, v, key=k) for k, v in base.items()}
        df = pd.DataFrame({"Option": list(rr), "Assumed return": list(rr.values()), "Real return": [v - inf for v in rr.values()]})
        style(px.bar(df, x="Option", y=["Assumed return", "Real return"], barmode="group", title="Return vs real return (%)"), 300)
        st.dataframe(pd.DataFrame({"Option": list(rr), "Risk": ["Medium", "Low", "Medium-High", "Medium"], "Liquidity": ["High", "High", "Medium", "Low"], "Check": ["Physical or Shariah-compliant", "Profit-sharing, no riba", "Shariah board approved", "Halal financing only"]}), width="stretch")
    with t3:
        st.write("Quick screen for a company. This is a rough guide; confirm with the official Shariah-compliant index or your fund's Shariah board.")
        c1, c2, c3 = st.columns(3); dr = c1.number_input("Interest-bearing debt / market cap %", 0.0, 100.0, 20.0); ir = c2.number_input("Non-halal income %", 0.0, 100.0, 2.0); act = c3.selectbox("Core business halal?", ["Yes", "No"])
        ok = [act == "Yes", dr < 37, ir < 5]; st.progress(sum(ok) / 3)
        (st.success if all(ok) else st.error)("Passes the quick screen" if all(ok) else "Does not pass the quick screen")

def giving():
    st.header("🤲 Giving"); c1, c2, c3 = st.columns(3); k = c1.selectbox("Type", ["Zakat", "Sadaqah", "Fidya", "Kaffara", "Fitrana"]); amt = c2.number_input("Amount (Rs)", min_value=0.0, step=500.0); to = c3.text_input("Given to")
    if st.button("Save record", type="primary") and amt > 0: u["txs"].append({"kind": k, "amt": amt, "to": to or "-", "date": str(TODAY)}); save(); st.rerun()
    if u["txs"]:
        df = pd.DataFrame(u["txs"]); a, b = st.columns(2)
        with a: style(px.pie(df.groupby("kind").amt.sum().reset_index(), names="kind", values="amt", hole=.5, title="By type"), 280)
        with b: style(px.bar(df.groupby("to").amt.sum().reset_index(), x="to", y="amt", title="By recipient"), 280)
        st.dataframe(df, width="stretch"); st.download_button("Export CSV", df.to_csv(index=False), "giving.csv")

def seasonal():
    st.header("🌙 Seasonal"); t1, t2 = st.tabs(["Fitrana", "Qurbani saving"])
    with t1:
        a, b = st.columns(2); n = a.number_input("People in your family", 1, 50, 5); r = b.number_input("Fitrana per person (Rs, use this year's announced rate)", 0.0, value=300.0)
        st.metric("Total fitrana", fmt(n * r))
    with t2:
        a, b = st.columns(2); price = a.number_input("Animal price (Rs)", 0.0, value=120000.0, step=5000.0); sh = b.selectbox("Type", ["Goat / sheep (1 share)", "Cow / camel (1 of 7 shares)"])
        cost = price if sh.startswith("Goat") else price / 7; mo = st.slider("Months until Eid ul Adha", 1, 12, 6); st.metric("Your cost", fmt(cost)); st.metric("Save per month", fmt(cost / mo))

def inherit():
    st.header("⚖️ Inheritance (simplified)"); st.warning("Covers only spouse, parents and children. Real cases can be more complex. Always confirm with a scholar or darul-ifta.")
    c1, c2 = st.columns(2); estate = c1.number_input("Net estate after debts and funeral (Rs)", 0.0, value=10000000.0, step=100000.0); who = c2.selectbox("The deceased was", ["Male (wife may inherit)", "Female (husband may inherit)"])
    a, b, c, d, e = st.columns(5); sp = a.checkbox("Spouse alive"); fa = b.checkbox("Father alive"); mo = c.checkbox("Mother alive"); sons = d.number_input("Sons", 0, 20); dau = e.number_input("Daughters", 0, 20)
    kids = sons + dau > 0; sh = {}
    if sp: sh["Spouse"] = (1 / 8 if kids else 1 / 4) if who.startswith("Male") else (1 / 4 if kids else 1 / 2)
    if mo: sh["Mother"] = 1 / 6 if kids else 1 / 3
    if fa and kids: sh["Father"] = 1 / 6
    if dau and not sons: sh["Daughters"] = 1 / 2 if dau == 1 else 2 / 3
    fixed = sum(sh.values())
    if fixed > 1: sh = {k: v / fixed for k, v in sh.items()}; fixed = 1
    rest = 1 - fixed
    if sons: sh["Sons and daughters (2:1)"] = rest
    elif fa and not kids: sh["Father"] = rest
    elif fa and dau: sh["Father"] = sh.get("Father", 0) + rest
    if not sh: st.info("Select at least one heir."); return
    if sum(sh.values()) < 0.999: st.caption("A remainder exists that goes to other relatives, which this tool does not cover.")
    st.dataframe(pd.DataFrame({"Heir": list(sh), "Share": [f"{v:.3f}" for v in sh.values()], "Amount": [fmt(v * estate) for v in sh.values()]}), width="stretch")
    style(px.pie(names=list(sh), values=list(sh.values()), hole=.5), 280)

def reminders():
    st.header("⏰ Reminders"); nz = next_zakat(); st.markdown(f'<div class="rem soon">🪙 <b>Zakat due</b>: {nz} ({(nz - TODAY).days} days)</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([3, 2]); t = c1.text_input("New reminder (bill, fitrana, loan...)"); d = c2.date_input("Date", TODAY)
    if st.button("Add reminder", type="primary") and t: u["rem"].append({"t": t, "d": str(d)}); save(); st.rerun()
    for i, r in sorted(enumerate(u["rem"]), key=lambda x: x[1]["d"]):
        left = (dt.date.fromisoformat(r["d"]) - TODAY).days; x, y = st.columns([6, 1])
        x.markdown(f'<div class="rem {"late" if left < 0 else "soon" if left <= 7 else ""}"><b>{r["t"]}</b>: {r["d"]} ({"overdue" if left < 0 else f"{left} days left"})</div>', unsafe_allow_html=True)
        if y.button("Done", key=f"r{i}"): u["rem"].pop(i); save(); st.rerun()

def learn():
    st.header("📚 Learn")
    for t, b in {"What is nisab?": "Nisab is the minimum wealth after which zakat becomes due. Many scholars use the silver nisab (612.36 g) for cash and mixed wealth. Zakat is generally 2.5% of net zakatable wealth held for one lunar year.",
                 "What is riba?": "Riba is interest, or any guaranteed extra on a loan. Islamic finance uses trade, leasing and profit-sharing instead. Look for products approved by a Shariah board.",
                 "Is a committee (BC) zakatable?": "Scholars discuss this in detail. In general, money you have received or are owed counts as wealth. Ask your scholar about your exact case.",
                 "Budgeting the halal way": "Plan needs first, keep a regular share for savings, and set aside sadaqah. Avoid waste and unnecessary debt.",
                 "Why write down loans?": "The Quran advises writing down debts (Surah Al-Baqarah 2:282). The Qarz module helps you do this."}.items():
        with st.expander(t): st.write(b)

def reports():
    st.header("📄 Reports"); nz = next_zakat()
    md = f"# Zakhira report for {u['name']} ({TODAY})\n\n- Net worth: {fmt(net)}\n- Assets: {fmt(pos)}\n- Debts: {fmt(debt)}\n- Nisab: {fmt(nisab)}\n- Zakat due: {fmt(due)}\n- Zakat paid: {fmt(paid())}\n- Next zakat date: {nz}\n\n## Assets\n" + "".join(f"- {a['type']} {a['note']}: {fmt(val(a))}\n" for a in u["assets"]) + "\n*A guide, not a fatwa.*\n"
    st.markdown(md); st.download_button("Download report (Markdown)", md, "zakhira-report.md")
    if u["flow"]: st.download_button("Download income and expenses (CSV)", pd.DataFrame(u["flow"]).to_csv(index=False), "flow.csv")

def profile():
    st.header("⚙️ Profile")
    if u["photo"]: st.markdown(f'<img class="av" src="data:image/png;base64,{u["photo"]}">', unsafe_allow_html=True)
    up = st.file_uploader("Profile photo", type=["png", "jpg", "jpeg"]); n = st.text_input("Name", u["name"]); zd = st.date_input("Zakat date", dt.date.fromisoformat(u["zdate"]))
    if st.button("Save profile", type="primary"):
        u["name"] = n; u["zdate"] = str(zd)
        if up: u["photo"] = base64.b64encode(up.getvalue()).decode()
        save(); st.rerun()
    st.divider()
    if st.button("✨ Load sample data (replaces your data)"): demo_data(); st.rerun()


# ---------------- Ask Zakhira (FAQ chatbot, runs locally, no external API) ----------------
BASE = os.path.dirname(os.path.abspath(__file__))
UNANS_PATH, FB_PATH = os.path.join(BASE, "unanswered.json"), os.path.join(BASE, "feedback.json")
def _jload(p, default):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return default
def _jsave(p, d):
    try: json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    except Exception: pass   # read-only host: skip silently
@st.cache_data
def load_faq(): return _jload(os.path.join(BASE, "faq.json"), [])
STOP = set("a an the is are am to of in on for and or do does did i my me you your it this that how what why can with at be by from as please".split())
GENERIC = {"zakat", "zakhira", "app", "islam", "islamic", "page", "tell", "explain", "about", "know", "give", "want"}
RU = set("kaise kya kitni kitna hai hain mein mai ka ki ke karun karon nahi nahin mujhe meri mera mere kab kyun kyu bhool hoga hota karna banti kahan kidhar aur se ko ho hoti daalun likhun dikhta".split())
RU_STRONG = {"kaise", "kitni", "kitna", "karun", "karon", "nahi", "meri", "mera", "bhool", "kya", "kyun", "banti", "daalun"}
# spelling variants and Roman Urdu words are mapped to one canonical word, for the question and for the FAQ keywords alike
VARIANTS = {"zakaat": "zakat", "zakah": "zakat", "zakaah": "zakat", "nisaab": "nisab", "nisaaab": "nisab", "sadaqa": "sadaqah", "sadqa": "sadaqah", "sadqah": "sadaqah", "sadaqat": "sadaqah",
            "fitra": "fitrana", "fitrah": "fitrana", "virasat": "wirasat", "miras": "wirasat", "meeras": "wirasat", "jewellery": "jewelry", "jewelery": "jewelry", "zewar": "jewelry", "gehne": "jewelry", "gahne": "jewelry",
            "sona": "gold", "sone": "gold", "chandi": "silver", "qarz": "loan", "udhaar": "loan", "udhar": "loan", "karza": "loan", "kharch": "expense", "kharcha": "expense", "akhrajaat": "expense", "kamai": "income",
            "tankhwah": "salary", "tankhwa": "salary", "tankhah": "salary", "bachat": "saving", "savings": "saving", "umra": "umrah", "shares": "share", "stocks": "stock", "funds": "fund", "masjid": "mosque", "mosques": "mosque",
            "gareeb": "poor", "ghareeb": "poor", "faqeer": "poor", "rishtedar": "relative", "relatives": "relative", "rishtedaron": "relative", "aulad": "children", "bachon": "children", "bacchon": "children",
            "biwi": "wife", "shohar": "husband", "interest": "riba", "sood": "riba", "sud": "riba", "mandatory": "farz", "compulsory": "farz", "obligatory": "farz", "obligation": "farz", "wajib": "farz", "fard": "farz", "reason": "importance", "purpose": "importance", "significance": "importance", "benefits": "importance", "benefit": "importance", "wisdom": "importance", "faida": "importance", "faide": "importance", "ahmiyat": "importance", "maqsad": "importance", "paying": "pay", "giving": "give", "paid": "pay", "gave": "give", "given": "give", "whom": "who", "rented": "rental", "rent": "rental", "fraudulent": "fraud", "faqir": "poor", "fuqara": "poor", "miskin": "needy", "miskeen": "needy", "masakeen": "needy", "kia": "kya", "kiya": "kya", "hay": "hai", "kheti": "agriculture", "fasal": "crops", "dukaan": "shop", "tijarat": "trade"}
LIGHT = STOP | GENERIC | RU
def _stem(w):
    w = VARIANTS.get(w, w)
    if w in STOP or w in GENERIC or w in RU or len(w) <= 3: return w
    return w[:-1] if w.endswith("s") and not w.endswith(("ss", "us", "is")) else w   # crude plural handling
def norm(t):
    t = re.sub(r"[^a-z0-9/.\s]", " ", t.lower()); t = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", t)
    return " ".join(_stem(w) for w in re.sub(r"\s+", " ", t).strip().split())
def toks(t): return [w for w in norm(t).split() if w not in STOP and w not in GENERIC]
def _has(kn, qn): return re.search(r"(?<![a-z0-9])" + re.escape(kn) + r"(?![a-z0-9])", qn) is not None
@st.cache_data
def faq_index():
    faq = load_faq(); docs, docs2, df, df2, vocab = [], [], {}, {}, set()
    for e in faq:
        d = set(toks(e["question"])); vocab |= set(norm(e["question"]).split())
        for k in e["keywords"]: d |= set(toks(k)); vocab |= set(norm(k).split())
        d2 = d | set(toks(e["answer"])); vocab |= set(norm(e["answer"]).split())          # d: question+keywords, d2: also the answer text
        docs.append(d); docs2.append(d2)
        for t in d: df[t] = df.get(t, 0) + 1
        for t in d2: df2[t] = df2.get(t, 0) + 1
    n = max(len(faq), 1); f = lambda c: math.log((n + 1) / (c + 0.5)) + 0.3
    idf = {t: f(c) for t, c in df.items()}; idf2 = {t: f(c) for t, c in df2.items()}
    return {"docs": docs, "docs2": docs2, "idf": idf, "idf2": idf2, "unk": max(idf2.values()) if idf2 else 5.0, "vocab": sorted(vocab)}
def fix_typos(qn):
    voc = set(faq_index()["vocab"]); out = []
    for w in qn.split():
        if len(w) >= 5 and w not in voc and not any(c.isdigit() for c in w):
            m = difflib.get_close_matches(w, list(voc), n=1, cutoff=0.85); out.append(m[0] if m else w)
        else: out.append(w)
    return " ".join(out)
def score(qn, qt, e, i, idx):
    D, D2, idf = idx["docs"][i], idx["docs2"][i], idx["idf"]
    sc = part = 0.0; hit = set(); seen = set(); strong = False; qs = set(qt); qfull = set(qn.split())
    for k in e["keywords"]:
        kn = norm(k)
        if not kn: continue
        kf = frozenset(t for t in kn.split() if t not in STOP)
        if kf in seen: continue                                      # near-duplicate keywords count once
        if _has(kn, qn):
            seen.add(kf); sc += 3.0 if " " in kn else 2.2; hit |= set(kn.split()); strong = strong or (" " in kn)
        elif len(kf) > 1 and kf <= qfull and (kf - LIGHT): seen.add(kf); sc += 2.6; hit |= kf; strong = True   # same words, different order
        else:
            kt = set(kn.split()); ov = len(kt & qs)
            if len(kt) > 1 and ov: part += 1.2 * ov / len(kt)
    sc += min(part, 3.0); cov2 = 0.0; nm = 0
    if qs:
        tot = sum(idf.get(t, 1.0) for t in qs)
        sc += 2 * sum(idf.get(t, 1.0) for t in hit & qs) / tot       # how much of the question the matched keywords explain
        sc += 3 * sum(idf.get(t, 1.0) for t in qs & D) / tot         # weighted overlap with the entry's question and keywords
        idf2, unk = idx["idf2"], idx["unk"]; tot2 = sum(idf2.get(t, unk) for t in qs)
        cov2 = sum(idf2.get(t, unk) for t in qs & D2) / tot2         # share of the question's words found anywhere in this entry (unknown words count heavily)
        nm = len(qs & D2)
    fz = difflib.SequenceMatcher(None, qn, norm(e["question"])).ratio()
    return sc + 2 * fz + 2 * cov2, bool(hit), fz, strong, cov2, nm
def accepted(x):
    sc, e, hit, fz, strong, cov2, nm = x
    if sc < THRESH: return False
    if strong or fz >= 0.6: return True
    if hit and cov2 >= 0.7: return True                  # a single keyword is only trusted when the rest of the question fits the entry too
    return (not hit) and cov2 >= 0.8 and nm >= 2         # no keyword at all: needs a very close match in wording
def _rank(qn, qt, faq):
    idx = faq_index(); out = []
    for i, e in enumerate(faq):
        sc, hit, fz, strong, cov2, nm = score(qn, qt, e, i, idx); out.append((sc, e, hit, fz, strong, cov2, nm))
    return sorted(out, key=lambda x: -x[0])
THRESH = 3.6
PAGE_OF = {"m_dash": 0, "m_barakah": 0, "m_asset_add": 1, "m_gold_add": 1, "m_tola": 1, "m_asset_fix": 1, "m_house": 1, "m_zakat_calc": 2, "m_rates": 2, "m_formula": 2, "z_nisab": 2, "z_below": 2, "z_remaining": 2, "p_wrong": 2,
           "m_income": 3, "m_503020": 3, "m_goals": 4, "m_goal_monthly": 4, "m_qarz": 5, "m_settle": 5, "z_debts": 5, "z_bc": 5, "m_invest": 6, "m_halalscreen": 6, "m_real": 6, "m_giving": 7, "m_export": 7, "z_paid": 7, "m_fitrana": 8, "m_qurbani": 8,
           "m_inherit": 9, "m_inherit_limits": 9, "m_rem": 10, "m_remcolors": 10, "m_learn": 11, "m_reports": 12, "m_photo": 13, "m_profile": 13, "gs_sample": 0,
           "z_what": 11, "z_important": 11, "z_receive": 11, "z_whopays": 11, "z_pillars": 11, "z_sadaqah": 7, "z_howpay": 7, "z_business": 1, "z_bankacct": 1, "z_salary": 1, "z_shares": 1, "z_loansgiven": 5, "z_rent": 1, "z_riba": 11}
def support_text():
    try: return f"You can write to {st.secrets['SUPPORT_EMAIL']}."
    except Exception: return "Please contact the person who shared the app with you."
def render_answer(e, ur=False):
    txt = (e["answer_ur"] if ur and e.get("answer_ur") else e["answer"]).replace("{support}", support_text())
    if e.get("flag") == "scholar" and "scholar" not in txt.lower(): txt += "\n\n*For a final ruling, please confirm with a qualified scholar.*"
    if e.get("flag") == "invest" and "financial advice" not in txt.lower(): txt += "\n\n*This is not financial advice. Verify before you decide.*"
    if e.get("links"): txt += "\n\n**Read more:** " + " · ".join(f"[{l[0]}]({l[1]})" for l in e["links"])
    return txt
def personal(qn):
    mine = re.search(r"\b(my|mine|meri|mera|mere|apni|current)\b", qn) is not None
    if re.search(r"(next zakat|agli zakat|zakat kab|when.*zakat|zakat.*when)", qn) and (mine or re.search(r"next|agli|kab", qn)):
        nz = next_zakat(); return f"Your next zakat date is **{nz}**, in {(nz - TODAY).days} days. Open 🧮 Zakat for the full breakdown.", 2
    own = re.search(r"\b(my|mine|meri|mera|mere|apni)\b( \w+){0,2} zakat\b", qn) or re.search(r"(how much|kitni|kitna) zakat.*(i owe|do i|mujh|mujhe|banti|banegi)", qn) or "zakat kitni banti" in qn
    if own and re.search(r"(due|owe|kitni|kitna|how much|banti|banegi|amount|total|what is|kya hai|show|tell)", qn):
        if net >= nisab: return f"Based on your records, your zakat due is **{fmt(due)}** (2.5% of net wealth {fmt(net)}). You have recorded {fmt(paid())} as paid, so **{fmt(max(0, due - paid()))}** remains. Check that your gold and silver rates are current. For a final ruling, please confirm with a qualified scholar.", 2
        return f"Your net wealth {fmt(net)} is below the nisab {fmt(nisab)}, so no zakat is due based on your records. For a final ruling, please confirm with a qualified scholar.", 2
    if mine and re.search(r"(net worth|net wealth|total wealth|total assets)", qn): return f"Your net worth is **{fmt(net)}** (assets and loans owed to you {fmt(pos)}, minus debts {fmt(debt)}).", 0
    if (mine or "current" in qn) and "nisab" in qn: return f"At your silver rate of {fmt(u['rates']['silver'])} per gram, the nisab (612.36 g of silver) is **{fmt(nisab)}**.", 2
    if mine and re.search(r"(paid|given|diya|ada)", qn) and re.search(r"(zakat|sadaqah|giving)", qn): return f"You have recorded **{fmt(paid())}** as zakat paid and {fmt(sum(t['amt'] for t in u['txs']))} given in total.", 7
    return None
def _clean_log(t):
    t = re.sub(r"\S+@\S+", "", t.lower()); t = re.sub(r"\d+", "#", t); return re.sub(r"\s+", " ", t).strip()[:120]
AI_SYSTEM = ("You are the help assistant inside Zakhira, a halal personal-finance and zakat app. Answer only questions about zakat, Islamic personal finance, "
             "inheritance basics and how to use the app. Use the reference FAQ entries as your main source. Be accurate, simple and under 120 words. "
             "Never issue a fatwa or religious ruling: say that scholars may differ and that the user should confirm with a qualified scholar. "
             "Never invent app features, links or quotations. If the question is outside this scope, say so politely. Do not ask for personal data.")
def ai_fallback(raw, ranked):
    """Optional: used only when ANTHROPIC_API_KEY is stored in Streamlit Secrets. Sends only the question and FAQ text, never user data."""
    try: key = st.secrets["ANTHROPIC_API_KEY"]
    except Exception: return None
    n = st.session_state.get("ai_used", 0)
    if n >= 15: return None                                  # per-session limit
    ctx = "\n\n".join(f"Q: {x[1]['question']}\nA: {x[1]['answer']}" for x in ranked[:6])
    body = json.dumps({"model": "claude-haiku-5-5", "max_tokens": 400, "system": AI_SYSTEM,
                       "messages": [{"role": "user", "content": f"Reference FAQ entries:\n{ctx}\n\nUser question: {raw[:300]}"}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: data = json.load(r)
        txt = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text").strip()
    except Exception: return None
    if not txt: return None
    st.session_state["ai_used"] = n + 1
    return txt + "\n\n*AI-generated answer: it may be less reliable than the verified answers. For a final ruling, please confirm with a qualified scholar.*"
def reply(q):
    raw = q.strip(); qn = fix_typos(norm(raw)); qt = toks(qn); words = qn.split()
    if re.search(r"\d{12,}", re.sub(r"[\s-]", "", raw)):
        return {"text": "Please do not type card, bank account or ID numbers here. Zakhira never needs them.", "id": None, "related": [], "page": None}
    if qn in {"hi", "hello", "hey", "salam", "assalamualaikum", "assalamu alaikum", "asalam o alaikum", "aoa"}:
        return {"text": "Wa alaikum assalam! Ask me about zakat, Islamic finance, inheritance or how to use any page, or pick a quick question.", "id": None, "related": [], "page": None}
    if re.search(r"\b(thanks|thank you|shukriya|jazakallah)\b", qn):
        return {"text": "You are welcome! Ask me anything else.", "id": None, "related": [], "page": None}
    ur = len(RU & set(words)) >= 2 or bool(RU_STRONG & set(words))
    p = personal(qn)
    if p: return {"text": p[0], "id": None, "related": [], "page": p[1]}
    ranked = _rank(qn, qt, load_faq())
    if ranked and accepted(ranked[0]):
        e = ranked[0][1]; rel = [x[1]["id"] for x in ranked[1:4] if x[0] >= THRESH * 0.55 and (x[2] or x[5] >= 0.5)]
        return {"text": render_answer(e, ur), "id": e["id"], "related": rel, "page": e.get("page", PAGE_OF.get(e["id"]))}
    cl = _clean_log(raw)
    if cl:
        un = _jload(UNANS_PATH, {}); un[cl] = un.get(cl, 0) + 1; _jsave(UNANS_PATH, un)
    near = next((i for k, i in KEYS.items() if _has(k, qn)), None)
    sug = [x[1]["id"] for x in ranked[:3] if x[0] >= 2.0]
    ai_txt = ai_fallback(raw, ranked)
    if ai_txt: return {"text": ai_txt, "id": None, "related": sug, "page": near, "suggest": True}
    txt = ("I do not have a verified answer for that. I cover the basics of zakat, Islamic finance, inheritance and how to use Zakhira. For detailed religious questions please ask a qualified scholar. Try different words, or pick a suggestion below."
           + (f" The closest page may be **{PAGES[near]}**." if near is not None else ""))
    return {"text": txt, "id": None, "related": sug, "page": near, "suggest": True}
def _ask(t): st.session_state["pending"] = t
def _goto(p): st.session_state["page"] = p
def _vote(i, v):
    m = st.session_state["chat"][i]; m["voted"] = v
    if m.get("id"):
        fb = _jload(FB_PATH, {}); d = fb.setdefault(m["id"], {"up": 0, "down": 0}); d[v] += 1; _jsave(FB_PATH, fb)
def _is_admin():
    try: return me == str(st.secrets["ADMIN_EMAIL"]).strip().lower()
    except Exception: return False
def ask():
    st.header("💬 Ask Zakhira")
    st.caption("Answers about zakat, Islamic finance, inheritance and this app. This is general guidance, not a religious ruling.")
    chat = st.session_state.setdefault("chat", []); pend = st.session_state.pop("pending", None)
    faq_list = load_faq(); faq = {e["id"]: e for e in faq_list}
    with st.expander("📖 Browse and search all questions"):
        cats = ["All"] + sorted({e["category"] for e in faq_list}); c1, c2 = st.columns([1, 2])
        cat = c1.selectbox("Category", cats, key="faqcat"); sq = c2.text_input("Search", key="faqsearch", placeholder="e.g. jewelry, salary, murabaha, fitrana")
        items = [e for e in faq_list if cat == "All" or e["category"] == cat]
        if sq.strip():
            qn2 = fix_typos(norm(sq)); qt2 = toks(qn2); idx = faq_index(); pos = {e["id"]: i for i, e in enumerate(faq_list)}; found = []
            for e in items:
                sc, hit = score(qn2, qt2, e, pos[e["id"]], idx)[:2]
                plain = len(qn2) >= 3 and qn2 in norm(e["question"] + " " + e["answer"] + " " + " ".join(e["keywords"]))
                if (sc >= 2.5 and hit) or plain: found.append((sc + (2 if plain else 0), e))
            items = [e for _, e in sorted(found, key=lambda x: -x[0])]
        st.caption(f"{len(items)} question(s)" + (" - showing the first 25" if len(items) > 25 else ""))
        for e in items[:25]:
            st.markdown(f"**{e['question']}**"); st.markdown(render_answer(e)); st.divider()
    QUICK = ["How do I calculate my zakat?", "Who can receive zakat?", "What is nisab?", "Is zakat due on jewelry?", "How do I record a loan?", "What is my zakat due?", "What is riba?", "How do I install the Android app?"]
    with st.expander("Quick questions", expanded=not chat):
        cols = st.columns(2)
        for i, qq in enumerate(QUICK): cols[i % 2].button(qq, key=f"qq{i}_{len(chat)}", on_click=_ask, args=(qq,))
    q = st.chat_input("Ask about zakat, Islamic finance or the app...") or pend
    if q:
        chat.append({"role": "user", "content": q}); r = reply(q)
        chat.append({"role": "assistant", "content": r["text"], "id": r["id"], "related": r["related"], "page": r["page"], "suggest": r.get("suggest", False)})
    if not chat:
        with st.chat_message("assistant"): st.markdown("Assalamualaikum! I can answer common questions about zakat, Islamic finance and inheritance, and explain every page of Zakhira. You can write in English or Roman Urdu.")
    for m in chat:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    if chat and chat[-1]["role"] == "assistant":
        i = len(chat) - 1; m = chat[-1]; c = st.columns([1, 1, 4])
        if m.get("id") and not m.get("voted"):
            c[0].button("👍", key=f"up{i}", on_click=_vote, args=(i, "up")); c[1].button("👎", key=f"dn{i}", on_click=_vote, args=(i, "down"))
        elif m.get("voted"): c[0].caption("Thanks for the feedback!")
        if m.get("page") is not None: st.button(f"Open {PAGES[m['page']]}", key=f"pg{i}", on_click=_goto, args=(PAGES[m["page"]],))
        for j, rid in enumerate(m.get("related") or []):
            if rid in faq: st.button(("Did you mean: " if m.get("suggest") else "Related: ") + faq[rid]["question"], key=f"rel{i}_{j}", on_click=_ask, args=(faq[rid]["question"],))
    if chat: st.button("Clear chat", key="clr", on_click=lambda: st.session_state.update(chat=[]))
    if _is_admin():
        with st.expander("Admin: top unanswered questions and feedback"):
            un = _jload(UNANS_PATH, {})
            st.dataframe(pd.DataFrame(sorted(un.items(), key=lambda x: -x[1])[:20], columns=["question", "times asked"]), width="stretch") if un else st.caption("No unanswered questions yet.")
            fb = _jload(FB_PATH, {})
            if fb: st.dataframe(pd.DataFrame([{"entry": k, "up": v["up"], "down": v["down"]} for k, v in fb.items()]).sort_values("down", ascending=False), width="stretch")

dict(zip(PAGES, [dashboard, assets, zakat, flow, goals, qarz, invest, giving, seasonal, inherit, reminders, learn, reports, profile, ask]))[page]()
