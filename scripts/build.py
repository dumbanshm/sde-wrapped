#!/usr/bin/env python3
"""Assemble a Wrapped page from stats.json (+ optional events.json, manual.json).

usage: build.py --stats stats.json [--events events.json] [--manual manual.json] --out wrapped.html

Writes ONE self-contained HTML file (no network, no CDN). Open it in any browser.
Also writes <out>.config.json: the exact slide list used, so you can hand-edit it and re-run with --config.
"""
import argparse, json, os
from datetime import datetime, timedelta, date

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "template.html")


def load(p):
    return json.load(open(p)) if p and os.path.exists(p) else {}


def d(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


def auto_slides(st, ev, man):
    year = man.get("year") or (int(st["range"]["first"][:4]) if st else date.today().year)
    name = man.get("name", "You")
    S = []
    S.append(dict(type="hero", kicker="%s · Wrapped" % name, title=str(year), sub=man.get("hero_sub", "Your year, in numbers.")))
    if st:
        S.append(dict(type="count", kicker="You pushed", value=st["total_commits"], unit="commits",
                      sub="%d repos · %d active days" % (st["repo_count"], st["active_days"])))
        ln = st["lines"]
        if ln["added"] >= 1000:
            S.append(dict(type="count", kicker="You wrote", value=ln["added"], unit="lines of code",
                          sub="+%s / -%s · net %s" % (format(ln["added"], ","), format(ln["deleted"], ","), format(ln["net"], ","))))
        first = d(st["range"]["first"]); last = d(st["range"]["last"])
        start = first - timedelta(days=first.weekday())
        end = last + timedelta(days=(6 - last.weekday()))
        hm = dict(type="heatmap", start=start.isoformat(), end=end.isoformat(), days=st["days"], unit="commits")
        g = st["longest_gaps"][0] if st["longest_gaps"] else None
        if g and g["days"] >= 21:
            hm["gap"] = dict(**{"from": (d(g["from_"]) + timedelta(days=1)).isoformat(), "to": (d(g["to"]) - timedelta(days=1)).isoformat()},
                             label="%d days\nof nothing." % g["days"])
        S.append(hm)
        night = st["night_commits"]
        if st["total_commits"] and night / st["total_commits"] >= .2:
            S.append(dict(type="hours", counts=st["hours"], nightEnd=6, unit="commits"))
        runs = [r for r in st["repos"] if r["commits"] >= 2 and r["span_hours"] <= 96]
        runs.sort(key=lambda r: r["span_hours"])
        runs = runs[:4]
        if runs and runs[0]["span_hours"] <= 36:
            S.append(dict(type="race", kicker="Speedruns · first commit → last", title="Built it\nbefore lunch.", unit="h",
                          items=[dict(label=r["name"], value=max(.1, r["span_hours"])) for r in sorted(runs, key=lambda r: -r["span_hours"])]))
        top = st["repos"][:7]
        if len(top) >= 3:
            S.append(dict(type="bars", kicker="Top repos · commits", title="One repo\nate the year." if top[0]["commits"] > .4 * st["total_commits"] else "Where it went.",
                          items=[dict(label=r["name"], value=r["commits"]) for r in top]))
        pf = st["prefixes"]
        if pf.get("feat") and pf.get("fix"):
            S.append(dict(type="versus", kicker="Commit message vibes", a=dict(value=pf["feat"], label="start with feat"),
                          b=dict(value=pf["fix"], label="start with fix"), sub="Move fast. Fix later. Allegedly."))
        months = st["months"]
        if len(months) >= 4:
            ks = sorted(months)
            y, m = int(ks[0][:4]), int(ks[0][5:])
            ly, lm = int(ks[-1][:4]), int(ks[-1][5:])
            nz = [v for v in months.values() if v] or [1]
            avg = sum(nz) / len(nz)
            lines = []
            while (y, m) <= (ly, lm):
                k = "%04d-%02d" % (y, m); c = months.get(k, 0)
                mn = datetime(y, m, 1).strftime("%b")
                lines.append(dict(status="bad" if c == 0 else "warn" if c < .25 * avg else "ok", text=mn,
                                  note="no commits" if c == 0 else "%d commits" % c))
                m += 1
                if m == 13: y, m = y + 1, 1
            S.append(dict(type="terminal", kicker="neglect detection", title="Systems check.", lines=lines))
        j1 = date(year, 1, 1)
        aw = sorted({(d(k) - j1).days // 7 for k in st["days"] if d(k).year == year})
        S.append(dict(type="weeks", kicker="Life calendar · 1 cell = 1 week", title="weeks with activity.", activeWeeks=aw, totalWeeks=53,
                      future=man.get("future_weeks", 0), futureLabel=man.get("future_label", "")))
    # work events
    if ev:
        cats = sorted(ev.items(), key=lambda kv: -kv[1]["total"])
        for c, v in cats:
            S.append(dict(type="count", kicker=man.get("event_kicker", "You closed out"), value=v["total"], unit=c,
                          sub="%d active days" % v["active_days"]))
        if len(cats) >= 3:
            S.append(dict(type="bars", kicker="Work · by the numbers", title="Where the\nwork went.", items=[dict(label=c, value=v["total"]) for c, v in cats[:7]]))
        combo = {}
        for c, v in cats:
            for k, n in v["days"].items(): combo[k] = combo.get(k, 0) + n
        if combo:
            ks = sorted(combo); first, last = d(ks[0]), d(ks[-1])
            S.append(dict(type="heatmap", kicker="Work, day by day", title="Your year\nat work.", start=(first - timedelta(days=first.weekday())).isoformat(),
                          end=(last + timedelta(days=6 - last.weekday())).isoformat(), days=combo, unit="items"))
        longest = [(c, v["longest_hours"]) for c, v in cats if v.get("longest_hours")]
        if len(longest) >= 2:
            S.append(dict(type="race", kicker="Longest-running item per type", title="Marathons.", unit="h", items=[dict(label=c, value=h) for c, h in sorted(longest, key=lambda x: -x[1])[:4]]))
    if man.get("extra_counts"):
        for e in man["extra_counts"]:
            S.append(dict(type="count", **e))
    if man.get("ticker_words"):
        S.append(dict(type="ticker", kicker=man.get("ticker_kicker", ""), value=man.get("ticker_value", 0), unit=man.get("ticker_unit", ""), sub=man.get("ticker_sub", ""),
                      words=man["ticker_words"], words2=man.get("ticker_words2")))
    if man.get("scores"):
        S.append(dict(type="rings", kicker="Report card", title="Honest scores.", items=man["scores"]))
    aw = man.get("awards")
    if not aw and man.get("auto_awards") and st:
        aw = []
        if st["total_commits"] and st["night_commits"] / st["total_commits"] >= .3: aw.append(dict(icon="moon", title="Night Shift", sub="%d%% of commits after midnight" % round(100 * st["night_commits"] / st["total_commits"])))
        if st["longest_gaps"] and st["longest_gaps"][0]["days"] >= 30: aw.append(dict(icon="ghost", title="Went Dark", sub="%d days, no commits" % st["longest_gaps"][0]["days"]))
        if st["repos"]: aw.append(dict(icon="dumbbell", title="Final Boss Repo", sub="%s · %d commits" % (st["repos"][0]["name"], st["repos"][0]["commits"])))
        aw.append(dict(icon="zap", title="Busiest Day", sub="%s · %d commits" % (st["busiest_day"]["date"], st["busiest_day"]["commits"])))
        aw.append(dict(icon="flame", title="Longest Streak", sub="%d days in a row" % st["longest_streak_days"]))
    if aw:
        S.append(dict(type="awards", items=aw))
    if man.get("words"):
        S.append(dict(type="words", words=man["words"]))
    if man.get("ticket"):
        S.append(dict(type="ticket", **man["ticket"]))
    S.append(dict(type="end", kicker=man.get("end_kicker", "next year · the only note"), lines=man.get("end_lines", ["Fewer trailers.", "More users."])))
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats"); ap.add_argument("--events"); ap.add_argument("--manual")
    ap.add_argument("--config", help="skip auto-generation and use this slide list (the .config.json from a previous build)")
    ap.add_argument("--out", default="wrapped.html")
    a = ap.parse_args()
    st, ev, man = load(a.stats), load(a.events), load(a.manual)
    if a.config:
        cfg = load(a.config)
    else:
        if not st and not ev: raise SystemExit("need --stats and/or --events")
        slides = man.get("slides") or auto_slides(st, ev, man)
        cfg = dict(title=man.get("title", "%s · %s Wrapped" % (man.get("name", "You"), man.get("year", ""))), slides=slides)
    html = open(TEMPLATE).read()
    html = html.replace("__TITLE__", cfg.get("title", "Wrapped")).replace("/*__DATA__*/", "window.WRAPPED=" + json.dumps(cfg) + ";")
    open(a.out, "w").write(html)
    json.dump(cfg, open(a.out + ".config.json", "w"), indent=1)
    print("wrote", a.out, "(%d slides)" % len(cfg["slides"]), "and", a.out + ".config.json")


if __name__ == "__main__":
    main()
