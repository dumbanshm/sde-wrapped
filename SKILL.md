---
name: wrapped
description: Build a Spotify-Wrapped-style scroll-animated year-in-review page from real data (git history, ticket/pipeline/review exports, optional AI-chat history). Use when the user asks for a "Wrapped", year in review, work recap, team or personal stats story, or "my year in numbers". Runs fully offline and outputs one self-contained HTML file.
---

# Wrapped

Turn real numbers into a full-screen, scroll-scrubbed story: one giant stat per slide, almost no words.

## The rules (learned the hard way)

1. **Numbers come from scripts, never from memory.** Run the collectors. If a number isn't in a JSON file, it doesn't go on a slide.
2. **Label what is measured vs. inferred.** "74 commits after midnight" is measured. "You avoid risk" is a guess. Awards and personality words are opinions; say so in your summary to the user.
3. **Ask before you assume.** Session titles, commit messages and ticket counts say *what* happened, not *why*. When the user corrects an interpretation (an earlier draft read a skipped event as avoidance; it was a deliberate choice), update the page and own the mistake.
4. **One idea per slide, ≤ 10 words.** Big number, tiny label. Cut every sentence you can.
5. **No emoji. Use the built-in SVG icons** (`icon` names below). Emoji render differently per OS and look cheap.
6. **Don't flatter, don't invent.** Honest scores, real gaps ("69 days of nothing" is a feature, not something to hide).
7. **Check the data's blind spots** (see `references/stats-catalog.md`): squashed history, bots, timezone, author filters, repos outside the scanned folder, work done in tools that leave no trace.

## Workflow

```
1. Decide scope        personal | work | team   (ask the user if unclear; see Privacy below)
2. Collect             scripts/collect_git.py    -> stats.json     (commits, hours, gaps, LOC, repos)
                       scripts/collect_events.py -> events.json    (tickets, pipelines, reviews, etc. from CSV)
3. Write manual.json   name, year, scores, awards, three words, ticker words, ticket/next-stop, end lines
4. Build               scripts/build.py --stats stats.json [--events events.json] --manual manual.json --out wrapped.html
5. Verify              open in a browser, scroll every slide, check numbers against the JSON, check console for errors
6. Edit                hand-edit wrapped.html.config.json (reorder / delete / rewrite slides) then:
                       build.py --config wrapped.html.config.json --out wrapped.html
```

Scripts live in `~/.claude/skills/wrapped/scripts/` (Python 3.8+, stdlib only). Run each with `--help`.

### Quick start

```bash
S=~/.claude/skills/wrapped/scripts
python3 $S/collect_git.py --root ~/code --author you@example.com --since 2026-01-01 --until 2026-12-31 --out stats.json
python3 $S/collect_events.py --csv my_work_events.csv --out events.json      # optional
python3 $S/build.py --stats stats.json --events events.json --manual manual.json --out wrapped.html
open wrapped.html
```

`--author` is important on shared/work repos or your numbers will include teammates. Use `--redact-repo-names` if repo names are sensitive.

## manual.json (all optional)

```json
{
  "name": "Your Name", "year": 2026, "hero_sub": "Your year, in numbers.",
  "auto_awards": true,
  "awards": [{"icon":"moon","title":"Night Shift","sub":"55% of commits after midnight"}],
  "scores": [{"label":"Execution","value":8},{"label":"Consistency","value":4}],
  "words": ["Builder.","Nocturnal.","Restless."],
  "ticker_words": ["PROJECT A","PROJECT B"], "ticker_words2": ["SHIP","POLISH","REPEAT"],
  "ticker_kicker": "AI sessions", "ticker_value": 44, "ticker_unit": "sessions",
  "extra_counts": [{"kicker":"You fixed","value":212,"unit":"bugs"}],
  "future_weeks": 26, "future_label": "2027 · next role, Jan → Jun",
  "ticket": {"title": "Next stop", "sub": "Jan → Jun"},
  "end_lines": ["Fewer trailers.", "More users."]
}
```

`awards` omitted + `auto_awards: true` → awards derived from stats (night share, longest gap, top repo, busiest day, streak). Hand-written awards are better; use auto only as a draft.

## Icons

Awards take `"icon": "<name>"`. Built-in names: `moon sun zap flame trophy rocket ticket film ghost dumbbell wrench door dice bug code git gitmerge clock star target users heart shield coffee search file check bell layers key chart`. Add more by adding a 24x24 stroke path to the `ICONS` object in `assets/template.html`.

## Slide types (template.html)

`hero · count · heatmap · hours · race · bars · versus · terminal · weeks · ticker · rings · awards · words · ticket · end`

Each takes a small JSON object (see `references/animation-playbook.md` for the schema and the scroll mechanics). Add a new type by adding one entry to the `B` object in `assets/template.html`: `html` string + `init(el)` returning `update(p)` where `p` is 0..1 scroll progress through that slide.

## Which stats to use

See `references/stats-catalog.md`: a menu of ~60 stats (personal and work), where each comes from, how to compute it, and what can go wrong. Pick **8–14** for the final page; more is noise.

## Work / team version (e.g. at a company)

- Git covers code. Everything else (tickets closed, pipelines managed, code reviews written, investigations, design/review docs, on-call pages, deploys, operational reviews) comes from your company's internal tools. **Do not guess their APIs.** Export from the tool's own dashboard/report to CSV (`date,category,count,hours`), then run `collect_events.py`. Details and column mapping in the catalog.
- For a team page: each person runs the collectors locally and shares only the generated `stats.json`/`events.json` (counts, no titles). `references/stats-catalog.md` has a "team merge" section.

## Privacy and sharing (read before running on work data)

- Everything is local: no CDN, no network calls, no uploads. Keep it that way.
- Use counts, not titles. `collect_events.py` drops titles by default. Never put customer names, ticket text, internal hostnames or incident details on a slide.
- Check your employer's policy on (a) using AI tools with work data, (b) sharing metrics publicly or with your team. If you use Claude Code on a work laptop, use only the approved setup. Safest path: have the scripts run locally and give the AI only the aggregated `stats.json`, not raw logs.
- Individual productivity numbers can be misread as performance ratings. Share intentionally, include context, and let the owner opt in.
- Prefer `--redact-repo-names` for anything leaving your machine.

## Final response to the user

Say: where numbers came from, what was *not* covered, which slides are opinion (awards, words, scores), and any correction you had to make. Offer one concrete next improvement.
