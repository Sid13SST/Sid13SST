"""Rewrites the OSS block in README.md from the public GitHub search API."""
import json, os, re, urllib.request, urllib.parse

USER = "Sid13SST"
SKIP = ("KnightKnight27/", "anushkabhansalii/")  # coursework / friend repos
q = f"author:{USER} type:pr -user:{USER}"
url = "https://api.github.com/search/issues?per_page=100&q=" + urllib.parse.quote(q)
h = {"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"}
if os.environ.get("GITHUB_TOKEN"):
    h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
items = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30))["items"]
rows = []
for i in items:
    repo = i["repository_url"].split("repos/")[1]
    if repo.startswith(SKIP):
        continue
    merged = bool(i.get("pull_request", {}).get("merged_at"))
    if i["state"] == "closed" and not merged:
        continue  # closed without merging (e.g. resubmitted)
    rows.append((0 if merged else 1, i["updated_at"], repo, i["number"], i["title"], merged, i["html_url"]))
rows.sort(key=lambda r: (r[0], r[1]), reverse=False)
rows.sort(key=lambda r: r[1], reverse=True)
rows.sort(key=lambda r: r[0])
nm = sum(1 for r in rows if r[5]); no = len(rows) - nm
lines = [f"**{nm} merged / {no} open** pull requests to other projects (auto-updated)", "", "| | Project | Change |", "| :-: | :-- | :-- |"]
for _, _, repo, n, title, merged, link in rows[:5]:
    t = title.replace("|", "/")
    t = t if len(t) <= 62 else t[:59].rstrip() + "..."
    lines.append(f"| {'🟣' if merged else '🟢'} | [{repo}#{n}]({link}) | {t} |")
block = "\n".join(lines)
s = open("README.md", encoding="utf-8").read()
s2 = re.sub(r"(<!--OSS:START-->).*?(<!--OSS:END-->)", lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), s, flags=re.S)
if s2 != s:
    open("README.md", "w", encoding="utf-8").write(s2)
print(nm, no)

