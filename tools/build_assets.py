"""NEURAL OS: emerald holographic profile. Generates every SVG in ../assets.
Run: python tools/build_assets.py   (edit the DATA section to change content)
All 3D motion is real: each frame of every rotating solid is computed here."""
import math, os, random, textwrap, itertools, shutil
from html import escape as e

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
random.seed(26)

# ---------- palette & type ----------
BG, PANEL = "#030907", "#061410"
E1, E2, E3 = "#3ee0a5", "#14966b", "#0b3d2e"   # emerald / mid / deep
G, G2 = "#d9bd84", "#a8854a"                   # champagne gold
TXT, DIM = "#efe9dc", "#7f938a"
FUT = "'Orbitron','Rajdhani','Eurostile','Bank Gothic','Segoe UI',sans-serif"
MONO = "'JetBrains Mono','Fira Code',Consolas,monospace"

CSS = f'''
  .fut{{font-family:{FUT};font-weight:600}} .serif{{font-family:'Cormorant Garamond','Playfair Display',Didot,Georgia,serif}} .mono{{font-family:{MONO}}}
  .lbl{{font-family:{MONO};font-size:11px;letter-spacing:3px;fill:{G}}}
  .dim{{fill:{DIM}}}
  .blink{{animation:bl 1.1s steps(1) infinite}} @keyframes bl{{50%{{opacity:0}}}}
  .flick{{animation:fl 7s infinite}} @keyframes fl{{0%,91%,100%{{opacity:1}}92%{{opacity:.25}}93%{{opacity:1}}95%{{opacity:.5}}96%{{opacity:1}}}}
  .boot{{animation:boot 1.1s ease-out both}} @keyframes boot{{from{{opacity:0;transform:translateX(-12px)}}to{{opacity:1;transform:none}}}}
  .d1{{animation-delay:.25s}}.d2{{animation-delay:.5s}}.d3{{animation-delay:.75s}}.d4{{animation-delay:1s}}.d5{{animation-delay:1.25s}}
'''

