"""One-off generator for the static pixel assets (hero, tech strip, section headers, project cards)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from update_stats import text, width

BG, PU, BL, DIM, WH, GR = "#05070C", "#BD00FF", "#3178C6", "#5b6275", "#E6E9F2", "#00E5A0"
CSS = ('@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}@keyframes bl{0%,49%{opacity:1}50%,100%{opacity:0}}'
       '@keyframes pop{0%{transform:scale(.6);opacity:0}100%{transform:scale(1);opacity:1}}'
       '@keyframes sc{0%{transform:translateY(0)}100%{transform:translateY(100px)}}')

def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">', f"<style>{CSS}</style>", f'<rect width="{w}" height="{h}" fill="{BG}"/>']

def frame(s, w, h, c1=PU, c2=BL):
    s.append(f'<rect x="4" y="4" width="{w-8}" height="{h-8}" fill="none" stroke="{c1}" stroke-width="4"/>')
    s.append(f'<rect x="12" y="12" width="{w-24}" height="{h-24}" fill="none" stroke="{c2}" stroke-width="2"/>')

def stars(s, w, y0, y1, n):
    for i in range(n):
        x, y = (i * 97) % (w - 40) + 20, (i * 53) % (y1 - y0) + y0
        s.append(f'<rect x="{x}" y="{y}" width="4" height="4" fill="{WH}" style="animation:tw {1.2+(i%5)*.4}s steps(2) {i*.13}s infinite"/>')

def save(name, s):
    s.append("</svg>")
    open(f"assets/{name}", "w").write("".join(s))

# ---- hero with pixel-art portrait (slot x=28..220, y=24..216, 64x64 source at 3px) ----
from PIL import Image
W, H = 800, 240
s = head(W, H); frame(s, W, H); stars(s, W, 16, 30, 18)
PX, PY, K = 28, 24, 3
s.append("<!--PFP:START-->")
s.append(f'<rect x="{PX-4}" y="{PY-4}" width="{64*K+8}" height="{64*K+8}" fill="#0b0f1a" stroke="{GR}" stroke-width="4"/>')
img = Image.open("assets/pfp_64.png").convert("RGBA")
for y in range(64):
    x = 0
    while x < 64:
        r, g, b, a = img.getpixel((x, y))
        if a < 128:
            x += 1; continue
        x2 = x + 1
        while x2 < 64 and img.getpixel((x2, y)) == (r, g, b, a):
            x2 += 1
        s.append(f'<rect x="{PX+x*K}" y="{PY+y*K}" width="{(x2-x)*K}" height="{K}" fill="#{r:02x}{g:02x}{b:02x}"/>')
        x = x2
s.append(f'<rect x="{PX+64*K-10}" y="{PY+64*K-10}" width="10" height="10" fill="{GR}" style="animation:bl 1s steps(1) infinite"/>')
s.append("<!--PFP:END-->")
tx = 250
s.append(text("SIDDHANT", tx, 40, 8, WH)); s.append(text("PRASAD", tx, 100, 8, PU))
s.append(text("FULL STACK + AI ENGINEER", tx, 164, 3, BL))
s.append(text("BENGALURU // SCALER SST", tx, 196, 2, DIM))
s.append(f'<rect x="{tx+width("BENGALURU // SCALER SST",2)+10}" y="196" width="10" height="14" fill="{GR}" style="animation:bl 1s steps(1) infinite"/>')
save("hero.svg", s)

# ---- section headers ----
for name, label, col in [("h_tech.svg", "TECH ARSENAL", BL), ("h_ships.svg", "ACTIVE SHIPS", PU), ("h_oss.svg", "OPEN SOURCE", GR), ("h_connect.svg", "CONNECT", BL)]:
    s = head(800, 30)
    s.append(f'<rect x="0" y="26" width="800" height="4" fill="{col}"/>')
    s.append(f'<rect x="0" y="6" width="14" height="14" fill="{col}"/>')
    s.append(text("> " + label, 26, 6, 2, WH))
    s.append(f'<rect x="{26+width("> "+label,2)+8}" y="6" width="10" height="14" fill="{col}" style="animation:bl 1s steps(1) infinite"/>')
    save(name, s)

# ---- tech strip ----
rows = [("LANG", PU, ["JAVASCRIPT", "TYPESCRIPT", "JAVA", "PYTHON"]),
        ("FRAMEWORK", BL, ["REACT", "NODE", "EXPRESS", "HONO"]),
        ("DATA", GR, ["POSTGRES", "MONGODB"]),
        ("TOOLS", "#FF6A00", ["AI APIS", "GIT", "TAILWIND", "REST"])]
W, rh = 800, 30
H = 16 + len(rows) * rh
s = head(W, H)
n = 0
for i, (lab, col, items) in enumerate(rows):
    y = 8 + i * rh
    s.append(text(lab, 8, y + 7, 2, col))
    x = 140
    for it in items:
        w = width(it, 2) + 20
        s.append(f'<g style="transform-origin:{x}px {y}px;animation:pop .4s steps(4) {n*.1:.1f}s both"><rect x="{x}" y="{y}" width="{w}" height="26" fill="#0b0f1a" stroke="{col}" stroke-width="2"/>')
        s.append(text(it, x + 10, y + 6, 2, WH) + "</g>")
        x += w + 10; n += 1
save("tech.svg", s)

# ---- project cards (clickable via <a><img>) ----
cards = {
 "VoiceBench": ("VOICEBENCH", ["VOICE AGENT EVALS", "HINDI + CODE-SWITCH"], PU),
 "FrictaAI": ("FRICTA AI", ["AI UX TESTING WITH", "SIMULATED USERS"], BL),
 "QueryFlow": ("QUERYFLOW", ["DISTRIBUTED SEARCH", "TYPEAHEAD + CACHING"], GR),
 "JobDock": ("JOBDOCK", ["DURABLE JOB QUEUE:", "RETRIES + RECOVERY"], "#FF6A00"),
 "ShipSafe": ("SHIPSAFE", ["DEVSECOPS CI WITH", "SECURITY GATES"], PU),
 "Nebula": ("NEBULA", ["BROWSER AGENT ON", "GEMINI + PLAYWRIGHT"], BL),
}
for i, (repo, (title, lines, col)) in enumerate(cards.items()):
    w, h = 256, 92
    s = head(w, h)
    s.append(f'<rect x="3" y="3" width="{w-6}" height="{h-6}" fill="#0b0f1a" stroke="{col}" stroke-width="3"/>')
    s.append(f'<rect x="{w-24}" y="14" width="8" height="8" fill="{col}" style="animation:bl {1+i*.2:.1f}s steps(1) infinite"/>')
    s.append(text(title, 14, 14, 3, col))
    for j, ln in enumerate(lines):
        s.append(text(ln, 14, 46 + j * 18, 2, WH if j == 0 else DIM))
    save(f"card_{repo.lower()}.svg", s)
