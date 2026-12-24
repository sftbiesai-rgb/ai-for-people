#!/usr/bin/env python3
"""Save today's counts from index.html into history.json.
Run this after adding or changing entries, before publishing.
Running it twice on one day replaces that day's row."""
import datetime, json, os, re
from collections import Counter

os.chdir(os.path.dirname(os.path.abspath(__file__)))
page = open("index.html", encoding="utf-8").read()
counts = Counter()
tag = re.compile(r'data-where="([^"]+)" data-who="([^"]+)" data-focus="([^"]+)"(.*?)class="v ([ypn])"', re.S)
for where, who, focus, _, check in tag.findall(page):
    counts["total"] += 1
    for group, codes in (("where", where), ("who", who), ("focus", focus), ("check", check)):
        for code in codes.split():
            counts[f"{group}.{code}"] += 1
assert counts["total"] == page.count('data-where="'), "an entry is missing a tag or a verification label"

rows = json.load(open("history.json")) if os.path.exists("history.json") else []
today = datetime.date.today().isoformat()
rows = [r for r in rows if r["date"] != today] + [{"date": today, "counts": dict(sorted(counts.items()))}]
rows.sort(key=lambda r: r["date"])
with open("history.json", "w") as f:
    f.write("[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n")
print(today, counts["total"], "entries;", len(rows), "date(s) saved")