def svg(w, h, body, css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <filter id="gl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <filter id="gl2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <linearGradient id="em" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf3df"/><stop offset=".5" stop-color="{G}"/><stop offset="1" stop-color="#c7a564"/></linearGradient>
    <linearGradient id="sheen" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".035"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{E1}" stop-opacity="0"/><stop offset=".9" stop-color="{E1}" stop-opacity=".05"/><stop offset="1" stop-color="{E1}" stop-opacity=".22"/></linearGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="{E1}" opacity=".018"/></pattern>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{E2}" opacity=".18"/></pattern>
    <style>{CSS}{css}</style>
  </defs>
  <rect width="{w}" height="{h}" fill="{BG}"/>
{body}
</svg>
'''

def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", name)

# ---------- HUD primitives ----------
def hud(x, y, w, h, label=None, ident=None, c=18):
    fill = f'fill="{PANEL}" fill-opacity=".55"' if label else 'fill="none"'   # frame-only huds sit on top of art
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {fill} stroke="{E2}" stroke-opacity=".22"/>']
    for (px, py, dx, dy) in ((x, y, 1, 1), (x+w, y, -1, 1), (x, y+h, 1, -1), (x+w, y+h, -1, -1)):
        s.append(f'<path d="M{px} {py+dy*c} V{py} H{px+dx*c}" fill="none" stroke="{G}" stroke-width="1.4"/>')
    if label:
        s.append(f'<circle cx="{x+24}" cy="{y+26}" r="3" fill="{E1}" class="blink"/>')
        s.append(f'<text class="lbl" x="{x+38}" y="{y+30}">{e(label)}</text>')
        s.append(f'<line x1="{x+16}" y1="{y+44}" x2="{x+w-16}" y2="{y+44}" stroke="{E2}" stroke-opacity=".18"/>')
    s.append(f'<rect x="{x}" y="{y}" width="{w*.3:.0f}" height="{h}" fill="url(#sheen)"><animate attributeName="x" values="{x-w*.3:.0f};{x+w:.0f}" dur="9s" repeatCount="indefinite"/></rect>')
    if ident:
        s.append(f'<text class="lbl dim" x="{x+w-22}" y="{y+30}" text-anchor="end">{e(ident)}</text>')
    return "\n".join(s)

def beam(w, h, dur=6):
    return (f'<rect x="0" width="{w}" height="60" fill="url(#beam)">'
            f'<animate attributeName="y" values="-60;{h}" dur="{dur}s" repeatCount="indefinite"/></rect>')

def grid_floor(w, top, bottom, n=12, dur=3):
    vx = w / 2
    s = [f'<clipPath id="floor"><rect x="0" y="{top}" width="{w}" height="{bottom-top}"/></clipPath>',
         f'<g clip-path="url(#floor)" stroke="{E1}" fill="none">']
    for i in range(-20, 21):
        s.append(f'<line x1="{vx}" y1="{top-60}" x2="{vx + i*130}" y2="{bottom}" stroke-opacity=".12"/>')
    F = 20
    for i in range(n):
        ys = [f"{top + (bottom-top)*((i + f/F)/n)**2:.1f}" for f in range(F + 1)]
        vals = ";".join(ys)
        s.append(f'<line x1="0" x2="{w}" y1="{ys[0]}" y2="{ys[0]}" stroke-opacity="{.05 + .3*i/n:.2f}">'
                 f'<animate attributeName="y1" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y2" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></line>')
    s.append('</g>')
    s.append(f'<rect x="0" y="{top}" width="{w}" height="40" fill="{BG}" opacity=".85"/>')
    return "\n".join(s)

def stars(w, h, n=60):
    out = []
    for _ in range(n):
        x, y = random.uniform(0, w), random.uniform(0, h)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.choice((.6,.9,1.3))}" fill="{E1}">'
                   f'<animate attributeName="opacity" values=".1;.9;.1" dur="{random.uniform(2,6):.1f}s" begin="{random.uniform(0,5):.1f}s" repeatCount="indefinite"/></circle>')
    return "\n".join(out)

# ---------- real 3D ----------
PHI = (1 + 5 ** .5) / 2
def edges_by_min(verts):
    ds = [(math.dist(a, b), i, j) for (i, a), (j, b) in itertools.combinations(enumerate(verts), 2)]
    m = min(d for d, _, _ in ds)
    return [(i, j) for d, i, j in ds if abs(d - m) < 1e-6]

SOLIDS = {
    "cube": [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)],
    "octa": [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],
    "tetra": [(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)],
    "icosa": [p for a in (-1,1) for b in (-PHI,PHI) for p in ((0,a,b),(a,b,0),(b,0,a))],
    "dodeca": ([(x,y,z) for x in (-1,1) for y in (-1,1) for z in (-1,1)] +
               [p for a in (-1/PHI,1/PHI) for b in (-PHI,PHI) for p in ((0,a,b),(a,b,0),(b,0,a))]),
}

def rot3(p, ax, ay, az=0):
    x, y, z = p
    y, z = y*math.cos(ax) - z*math.sin(ax), y*math.sin(ax) + z*math.cos(ax)
    x, z = x*math.cos(ay) + z*math.sin(ay), -x*math.sin(ay) + z*math.cos(ay)
    x, y = x*math.cos(az) - y*math.sin(az), x*math.sin(az) + y*math.cos(az)
    return x, y, z

def proj(p, cx, cy, s, d=4.5):
    k = d / (d + p[2])
    return cx + p[0]*s*k, cy + p[1]*s*k

def solid(name, cx, cy, size, dur=14, F=40, spin=(1, 2), width=1.4):
    verts = SOLIDS[name]
    r = max(math.dist(v, (0,0,0)) for v in verts)
    verts = [tuple(c / r for c in v) for v in verts]
    ed = edges_by_min(verts)
    frames = []
    for f in range(F + 1):
        t = 2 * math.pi * f / F
        P = [proj(rot3(v, t*spin[0] + .4, t*spin[1]), cx, cy, size) for v in verts]
        frames.append(" ".join(f"M{P[i][0]:.1f} {P[i][1]:.1f}L{P[j][0]:.1f} {P[j][1]:.1f}" for i, j in ed))
    v = ";".join(frames)
    return (f'<path d="{frames[0]}" fill="none" stroke="{G}" stroke-width="4" stroke-opacity=".07"><animate attributeName="d" values="{v}" dur="{dur}s" repeatCount="indefinite"/></path>'
            f'<path d="{frames[0]}" fill="none" stroke="{E1}" stroke-width="{width*.8:.2f}" stroke-linecap="round" filter="url(#gl)">'
            f'<animate attributeName="d" values="{v}" dur="{dur}s" repeatCount="indefinite"/></path>')

def tesseract(cx, cy, size, dur=18, F=60):
    V = list(itertools.product((-1, 1), repeat=4))
    ed = [(i, j) for i, j in itertools.combinations(range(16), 2) if sum(a != b for a, b in zip(V[i], V[j])) == 1]
    frames = []
    for f in range(F + 1):
        t = 2 * math.pi * f / F
        P = []
        for x, y, z, w in V:
            x, w = x*math.cos(t) - w*math.sin(t), x*math.sin(t) + w*math.cos(t)          # XW plane
            b = t + .3                                                                     # YZ plane
            y, z = y*math.cos(b) - z*math.sin(b), y*math.sin(b) + z*math.cos(b)
            k = 2.2 / (3.2 - w)
            P.append(proj(rot3((x*k, y*k, z*k), .35, .6), cx, cy, size, d=5))
        frames.append(" ".join(f"M{P[i][0]:.1f} {P[i][1]:.1f}L{P[j][0]:.1f} {P[j][1]:.1f}" for i, j in ed))
    vals = ";".join(frames)
    return (f'<path d="{frames[0]}" fill="none" stroke="{G}" stroke-width="4" stroke-opacity=".10" filter="url(#gl2)"><animate attributeName="d" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></path>'
            f'<path d="{frames[0]}" fill="none" stroke="{E1}" stroke-width="1.1" stroke-linecap="round" filter="url(#gl)"><animate attributeName="d" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></path>')

def sphere(cx, cy, r, dur=20, F=36):
    lines = []
    for lat in (-60, -30, 0, 30, 60):
        a = math.radians(lat)
        lines.append([(math.cos(a)*math.cos(math.radians(g)), math.sin(a), math.cos(a)*math.sin(math.radians(g))) for g in range(0, 361, 15)])
    for lon in range(0, 180, 30):
        b = math.radians(lon)
        lines.append([(math.cos(math.radians(g))*math.cos(b), math.sin(math.radians(g)), math.cos(math.radians(g))*math.sin(b)) for g in range(0, 361, 15)])
    frames = []
    for f in range(F + 1):
        t = 2 * math.pi * f / F
        frames.append(" ".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in (proj(rot3(p, .4, t), cx, cy, r) for p in ln)) for ln in lines))
    return (f'<path d="{frames[0]}" fill="none" stroke="{E1}" stroke-opacity=".75" stroke-width="1" filter="url(#gl)">'
            f'<animate attributeName="d" values="{";".join(frames)}" dur="{dur}s" repeatCount="indefinite"/></path>')


def _ll(lat, lon):
    a, b = math.radians(lat), math.radians(lon)
    return (math.cos(a)*math.sin(b), -math.sin(a), math.cos(a)*math.cos(b))

def dot_globe(cx, cy, R, n=300, F=36, dur=40, hub=(33.7, 73.0), cities=()):
    ga = math.pi * (3 - 5 ** .5)
    pts = [(math.cos(ga*i)*math.sqrt(1-(1-2*(i+.5)/n)**2), 1-2*(i+.5)/n, math.sin(ga*i)*math.sqrt(1-(1-2*(i+.5)/n)**2)) for i in range(n)]
    H0 = _ll(*hub)
    arcs = []
    for c in cities:
        B = _ll(*c)
        om = math.acos(max(-1, min(1, sum(a*b for a, b in zip(H0, B)))))
        line = []
        for k in range(25):
            u = k / 24
            w1, w2 = math.sin((1-u)*om)/math.sin(om), math.sin(u*om)/math.sin(om)
            lift = 1 + .22*math.sin(math.pi*u)
            line.append(tuple((w1*a + w2*b)*lift for a, b in zip(H0, B)))
        arcs.append(line)
    tilt = .38
    D, A, C = [], [[] for _ in arcs], []
    for f in range(F + 1):
        t = 2*math.pi*f/F
        P = [proj(rot3(p, tilt, t), cx, cy, R, d=6) for p in pts]
        D.append(" ".join(f"M{x:.0f} {y:.0f}h0" for x, y in P))
        for i, ln in enumerate(arcs):
            Q = [proj(rot3(p, tilt, t), cx, cy, R, d=6) for p in ln]
            A[i].append("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in Q))
        cs = [proj(rot3(_ll(*c), tilt, t), cx, cy, R, d=6) for c in (hub,) + tuple(cities)]
        C.append(" ".join(f"M{x:.1f} {y:.1f}h0" for x, y in cs))
    an = lambda v: f'<animate attributeName="d" values="{";".join(v)}" dur="{dur}s" repeatCount="indefinite"/>'
    out = [f'<circle cx="{cx}" cy="{cy}" r="{R*1.02:.0f}" fill="{E1}" opacity=".04" filter="url(#gl2)"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{E1}" stroke-opacity=".12"/>',
           f'<path d="{D[0]}" stroke="{E1}" stroke-opacity=".85" stroke-width="2.6" stroke-linecap="round">{an(D)}</path>']
    for i, v in enumerate(A):
        out.append(f'<path d="{v[0]}" fill="none" stroke="{G}" stroke-opacity=".35" stroke-width="1">{an(v)}</path>')
        out.append(f'<path d="{v[0]}" fill="none" stroke="#fbf3df" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="10 200" filter="url(#gl)">{an(v)}'
                   f'<animate attributeName="stroke-dashoffset" values="0;-210" dur="{2.2+i*.3:.1f}s" repeatCount="indefinite"/></path>')
    out.append(f'<path d="{C[0]}" stroke="{G}" stroke-width="6" stroke-linecap="round" filter="url(#gl)">{an(C)}</path>')
    return "\n".join(out)

def hud_rings(cx, cy, r):
    s = [f'<g fill="none" stroke="{E1}">',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke-opacity=".25" stroke-dasharray="2 8"><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="40s" repeatCount="indefinite"/></circle>',
         f'<circle cx="{cx}" cy="{cy}" r="{r+16}" stroke="{G}" stroke-opacity=".7" stroke-width="1.2" stroke-dasharray="60 {2*math.pi*(r+16)/3-60:.0f}" filter="url(#gl)"><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="18s" repeatCount="indefinite"/></circle>']
    for k in range(72):
        a = 2*math.pi*k/72; l = 10 if k % 6 == 0 else 4
        s.append(f'<line x1="{cx+(r+28)*math.cos(a):.1f}" y1="{cy+(r+28)*math.sin(a):.1f}" x2="{cx+(r+28+l)*math.cos(a):.1f}" y2="{cy+(r+28+l)*math.sin(a):.1f}" stroke-opacity=".35"/>')
    s.append('</g>')
    return "\n".join(s)

def chips(x, y, items, maxx):
    s, cx = [], x
    for it in items:
        w = len(it) * 7.2 + 18
        if cx + w > maxx: break
        s.append(f'<rect x="{cx}" y="{y-14}" width="{w:.0f}" height="22" fill="{E3}" fill-opacity=".25" stroke="{G}" stroke-opacity=".35"/>'
                 f'<text class="mono" x="{cx+9}" y="{y+1}" font-size="11" fill="{TXT}">{e(it)}</text>')
        cx += w + 8
    return "\n".join(s)

# ======================================================================
# DATA
# ======================================================================
FACTS = [("CURRENT_ROLE", "AI, CV & OSINT Engineer @ Vision Tech 360"),
         ("FOUNDER", "XtarzVA · XtarzLab"),
         ("PROGRAM", "NIC Islamabad, Cohort 5"),
         ("HONOURS", "Winner NACTA 2026 · Runner-up TMUC 2026"),
         ("FOCUS", "Agentic AI · RAG/GraphRAG · OSINT · CV"),
         ("LOCATION", "Islamabad, PK · UTC+5 · Remote-ready")]
BIO = ("I build AI systems and open-source intelligence tools: agents that act on real data, "
       "pipelines that turn public signals into evidence, and full-stack products people use every day.")

PROJECTS = [  # (slug, category, title, desc, metric, stack, live, shape)
    ("xtarzva", "VENTURE // AGENTIC AI", "XtarzVA",
     "AI agent swarm that discovers trending products on TikTok and Reddit and validates profit margins for Shopify sellers.",
     "MY STARTUP · NIC ISLAMABAD", ["Python", "LangChain", "OpenAI", "Shopify API", "Redis"], "https://xtarzva.site", "dodeca"),
    ("attestra", "AI ASSURANCE // CRYPTO", "Attestra",
     "AI agents audit GitHub repos and live websites; reviewed findings earn an Ed25519-signed, publicly verifiable certificate.",
     "SIGNED · VERIFIABLE AUDITS", ["LangGraph", "LiteLLM", "FastAPI", "React", "MongoDB", "gVisor"], "https://attestra-five.vercel.app/", "icosa"),
    ("scalesqr", "OSINT // GROWTH", "ScaleSqr",
     "Finds companies losing customers to technical flaws from public web signals, then prepares evidence-backed outreach.",
     "SIGNALS → EVIDENCE", ["OSINT", "Scraping", "GenAI", "Next.js"], "https://scale-sqr-frontend.vercel.app/", "octa"),
    ("newsmap", "OSINT // GEOSPATIAL", "OSINT News Map",
     "Geo-locates the news: plots each story's source and the places it mentions, linking stories to a live map.",
     "STORIES, MAPPED", ["Geocoding", "NLP", "Map Viz"], None, "sphere"),
    ("cvd", "HEALTH AI // AWARD", "CVD Risk Intel",
     "ECG + clinical-marker model for cardiovascular risk. Winner of the NACTA AI & Innovation Hackathon 2026.",
     "98% ACCURACY · WINNER", ["TensorFlow", "FastAPI", "React", "Docker"], "https://cardio-ai-frontend.vercel.app/", "icosa"),
    ("thyroid", "RESEARCH // DEEP LEARNING", "Thyroid CNN-GAT",
     "Hybrid CNN + graph attention network for detecting thyroid abnormalities in medical imaging.",
     "92.48% ACCURACY", ["PyTorch", "CNN-GAT", "Flutter"], None, "tetra"),
    ("socialx", "AGENTIC CONTENT", "SocialX",
     "Agentic content platform: research, generation and cross-platform publishing in one autonomous pipeline.",
     "RESEARCH → PUBLISH", ["Next.js", "FastAPI", "GPT-4", "PostgreSQL"], "https://social-x-rouge-eight.vercel.app/", "cube"),
    ("study", "EDTECH // KNOWLEDGE GRAPHS", "StudyAssistant",
     "Adaptive learning that turns any subject into a personalised knowledge graph and an evolving study plan.",
     "PERSONALISED GRAPHS", ["OpenAI", "React", "Node.js", "MongoDB"], None, "dodeca"),
    ("budgeter", "FINTECH", "Budgeter",
     "Personal finance with AI expense categorisation, receipt scanning, investments, goals and forecasting.",
     "AI-NATIVE FINANCE", ["React", "Node.js", "MongoDB", "Stripe"], "https://bughter.vercel.app/", "octa"),
    ("clients", "CLIENT COMMISSIONS", "Web Builds",
     "Alpha Elite Fitness, Rebel Gym and RestoreMotion: conversion-focused sites for fitness and physio brands.",
     "3 LIVE CLIENT SITES", ["Next.js", "Tailwind", "Framer Motion"], "https://alphaelitefitness.vercel.app/", "cube"),
]

ORBITS = [["LangGraph", "LangChain", "RAG", "GraphRAG", "PyTorch", "TensorFlow", "OpenAI"],
          ["OpenCV", "ByteTrack", "BoT-SORT", "GANs", "DNS·WHOIS", "CT Logs", "Playwright", "Geocoding"],
          ["Python", "FastAPI", "Node.js", "Next.js", "React", "TypeScript", "PostgreSQL", "Redis", "Docker", "AWS"]]

EXPERIENCE = [("2025→NOW", "AI · CV · OSINT Engineer", "Vision Tech 360"),
              ("2026", "Founder", "XtarzVA · NIC Cohort 5"),
              ("2025", "Agentic AI Apprentice", "AISkillBridge · Top 1%"),
              ("2023→NOW", "Founder & CEO", "XtarzLab")]
HONOURS = [("2026", "WINNER", "NACTA AI Hackathon"),
           ("2026", "RUNNER-UP", "TMUC AI Hackathon"),
           ("2026", "SELECTED", "NIC Islamabad C5"),
           ("—", "RECOGNISED", "K2X, City Univ. Peshawar")]

FIGURES = [("10+", "PRODUCTS SHIPPED", .85), ("98%", "PEAK ACCURACY", .98), ("02", "HACKATHON PODIUMS", .66), ("3+", "YEARS IN AI", .6)]

ARCHIVE = [("CardioAI", "CVD risk assessment, predecessor of CVD Risk Intel"),
           ("XtarzLearn", "AI study companion: quizzes, proposals, roadmaps"),
           ("LiverCare AI", "Deep-learning liver disease prediction"),
           ("RebelGym", "High-performance gym landing page"),
           ("SocialX v1", "Social automation: scheduling, posting, tracking")]

# ======================================================================
# HERO
# ======================================================================
W, H = 1200, 620
CITIES = ((51.5, -0.1), (40.7, -74.0), (25.2, 55.3), (1.35, 103.8), (37.8, -122.4), (35.7, 139.7), (-33.9, 151.2))
def reveal(i, y, size, text):
    return (f'<clipPath id="rv{i}"><rect x="0" y="{y-size}" width="1200" height="{size*1.15:.0f}"/></clipPath>'
            f'<g clip-path="url(#rv{i})"><text class="fut" x="76" y="{y}" font-size="{size}" letter-spacing="7" fill="url(#em)">'
            f'<animate attributeName="y" values="{y+size*1.1:.0f};{y}" dur="1.2s" begin="{.3+i*.25:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/>{e(text)}</text></g>')
write("hero.svg", svg(W, H, f'''
  <rect width="{W}" height="{H}" fill="url(#dots)" opacity=".5"/>
  {stars(W, H, 50)}
  {dot_globe(880, 300, 215, cities=CITIES)}
  <text class="lbl dim" x="880" y="560" text-anchor="middle">ISLAMABAD → WORLD  ·  LIVE SIGNAL MESH</text>
  <text class="lbl boot" x="80" y="118">● NEURAL_OS · v26.12</text>
  <line class="boot" x1="80" y1="134" x2="300" y2="134" stroke="{G}" stroke-opacity=".5"/>
  {reveal(0, 222, 76, "MUHAMMAD")}
  {reveal(1, 306, 76, "SHAYAN UMAR")}
  <text class="serif boot d4" x="80" y="366" font-size="27" font-style="italic" fill="{TXT}">Engineering intelligence from the</text>
  <text class="serif boot d4" x="80" y="400" font-size="27" font-style="italic" fill="{TXT}">world's public signals.</text>
  <g class="mono boot d5" font-size="12" letter-spacing="3">
    <text x="80" y="456" fill="{E1}">AI ENGINEER  ·  OSINT ENGINEER  ·  SENIOR FULL-STACK</text>
    <text x="80" y="482" fill="{DIM}">FOUNDER, XTARZVA &amp; XTARZLAB  ·  33.68°N 73.05°E</text>
  </g>
  <g class="boot d5">
    <rect x="80" y="514" width="190" height="40" fill="{G}"/>
    <text class="mono" x="175" y="539" text-anchor="middle" font-size="12" letter-spacing="3" fill="{BG}" font-weight="700">VIEW PORTFOLIO ↗</text>
    <rect x="284" y="514" width="170" height="40" fill="none" stroke="{G}" stroke-opacity=".6"/>
    <text class="mono" x="369" y="539" text-anchor="middle" font-size="12" letter-spacing="3" fill="{G}">OPEN FOR WORK</text>
    <circle cx="300" cy="534" r="0"/>
  </g>
  {hud(20, 20, W-40, H-40)}
  <text class="lbl dim" x="{W-50}" y="56" text-anchor="end">MMXXVI</text>'''))

# ======================================================================
# TICKER
# ======================================================================
W, H = 1200, 56
words = "0x01 AGENTIC_AI  ▸  0x02 OSINT  ▸  0x03 COMPUTER_VISION  ▸  0x04 GRAPH_RAG  ▸  0x05 KNOWLEDGE_GRAPHS  ▸  0x06 ENTITY_RESOLUTION  ▸  0x07 MULTI_OBJECT_TRACKING  ▸  0x08 FULL_STACK  ▸  "
L = 2300
row = lambda x: f'<text class="mono" x="{x}" y="33" font-size="13" letter-spacing="2" fill="{E1}" textLength="{L}" lengthAdjust="spacing">{e(words)}</text>'
write("ticker.svg", svg(W, H, f'''
  <rect y="6" width="{W}" height="{H-12}" fill="{E3}" fill-opacity=".18"/>
  <line x1="0" y1="6" x2="{W}" y2="6" stroke="{E1}" stroke-opacity=".4"/><line x1="0" y1="{H-6}" x2="{W}" y2="{H-6}" stroke="{E1}" stroke-opacity=".4"/>
  <g filter="url(#gl)">{row(0)}{row(L)}<animateTransform attributeName="transform" type="translate" from="0 0" to="-{L} 0" dur="50s" repeatCount="indefinite"/></g>'''))

# ======================================================================
# SECTION TITLES
# ======================================================================
def title(n, name, sub):
    return svg(1200, 110, f'''
  <text class="serif" x="40" y="64" font-size="26" font-style="italic" fill="{G}">{n:02d}</text>
  <text class="fut boot" x="100" y="64" font-size="30" letter-spacing="6" fill="url(#em)" filter="url(#gl)">{e(name)}<tspan class="blink" fill="{E1}">_</tspan></text>
  <text class="lbl dim boot d1" x="102" y="88">{e(sub)}</text>
  <line x1="40" y1="100" x2="1160" y2="100" stroke="{E2}" stroke-opacity=".2"/>
  <rect x="40" y="99.5" width="160" height="1.2" fill="{G}"><animate attributeName="x" values="40;1000;40" dur="9s" repeatCount="indefinite"/></rect>''')

for i, (n, s) in enumerate([("IDENTITY", "WHO IS RUNNING THIS SYSTEM"), ("CAPABILITIES", "THREE CORE PROTOCOLS"),
                            ("DEPLOYMENTS", "SELECTED WORK · LIVE IN PRODUCTION"), ("TECH_ORBIT", "THE STACK, IN MOTION"),
                            ("CHRONOLOGY", "EXPERIENCE · HONOURS"), ("TELEMETRY", "BY THE NUMBERS · LIVE ACTIVITY"),
                            ("ARCHIVE", "LEGACY BUILDS")], 1):
    write(f"t{i}.svg", title(i, n, s))

# ======================================================================
# IDENTITY
# ======================================================================
W, H = 1200, 400
bio = textwrap.wrap(BIO, 44)
s = [hud(20, 10, 560, H-20, "IDENTITY.LOG", "PID 0001"),
     hud(600, 10, 580, H-20, "SYSTEM.SPECS", "READ-ONLY")]
for i, l in enumerate(bio):
    s.append(f'<text class="mono boot d{min(i+1,5)}" x="50" y="{104+i*32}" font-size="19" fill="{TXT}">{e(l)}</text>')
s.append(f'<text class="mono blink" x="50" y="{104+len(bio)*32+8}" font-size="19" fill="{E1}">█</text>')
s.append(f'<text class="lbl dim" x="50" y="{H-46}" style="letter-spacing:1.5px">ASK ME → AGENTIC AI · RAG · KNOWLEDGE GRAPHS · OSINT · CV</text>')
for i, (k, v) in enumerate(FACTS):
    y = 100 + i * 46
    s.append(f'<g class="boot d{min(i+1,5)}"><text class="lbl dim" x="630" y="{y}">{k}</text>'
             f'<text class="mono" x="790" y="{y}" font-size="14" fill="{TXT}">{e(v)}</text>'
             f'<line x1="630" y1="{y+16}" x2="1150" y2="{y+16}" stroke="{E2}" stroke-opacity=".12"/></g>')
write("identity.svg", svg(W, H, "\n".join(s)))

# ======================================================================
# CAPABILITIES
# ======================================================================
W, H = 1200, 470
caps = [("PROTOCOL_01", "AGENTIC AI", "Multi-agent systems, RAG & GraphRAG\nthat plan, retrieve, act and verify.", lambda x, y: solid("icosa", x, y, 95, 16, spin=(1, 2)), 92),
        ("PROTOCOL_02", "OSINT", "Passive collection & entity resolution\nthat turn public signals into evidence.", lambda x, y: sphere(x, y, 95, 22), 88),
        ("PROTOCOL_03", "ENGINEERING", "Production-grade full-stack platforms,\nfrom model to interface to cloud.", lambda x, y: solid("cube", x, y, 90, 14, spin=(1, 1)), 95)]
s = []
for i, (pid, name, desc, art, lvl) in enumerate(caps):
    x0 = 20 + i * 393
    cx = x0 + 186
    s.append(hud(x0, 10, 373, H-20, pid, f"LVL {lvl}"))
    s.append(f'<circle cx="{cx}" cy="175" r="105" fill="none" stroke="{E1}" stroke-opacity=".12" stroke-dasharray="2 6"/>')
    s.append(art(cx, 175))
    s.append(f'<text class="fut" x="{cx}" y="330" text-anchor="middle" font-size="24" letter-spacing="5" fill="url(#em)" filter="url(#gl)">{name}</text>')
    for j, l in enumerate(desc.split("\n")):
        s.append(f'<text class="mono" x="{cx}" y="{362+j*20}" text-anchor="middle" font-size="12.5" fill="{DIM}">{e(l)}</text>')
    s.append(f'<rect x="{x0+40}" y="{H-50}" width="293" height="6" fill="{E3}" fill-opacity=".5"/>')
    s.append(f'<rect x="{x0+40}" y="{H-50}" width="0" height="6" fill="{E1}" filter="url(#gl)"><animate attributeName="width" values="0;{293*lvl/100:.0f}" dur="2.2s" begin="{.4+i*.3:.1f}s" fill="freeze"/></rect>')
write("capabilities.svg", svg(W, H, "\n".join(s)))

# ======================================================================
# PROJECT MODULES
# ======================================================================
for idx, (slug, cat, ttl, desc, metric, stack, live, shape) in enumerate(PROJECTS, 1):
    flag = idx <= 2
    W, H = (1200, 380) if flag else (590, 390)
    ax, ay = (W - 220, 200) if flag else (W - 115, 150)
    sz = 120 if flag else 62
    s = [f'<rect width="{W}" height="{H}" fill="url(#dots)" opacity=".6"/>',
         hud(8, 8, W-16, H-16, f"MODULE 0x{idx:02X}{'  //  FLAGSHIP' if flag else ''}", cat),
         f'<circle cx="{ax}" cy="{ay}" r="{sz*1.25:.0f}" fill="{E1}" opacity=".05" filter="url(#gl2)"/>',
         f'<circle cx="{ax}" cy="{ay}" r="{sz*1.25:.0f}" fill="none" stroke="{E1}" stroke-opacity=".18" stroke-dasharray="3 7"><animateTransform attributeName="transform" type="rotate" from="0 {ax} {ay}" to="360 {ax} {ay}" dur="30s" repeatCount="indefinite"/></circle>',
         sphere(ax, ay, sz, 20) if shape == "sphere" else solid(shape, ax, ay, sz, 12 + idx % 5, spin=(1 + idx % 2, 2))]
    ty = 128 if flag else 108
    s.append(f'<text class="fut boot" x="40" y="{ty}" font-size="{50 if flag else 28}" letter-spacing="3" fill="url(#em)" filter="url(#gl)">{e(ttl.upper())}</text>')
    for i, l in enumerate(textwrap.wrap(desc, 62 if flag else 46)):
        s.append(f'<text class="mono boot d1" x="40" y="{ty+42+i*21}" font-size="{14 if flag else 12}" fill="{TXT}" fill-opacity=".85">{e(l)}</text>')
    s.append(f'<text class="mono" x="40" y="{H-112}" font-size="13" letter-spacing="2" fill="{E1}">◆ {e(metric)}</text>')
    s.append(chips(40, H - 76, stack, W - 40))
    s.append(f'<line x1="24" y1="{H-52}" x2="{W-24}" y2="{H-52}" stroke="{E2}" stroke-opacity=".18"/>')
    if live:
        s.append(f'<circle cx="44" cy="{H-31}" r="4" fill="{E1}" class="blink" filter="url(#gl)"/><text class="lbl" x="58" y="{H-27}">STATUS: LIVE</text>'
                 f'<text class="lbl" x="{W-40}" y="{H-27}" text-anchor="end" filter="url(#gl)">[ LAUNCH ▸ ]</text>')
    else:
        s.append(f'<circle cx="44" cy="{H-31}" r="4" fill="{DIM}"/><text class="lbl dim" x="58" y="{H-27}">STATUS: PRIVATE BUILD</text>'
                 f'<text class="lbl dim" x="{W-40}" y="{H-27}" text-anchor="end">[ CLASSIFIED ]</text>')
    write(f"m-{slug}.svg", svg(W, H, "\n".join(s)))

# ======================================================================
# TECH ORBIT
# ======================================================================
W, H = 1200, 560
cx, cy = 600, 290
s = [stars(W, H, 50), f'<g transform="rotate(-6 {cx} {cy})">']
for k, (items, rx, ry, dur) in enumerate(zip(ORBITS, (230, 380, 530), (70, 125, 190), (40, 60, 85))):
    path = f"M{cx-rx} {cy} a{rx} {ry} 0 1 0 {2*rx} 0 a{rx} {ry} 0 1 0 {-2*rx} 0"
    s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{E1}" stroke-opacity=".22" stroke-dasharray="{"4 6" if k%2 else "none"}"/>')
    for j, it in enumerate(items):
        w = len(it) * 7.4 + 20
        s.append(f'<g><g transform="rotate(6)"><circle r="4" fill="{E1}" filter="url(#gl)"/>'
                 f'<rect x="8" y="-11" width="{w:.0f}" height="22" fill="{BG}" stroke="{E2}" stroke-opacity=".6"/>'
                 f'<text class="mono" x="{8+w/2:.0f}" y="4" text-anchor="middle" font-size="12" fill="{TXT}">{e(it)}</text></g>'
                 f'<animateMotion path="{path}" dur="{dur}s" begin="{-dur*j/len(items):.1f}s" repeatCount="indefinite"/></g>')
s.append('</g>')
s.append(f'<circle cx="{cx}" cy="{cy}" r="70" fill="{E1}" opacity=".08" filter="url(#gl2)"><animate attributeName="r" values="60;78;60" dur="4s" repeatCount="indefinite"/></circle>')
s.append(solid("icosa", cx, cy, 48, 10, spin=(2, 1), width=1.6))
s.append(hud(10, 10, W-20, H-20, "TECH_ORBIT.SIM", f"3 RINGS · {sum(map(len, ORBITS))} BODIES"))
write("orbit.svg", svg(W, H, "\n".join(s)))

# ======================================================================
# CHRONOLOGY (circuit board)
# ======================================================================
W, H = 1200, 480
bus = 245
s = [hud(10, 10, W-20, H-20, "CHRONO.TRACE", "▲ EXPERIENCE  ·  ▼ HONOURS"),
     f'<line x1="40" y1="{bus}" x2="{W-40}" y2="{bus}" stroke="{E1}" stroke-opacity=".5" stroke-width="2"/>']
for p in range(3):
    s.append(f'<circle cy="{bus}" r="5" fill="#eafff6" filter="url(#gl2)"><animate attributeName="cx" values="40;{W-40}" dur="5s" begin="{p*1.66:.2f}s" repeatCount="indefinite"/></circle>')
for row, sign, data in ((0, -1, EXPERIENCE), (1, 1, HONOURS)):
    for i, (yr, t, org) in enumerate(data):
        x = 165 + i * 270 + (75 if row else 0)
        ny = bus + sign * 60
        s.append(f'<path d="M{x} {bus} V{ny}" stroke="{E1}" stroke-opacity=".6" fill="none"/>')
        s.append(f'<rect x="{x-6}" y="{bus-6}" width="12" height="12" fill="{BG}" stroke="{E1}" transform="rotate(45 {x} {bus})"/>')
        s.append(f'<circle cx="{x}" cy="{ny}" r="5" fill="{E1}" filter="url(#gl)"><animate attributeName="r" values="4;7;4" dur="3s" begin="{i*.5}s" repeatCount="indefinite"/></circle>')
        ty = ny + 30 if sign > 0 else ny - 74
        s.append(f'<g class="boot d{i+1}"><text class="lbl dim" x="{x}" y="{ty}" text-anchor="middle">{e(yr)}</text>'
                 f'<text class="fut" x="{x}" y="{ty+24}" text-anchor="middle" font-size="15" letter-spacing="2" fill="{E1}" filter="url(#gl)">{e(t.upper())}</text>'
                 f'<text class="mono" x="{x}" y="{ty+44}" text-anchor="middle" font-size="12" fill="{TXT}">{e(org)}</text></g>')
write("chrono.svg", svg(W, H, "\n".join(s)))

# ======================================================================
# FIGURES (radial gauges)
# ======================================================================
W, H = 1200, 320
s = []
for i, (n, l, pct) in enumerate(FIGURES):
    cx = 150 + i * 300
    c = 2 * math.pi * 80
    s.append(f'<circle cx="{cx}" cy="150" r="80" fill="none" stroke="{E3}" stroke-width="5" stroke-opacity=".7"/>')
    s.append(f'<circle cx="{cx}" cy="150" r="80" fill="none" stroke="{G}" stroke-width="5" stroke-linecap="round" stroke-dasharray="0 {c:.0f}" transform="rotate(-90 {cx} 150)" filter="url(#gl)">'
             f'<animate attributeName="stroke-dasharray" values="0 {c:.0f};{c*pct:.0f} {c:.0f}" dur="2.4s" begin="{.3+i*.25:.2f}s" fill="freeze"/></circle>')
    s.append(f'<circle cx="{cx}" cy="150" r="98" fill="none" stroke="{E1}" stroke-opacity=".3" stroke-dasharray="1 7"><animateTransform attributeName="transform" type="rotate" from="0 {cx} 150" to="{360 if i%2 else -360} {cx} 150" dur="25s" repeatCount="indefinite"/></circle>')
    s.append(f'<text class="fut" x="{cx}" y="165" text-anchor="middle" font-size="44" fill="url(#em)" filter="url(#gl)">{e(n)}</text>')
    s.append(f'<text class="lbl" x="{cx}" y="285" text-anchor="middle">{e(l)}</text>')
write("figures.svg", svg(W, H, "\n".join(s)))

# ======================================================================
# ARCHIVE
# ======================================================================
W, H = 1200, 110 + len(ARCHIVE) * 46
s = [hud(10, 10, W-20, H-20, "ARCHIVE.DB", f"{len(ARCHIVE)} RECORDS · COLD STORAGE")]
for i, (t, d) in enumerate(ARCHIVE):
    y = 98 + i * 46
    s.append(f'<g class="boot d{min(i+1,5)}"><text class="lbl dim" x="50" y="{y}">0x{0xA0+i:02X}</text>'
             f'<text class="fut" x="120" y="{y}" font-size="16" letter-spacing="3" fill="{TXT}">{e(t.upper())}</text>'
             f'<text class="mono" x="1150" y="{y}" text-anchor="end" font-size="13" fill="{DIM}">{e(d)}</text>'
             f'<line x1="40" y1="{y+16}" x2="1160" y2="{y+16}" stroke="{E2}" stroke-opacity=".12"/></g>')
write("archive.svg", svg(W, H, "\n".join(s)))

# ======================================================================
# DIVIDER & UPLINK FOOTER
# ======================================================================
W, H = 1200, 30
write("divider.svg", svg(W, H, f'''
  <line x1="0" y1="15" x2="{W}" y2="15" stroke="{E2}" stroke-opacity=".25" stroke-dasharray="2 6"/>
  <rect y="14" width="120" height="2" fill="{G}"><animate attributeName="x" values="-90;{W}" dur="3.5s" repeatCount="indefinite"/></rect>'''))

W, H = 1200, 500
waves = "".join(f'<circle cx="600" cy="150" r="20" fill="none" stroke="{E1}" stroke-width="1.5"><animate attributeName="r" values="20;150" dur="4s" begin="{k*1.33:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="4s" begin="{k*1.33:.2f}s" repeatCount="indefinite"/></circle>' for k in range(3))
write("uplink.svg", svg(W, H, f'''
  {stars(W, 320, 40)}
  {grid_floor(W, 330, H, dur=2.5)}
  {waves}
  {tesseract(600, 150, 30)}
  <text class="fut boot" x="600" y="262" text-anchor="middle" font-size="46" letter-spacing="10" fill="url(#em)" filter="url(#gl)">ESTABLISH UPLINK</text>
  <text class="mono boot d1" x="600" y="296" text-anchor="middle" font-size="14" letter-spacing="3" fill="{TXT}">AI AGENTS · OSINT &amp; DATA INTELLIGENCE · AI-NATIVE PRODUCTS</text>
  <rect class="boot d2" x="430" y="318" width="340" height="44" fill="{E3}" fill-opacity=".3" stroke="{G}"/>
  <text class="lbl boot d2" x="600" y="345" text-anchor="middle" style="font-size:13px">[ FREE 20-MIN AI AUDIT ▸ ]</text>
  <text class="lbl dim boot d3" x="600" y="392" text-anchor="middle">PORTFOLIOCEO-TWO.VERCEL.APP  ·  TRANSMISSION OPEN</text>
  {hud(14, 14, W-28, H-28)}'''))
