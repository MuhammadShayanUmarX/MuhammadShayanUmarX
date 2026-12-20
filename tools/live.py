"""LIVE TELEMETRY: regenerates assets/live.svg from real GitHub + Medium data.
Runs daily in .github/workflows/live.yml; run locally with: python tools/live.py
Uses GITHUB_TOKEN when set (higher rate limits); works without it."""
import json, os, re, datetime, urllib.request, xml.etree.ElementTree as ET
from collections import Counter
from html import escape as e

USER = os.environ.get("GH_USER", "MuhammadShayanUmarX")
MEDIUM = "https://medium.com/feed/@shayanumarmuhammad"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "live.svg")

BG, PANEL = "#030907", "#061410"
E1, E3, G, TXT, DIM = "#3ee0a5", "#0b3d2e", "#d9bd84", "#efe9dc", "#7f938a"
FUT = "'Orbitron','Rajdhani','Eurostile','Segoe UI',sans-serif"
MONO = "'JetBrains Mono','Fira Code',Consolas,monospace"
LANG_COLORS = [E1, G, "#7dd3c0", "#c7a564", "#2f9e78", "#efe9dc"]

def get(url, accept="application/vnd.github+json"):
    h = {"Accept": accept, "User-Agent": "profile-telemetry"}
    if os.environ.get("GITHUB_TOKEN"):
        h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=20) as r:
        return r.read()

def github():
    u = json.loads(get(f"https://api.github.com/users/{USER}"))
    repos, page = [], 1
    while True:
        batch = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner"))
        repos += batch
        if len(batch) < 100: break
        page += 1
    own = [r for r in repos if not r.get("fork")]
    year = datetime.date.today().year
    try:
        commits = json.loads(get(f"https://api.github.com/search/commits?q=author:{USER}+committer-date:>={year}-01-01&per_page=1"))["total_count"]
    except Exception:
        commits = None
    langs = Counter(r["language"] for r in own if r.get("language"))
    recent = sorted([r for r in own if r["name"].lower() != USER.lower()], key=lambda r: r["pushed_at"], reverse=True)[:3]
    cutoff = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=90)).isoformat()
    return {"repos": u["public_repos"], "since": u["created_at"][:4], "langcount": len(langs),
            "active": sum(1 for r in own if r["pushed_at"] >= cutoff[:19]),
            "commits": commits, "year": year, "followers": u["followers"], "langs": langs.most_common(6),
            "recent": [(r["name"], r["pushed_at"][:10]) for r in recent]}

def medium():
    try:
        root = ET.fromstring(get(MEDIUM, "application/rss+xml"))
        out = []
        for it in root.iter("item"):
            d = datetime.datetime.strptime(it.findtext("pubDate")[:16], "%a, %d %b %Y")
            out.append((it.findtext("title"), d.strftime("%d %b %Y").upper()))
        return out
    except Exception:
        return []

def clip(t, n):
    return t if len(t) <= n else t[:n-1].rstrip() + "…"

