"""Rewrites the OSS block in README.md from the public GitHub search API."""
import json, os, re, urllib.request, urllib.parse

USER = "Sid13SST"
# coursework, friend repos, an internship-only PR and a third-party repo: kept off the profile
SKIP = (
    "KnightKnight27/",
    "anushkabhansalii/",
    "Priyanshu-byte-coder/devtrack/",
    "adityakumarsingh0002-max/",
)
# merged fixes that shipped in a release, noted on their row
NOTE = {("pandas-dev/pandas", 72592): " - shipped in 3.1.x (#73137)"}
q = f"author:{USER} type:pr is:merged -user:{USER}"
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
    merged_at = i.get("pull_request", {}).get("merged_at")
    if not merged_at:
        continue  # merged contributions only
    rows.append((merged_at, repo, i["number"], i["title"], i["html_url"]))
rows.sort(key=lambda r: r[0], reverse=True)
lines = [f"**{len(rows)} merged** pull requests to other projects (auto-updated)", "", "| | Project | Change |", "| :-: | :-- | :-- |"]
for _, repo, n, title, link in rows[:6]:
    t = title.replace("|", "/") + NOTE.get((repo, n), "")
    limit = 82 if (repo, n) in NOTE else 62
    t = t if len(t) <= limit else t[: limit - 3].rstrip() + "..."
    lines.append(f"| \U0001F7E3 | [{repo}#{n}]({link}) | {t} |")
block = "\n".join(lines)
s = open("README.md", encoding="utf-8").read()
s2 = re.sub(r"(<!--OSS:START-->).*?(<!--OSS:END-->)", lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), s, flags=re.S)
if s2 != s:
    open("README.md", "w", encoding="utf-8").write(s2)
print(len(rows), 0)
