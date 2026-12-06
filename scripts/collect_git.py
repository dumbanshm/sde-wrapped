#!/usr/bin/env python3
"""Collect "Wrapped" stats from local git repos. Runs fully offline.

usage: collect_git.py --root ~/code [--root ~/work] [--author you@x.com]
                      [--since 2026-01-01] [--until 2026-12-31] [--all-branches]
                      [--tz-note] --out stats.json

Everything is read with plain `git log`; nothing is sent anywhere.
Python 3.8+ stdlib only.
"""
import argparse, json, os, re, subprocess, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta

LOCK = ["package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Cargo.lock",
        "Gemfile.lock", "go.sum", "*.min.js", "*.map", "*.svg", "*.ipynb", "*.csv", "*.json"]
SEP = "\x1f"


def sh(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors="replace")
    return r.stdout if r.returncode == 0 else ""


def find_repos(roots, depth=3):
    seen = []
    for root in roots:
        root = os.path.expanduser(root)
        base = root.rstrip("/").count("/")
        for dp, dn, _ in os.walk(root):
            dn[:] = [d for d in dn if d not in ("node_modules", ".venv", "venv", "dist", "build", "Library", ".cache")]
            if ".git" in dn or os.path.isfile(os.path.join(dp, ".git")):
                seen.append(dp)
                dn[:] = []
            elif dp.count("/") - base >= depth:
                dn[:] = []
    return sorted(set(seen))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", action="append", required=True)
    ap.add_argument("--author", action="append", help="email or name substring; repeatable. Strongly recommended at work.")
    ap.add_argument("--since", default="2026-01-01")
    ap.add_argument("--until", default="2026-12-31")
    ap.add_argument("--all-branches", action="store_true")
    ap.add_argument("--include-merges", action="store_true")
    ap.add_argument("--out", default="stats.json")
    ap.add_argument("--redact-repo-names", action="store_true", help="replace repo names with Project A, B, C")
    a = ap.parse_args()

    repos = find_repos(a.root)
    if not repos:
        sys.exit("no git repos found under " + ", ".join(a.root))

    days, hours, wdays, months = Counter(), [0] * 24, [0] * 7, Counter()
    prefixes, per_repo = Counter(), []
    added = deleted = files = 0
    all_stamps = []

    for n, repo in enumerate(repos):
        base = ["git", "log", "--since", a.since, "--until", a.until + " 23:59:59"]
        if not a.include_merges:
            base.append("--no-merges")
        if a.all_branches:
            base.append("--all")
        for au in (a.author or []):
            base.append("--author=" + au)
        # pass 1: every commit counts (no path filter, so svg/json-only commits still count)
        out = sh(base + ["--date=format:%Y-%m-%d %H:%M:%S %u", "--format=%H" + SEP + "%ad" + SEP + "%s"], repo)
        if not out.strip():
            continue
        r = dict(name=os.path.basename(repo), path=repo, commits=0, added=0, deleted=0, stamps=[])
        seen_hash = set()
        for line in out.splitlines():
            if SEP not in line:
                continue
            h, ad, subj = line.split(SEP, 2)
            if h in seen_hash:
                continue
            seen_hash.add(h)
            d, t_, wd = ad.split(" ")
            dt = datetime.strptime(d + " " + t_, "%Y-%m-%d %H:%M:%S")
            days[d] += 1; hours[dt.hour] += 1; wdays[int(wd) - 1] += 1; months[d[:7]] += 1
            m = re.match(r"^([A-Za-z]+)(\(.+?\))?!?:", subj)
            if m:
                prefixes[m.group(1).lower()] += 1
            r["commits"] += 1; r["stamps"].append(dt); all_stamps.append(dt)
        # pass 2: lines of code, with lockfiles/generated files excluded
        out2 = sh(base + ["--format=%H" + SEP, "--numstat", "--", "."] + [":(exclude)" + p for p in LOCK], repo)
        for line in out2.splitlines():
            p_ = line.split("\t")
            if len(p_) >= 3 and p_[0].isdigit() and p_[1].isdigit():
                r["added"] += int(p_[0]); r["deleted"] += int(p_[1]); files += 1
        added += r["added"]; deleted += r["deleted"]
        if r["commits"]:
            st = sorted(r["stamps"])
            r["first"] = st[0].isoformat(); r["last"] = st[-1].isoformat()
            r["span_hours"] = round((st[-1] - st[0]).total_seconds() / 3600, 1)
            r["active_days"] = len({s.date() for s in st})
            del r["stamps"]
            per_repo.append(r)

    if not per_repo:
        sys.exit("no commits matched (check --author / --since / --until)")

    # gaps + streaks
    ds = sorted(datetime.strptime(d, "%Y-%m-%d").date() for d in days)
    gaps = sorted(((ds[i + 1] - ds[i]).days, ds[i].isoformat(), ds[i + 1].isoformat()) for i in range(len(ds) - 1))[-3:][::-1]
    best = cur = 1
    for i in range(1, len(ds)):
        cur = cur + 1 if (ds[i] - ds[i - 1]).days == 1 else 1
        best = max(best, cur)
    busiest = days.most_common(1)[0]
    total = sum(days.values())
    per_repo.sort(key=lambda r: -r["commits"])
    if a.redact_repo_names:
        for i, r in enumerate(per_repo):
            r["name"] = "Project " + chr(65 + i % 26); r["path"] = ""

    stats = dict(
        range=dict(since=a.since, until=a.until, first=min(days), last=max(days)),
        total_commits=total, active_days=len(days), longest_streak_days=best,
        longest_gaps=[dict(days=g, from_=f, to=t) for g, f, t in gaps],
        busiest_day=dict(date=busiest[0], commits=busiest[1]),
        days=dict(days), hours=hours, weekdays=wdays, months=dict(sorted(months.items())),
        prefixes=dict(prefixes.most_common(12)),
        lines=dict(added=added, deleted=deleted, net=added - deleted, files_touched=files,
                   note="excludes lockfiles, minified, maps, svg, ipynb, csv, json"),
        night_commits=sum(hours[:6]), repos=per_repo, repo_count=len(per_repo),
        tz_note="hours are the committer's local clock stored in each commit; travel/timezone changes will blur them",
    )
    json.dump(stats, open(a.out, "w"), indent=1)
    print("repos:", len(per_repo), "commits:", total, "active days:", len(days), "lines +%d -%d" % (added, deleted))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