def render(d, posts):
    W, H = 1200, 470
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y · %H:%M UTC").upper()
    s = []
    # frame
    s.append(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="{PANEL}" fill-opacity=".55" stroke="{E1}" stroke-opacity=".18"/>')
    for (px, py, dx, dy) in ((10, 10, 1, 1), (W-10, 10, -1, 1), (10, H-10, 1, -1), (W-10, H-10, -1, -1)):
        s.append(f'<path d="M{px} {py+dy*18} V{py} H{px+dx*18}" fill="none" stroke="{G}" stroke-width="1.4"/>')
    s.append(f'<circle cx="34" cy="36" r="4" fill="{E1}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>'
             f'<circle cx="34" cy="36" r="4" fill="none" stroke="{E1}"><animate attributeName="r" values="4;14" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".8;0" dur="1.6s" repeatCount="indefinite"/></circle>')
    s.append(f'<text class="lbl" x="50" y="40">LIVE TELEMETRY  ·  AUTO-SYNCED DAILY</text>')
    s.append(f'<text class="lbl dim" x="{W-30}" y="40" text-anchor="end">LAST SYNC {now}</text>')
    s.append(f'<line x1="26" y1="56" x2="{W-26}" y2="56" stroke="{E1}" stroke-opacity=".15"/>')
    # counters
    # chosen to be real and meaningful; edit freely (followers/stars/commits are also available)
    stats = [(d["repos"], "PUBLIC REPOS"), (d["active"], "ACTIVE · 90 DAYS"),
             (d["langcount"], "LANGUAGES"), (d.get("articles", "—"), "ARTICLES")]
    for i, (v, l) in enumerate(stats):
        x = 60 + i * 150
        s.append(f'<text class="fut" x="{x}" y="132" font-size="46" fill="url(#em)">{e(str(v))}'
                 f'<animate attributeName="opacity" values="0;1" dur="1s" begin="{i*.2}s" fill="freeze"/></text>')
        s.append(f'<text class="lbl dim" x="{x+2}" y="158" style="font-size:9.5px;letter-spacing:2px">{l}</text>')
    # language bar
    total = sum(c for _, c in d["langs"]) or 1
    s.append(f'<text class="lbl" x="60" y="214">LANGUAGE SPECTRUM</text>')
    x0, bw = 60, 560
    for i, (lang, c) in enumerate(d["langs"]):
        w = bw * c / total
        s.append(f'<rect x="{x0:.1f}" y="230" width="0" height="10" fill="{LANG_COLORS[i]}">'
                 f'<animate attributeName="width" values="0;{max(w-2,1):.1f}" dur="1.4s" begin="{.3+i*.15:.2f}s" fill="freeze"/></rect>')
        x0 += w
    for i, (lang, c) in enumerate(d["langs"]):
        lx, ly = 60 + (i % 3) * 190, 274 + (i // 3) * 26
        s.append(f'<rect x="{lx}" y="{ly-9}" width="9" height="9" fill="{LANG_COLORS[i]}"/>'
                 f'<text class="mono" x="{lx+18}" y="{ly}" font-size="12.5" fill="{TXT}">{e(lang)} <tspan fill="{DIM}">{100*c/total:.0f}%</tspan></text>')
    # recent pushes
    s.append(f'<text class="lbl" x="60" y="358">RECENTLY SHIPPED</text>')
    for i, (n, dt) in enumerate(d["recent"]):
        s.append(f'<text class="mono" x="60" y="{386+i*24}" font-size="13" fill="{TXT}"><tspan fill="{E1}">▸</tspan> {e(clip(n, 34))} <tspan fill="{DIM}">· {dt}</tspan></text>')
    # transmissions (Medium)
    s.append(f'<line x1="660" y1="80" x2="660" y2="{H-40}" stroke="{E1}" stroke-opacity=".12"/>')
    s.append(f'<text class="lbl" x="700" y="98">LATEST TRANSMISSIONS  ·  MEDIUM</text>')
    if posts:
        for i, (t, dt) in enumerate(posts[:3]):
            y = 150 + i * 92
            words, lines, cur = t.split(), [], ""
            for w_ in words:
                if len(cur) + len(w_) + 1 > 40: lines.append(cur); cur = w_
                else: cur = (cur + " " + w_).strip()
            lines.append(cur)
            if len(lines) > 2: lines = [lines[0], clip(lines[1] + " " + lines[2], 40)] if len(lines[1]) < 38 else [lines[0], lines[1].rstrip(".,") + "…"]
            s.append(f'<text class="serif" x="700" y="{y-28}" font-size="15" font-style="italic" fill="{G}">{i+1:02d}</text>')
            for j, l in enumerate(lines):
                s.append(f'<text class="serif" x="736" y="{y-28+j*24}" font-size="21" fill="{TXT}">{e(l)}</text>')
            s.append(f'<text class="lbl dim" x="736" y="{y+22}" style="font-size:9.5px">{dt}</text>')
            s.append(f'<line x1="700" y1="{y+38}" x2="1160" y2="{y+38}" stroke="{E1}" stroke-opacity=".1"/>')
    else:
        s.append(f'<text class="serif" x="700" y="150" font-size="21" font-style="italic" fill="{DIM}">New articles appear here automatically.</text>')
    body = "\n".join(s)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="em" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf3df"/><stop offset=".5" stop-color="{G}"/><stop offset="1" stop-color="#c7a564"/></linearGradient>
    <style>.fut{{font-family:{FUT};font-weight:600}} .mono{{font-family:{MONO}}} .serif{{font-family:'Cormorant Garamond','Playfair Display',Didot,Georgia,serif}}
      .lbl{{font-family:{MONO};font-size:11px;letter-spacing:3px;fill:{G}}} .dim{{fill:{DIM}}}</style>
  </defs>
  <rect width="{W}" height="{H}" fill="{BG}"/>
{body}
</svg>
'''

if __name__ == "__main__":
    data = github()
    posts = medium()
    data["articles"] = f"{len(posts)}+" if len(posts) >= 10 else len(posts)  # Medium RSS caps at 10
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(render(data, posts))
    print("live.svg:", {k: v for k, v in data.items() if k != "recent"}, f"{len(posts)} posts")
