"""Builds assets/stats.svg and assets/heatmap.svg from public GitHub contribution data."""
import datetime as dt
import html
import re
import sys
import urllib.request

USER = "Sid13SST"
START_YEAR = 2025  # account created July 2025
UA = {"User-Agent": "Mozilla/5.0 (profile-stats)"}

# 5x7 pixel font
F = {
"0":"01110 10001 10011 10101 11001 10001 01110","1":"00100 01100 00100 00100 00100 00100 01110",
"2":"01110 10001 00001 00010 00100 01000 11111","3":"11110 00001 00001 01110 00001 00001 11110",
"4":"00010 00110 01010 10010 11111 00010 00010","5":"11111 10000 11110 00001 00001 10001 01110",
"6":"00110 01000 10000 11110 10001 10001 01110","7":"11111 00001 00010 00100 01000 01000 01000",
"8":"01110 10001 10001 01110 10001 10001 01110","9":"01110 10001 10001 01111 00001 00010 01100",
",":"00000 00000 00000 00000 00110 00100 01000"," ":"00000 00000 00000 00000 00000 00000 00000",
"A":"01110 10001 10001 11111 10001 10001 10001","C":"01110 10001 10000 10000 10000 10001 01110",
"D":"11110 10001 10001 10001 10001 10001 11110","E":"11111 10000 10000 11110 10000 10000 11111",
"G":"01110 10001 10000 10111 10001 10001 01111","H":"10001 10001 10001 11111 10001 10001 10001",
"I":"01110 00100 00100 00100 00100 00100 01110","K":"10001 10010 10100 11000 10100 10010 10001",
"L":"10000 10000 10000 10000 10000 10000 11111","M":"10001 11011 10101 10101 10001 10001 10001",
"N":"10001 11001 10101 10011 10001 10001 10001","O":"01110 10001 10001 10001 10001 10001 01110",
"R":"11110 10001 10001 11110 10100 10010 10001","S":"01111 10000 10000 01110 00001 00001 11110",
"T":"11111 00100 00100 00100 00100 00100 00100","U":"10001 10001 10001 10001 10001 10001 01110",
"Y":"10001 10001 01010 00100 00100 00100 00100","W":"10001 10001 10001 10101 10101 11011 10001",
"B":"11110 10001 10001 11110 10001 10001 11110","F":"11111 10000 10000 11110 10000 10000 10000",
"P":"11110 10001 10001 11110 10000 10000 10000","V":"10001 10001 10001 10001 01010 01010 00100",
"X":"10001 01010 00100 00100 00100 01010 10001","J":"00111 00010 00010 00010 00010 10010 01100",
"Z":"11111 00001 00010 00100 01000 10000 11111","Q":"01110 10001 10001 10001 10101 10010 01101",
".":"00000 00000 00000 00000 00000 00110 00110","_":"00000 00000 00000 00000 00000 00000 11111","&":"01100 10010 10100 01000 10101 10010 01101","+":"00000 00100 00100 11111 00100 00100 00000",">":"10000 01000 00100 00010 00100 01000 10000",":":"00000 00110 00110 00000 00110 00110 00000","#":"01010 01010 11111 01010 11111 01010 01010","'":"00100 00100 01000 00000 00000 00000 00000","-":"00000 00000 00000 11111 00000 00000 00000","/":"00001 00001 00010 00100 01000 10000 10000",
}

def text(s, x, y, px, fill, extra=""):
    out, cx = [], x
    for ch in s.upper():
        g = F.get(ch, F[" "]).split()
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "1":
                    out.append(f'<rect x="{cx+c*px}" y="{y+r*px}" width="{px}" height="{px}" fill="{fill}"{extra}/>')
        cx += 6 * px
    return "".join(out)

def width(s, px):
    return len(s) * 6 * px - px

def fetch_year(y):
    url = f"https://github.com/users/{USER}/contributions?from={y}-01-01&to={y}-12-31"
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return r.read().decode()
        except Exception as e:  # retry
            err = e
    raise SystemExit(f"fetch failed: {err}")

def parse(page):
    days = {}
    cells = re.findall(r'<td[^>]*data-date="(\d{4}-\d\d-\d\d)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', page)
    tips = dict(re.findall(r'for="([^"]+)"[^>]*>\s*(No|\d[\d,]*) contributions? on', page))
    for d, cid, lvl in cells:
        t = tips.get(cid)
        if t is None:
            continue
        days[d] = (0 if t == "No" else int(t.replace(",", "")), int(lvl))
    return days

