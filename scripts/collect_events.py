#!/usr/bin/env python3
"""Turn a CSV of work events into Wrapped stats. Works for ANY non-git source:
tickets/SIMs closed, pipelines managed, reviews written, investigations, docs, on-call pages, deploys, etc.

usage: collect_events.py --csv events.csv [--csv more.csv] --out events.json

CSV columns (header required; extra columns ignored):
  date        YYYY-MM-DD (or ISO timestamp)               required
  category    short label, e.g. "SIMs closed"             required
  count       how many (default 1)                        optional
  hours       duration of this item (open->close etc.)    optional
  title       free text; NEVER leave sensitive text here  optional (only used for --keep-titles)

Counts only by default: titles are dropped so nothing sensitive reaches the page.
"""
import argparse, csv, json
from collections import defaultdict
from datetime import datetime

ap = argparse.ArgumentParser()
ap.add_argument("--csv", action="append", required=True)
ap.add_argument("--out", default="events.json")
ap.add_argument("--keep-titles", action="store_true")
a = ap.parse_args()

cats = defaultdict(lambda: dict(total=0, days=defaultdict(int), hours=[], titles=[]))
for path in a.csv:
    for row in csv.DictReader(open(path, newline="", encoding="utf-8-sig")):
        d = (row.get("date") or "").strip()[:10]
        c = (row.get("category") or "").strip()
        if not d or not c:
            continue
        datetime.strptime(d, "%Y-%m-%d")
        n = int(float(row.get("count") or 1))
        cats[c]["total"] += n
        cats[c]["days"][d] += n
        if row.get("hours"):
            try:
                cats[c]["hours"].append(float(row["hours"]))
            except ValueError:
                pass
        if a.keep_titles and row.get("title"):
            cats[c]["titles"].append(row["title"].strip())

out = {}
for c, v in cats.items():
    hs = sorted(v["hours"])
    out[c] = dict(total=v["total"], days=dict(v["days"]), active_days=len(v["days"]),
                  median_hours=hs[len(hs) // 2] if hs else None,
                  longest_hours=hs[-1] if hs else None, fastest_hours=hs[0] if hs else None,
                  titles=v["titles"] if a.keep_titles else [])
json.dump(out, open(a.out, "w"), indent=1)
for c, v in sorted(out.items(), key=lambda kv: -kv[1]["total"]):
    print("%-28s %6d  (%d active days)" % (c, v["total"], v["active_days"]))
print("wrote", a.out)