def main():
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()
    days = {}
    for y in range(START_YEAR, today.year + 1):
        days.update(parse(fetch_year(y)))
    days = {d: v for d, v in days.items() if d <= today.isoformat()}
    if len(days) < 30:
        raise SystemExit("too little data parsed, refusing to overwrite")
    ordered = sorted(days)
    total = sum(days[d][0] for d in ordered)
    longest = run = 0
    for d in ordered:
        run = run + 1 if days[d][0] > 0 else 0
        longest = max(longest, run)
    cur, d = 0, today
    if days.get(d.isoformat(), (0, 0))[0] == 0:
        d -= dt.timedelta(days=1)  # today not over yet
    while days.get(d.isoformat(), (0, 0))[0] > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    year_total = sum(v[0] for k, v in days.items() if k.startswith(str(today.year)))
    print(f"total={total} current={cur} longest={longest} year={year_total}")

    BG, PU, BL, DIM, WH = "#05070C", "#BD00FF", "#3178C6", "#5b6275", "#E6E9F2"
    W, H = 800, 262
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">',
         '<style>@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}@keyframes fl{0%{transform:translateY(0)}50%{transform:translateY(-4px)}100%{transform:translateY(0)}}'
         '@keyframes bl{0%,49%{opacity:1}50%,100%{opacity:0}}@keyframes pop{0%{transform:scale(.6);opacity:0}100%{transform:scale(1);opacity:1}}'
         '@keyframes up{0%{opacity:0;transform:translateY(6px)}100%{opacity:1;transform:translateY(0)}}</style>',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="none" stroke="{PU}" stroke-width="4"/>',
         f'<rect x="12" y="12" width="{W-24}" height="{H-24}" fill="none" stroke="{BL}" stroke-width="2"/>']
    for i in range(22):
        x, y = (i * 97) % (W - 40) + 20, (i * 53) % 24 + 16
        s.append(f'<rect x="{x}" y="{y}" width="4" height="4" fill="{WH}" style="animation:tw {1.2+(i%5)*.4}s steps(2) {i*.13}s infinite"/>')
    s.append(text("PLAYER STATS", 28, 26, 3, PU))
    cols = [("COMMITS", f"{total:,}", PU, "ALL TIME"), ("STREAK", f"{cur}", BL, "DAYS NOW"), ("BEST", f"{longest}", "#00E5A0", "DAYS EVER")]
    cw = (W - 56) // 3
    for i, (lab, val, col, sub) in enumerate(cols):
        x0 = 28 + i * cw
        s.append(f'<g style="transform-origin:{x0}px 80px;animation:pop .5s steps(5) {i*.25}s both">')
        s.append(f'<rect x="{x0}" y="54" width="{cw-14}" height="86" fill="#0b0f1a" stroke="{col}" stroke-width="3"/>')
        s.append(text(lab, x0 + 12, 64, 2, DIM))
        s.append(text(val, x0 + 12, 86, 5, col))
        s.append(text(sub, x0 + 12, 124, 2, DIM))
        s.append("</g>")
    fx, fy = 28 + cw + cw - 14 - 44, 66
    flame = ["000100","001110","011110","011111","111111","110111","011110"]
    s.append('<g style="animation:fl .6s steps(2) infinite">')
    for r, row in enumerate(flame):
        for c, v in enumerate(row):
            if v == "1":
                col = "#FFD23F" if (r >= 4 and 1 <= c <= 4) else "#FF6A00"
                s.append(f'<rect x="{fx+c*5}" y="{fy+r*5}" width="5" height="5" fill="{col}"/>')
    s.append("</g>")
    # heatmap: last 52 weeks inside the same card
    nw, pitch, cs = 52, 14, 11
    start = today - dt.timedelta(days=today.weekday() + 1 + (nw - 1) * 7)
    pal = ["#121726", "#4a1566", "#8a1db3", BL, PU]
    for wk in range(nw):
        for dow in range(7):
            d = start + dt.timedelta(days=wk * 7 + dow)
            if d > today:
                continue
            lvl = days.get(d.isoformat(), (0, 0))[1]
            s.append(f'<rect x="{28+wk*pitch}" y="{152+dow*pitch}" width="{cs}" height="{cs}" fill="{pal[lvl]}" style="animation:up .4s steps(4) {wk*.05:.2f}s both"/>')
    s.append(f'<rect x="{W-40}" y="26" width="10" height="10" fill="{PU}" style="animation:bl 1s steps(1) infinite"/>')
    s.append(text(f"UPDATED {today.isoformat()}", W - 60 - width(f"UPDATED {today.isoformat()}", 2), 28, 2, DIM))
    s.append("</svg>")
    open("assets/stats.svg", "w").write("".join(s))

if __name__ == "__main__":
    main()

