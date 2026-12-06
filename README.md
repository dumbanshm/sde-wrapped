# sde-wrapped

Turn your real data into a **Spotify-Wrapped-style, scroll-animated year-in-review**: one giant stat per slide, a GitHub-style heatmap that plays like a video, stopwatch races, score rings, award cards that fly in, a boarding-pass ending with confetti.

- Reads **git history** (commits, lines of code, hours, gaps, streaks, speedruns) and **CSV exports** of work items (tickets closed, pipelines managed, reviews, investigations, docs, on-call pages...).
- Outputs **one self-contained HTML file**. No CDN, no network, no uploads.
- Works as a **Claude Code skill** (`SKILL.md`) or as plain Python scripts.

## Install as a Claude Code skill

```bash
git clone https://github.com/dumbanshm/sde-wrapped ~/.claude/skills/wrapped
```

Then ask Claude: "make me a Wrapped for 2026".

## Use the scripts directly (Python 3.8+, stdlib only)

```bash
S=~/.claude/skills/wrapped/scripts
python3 $S/collect_git.py --root ~/code --author you@example.com --since 2026-01-01 --until 2026-12-31 --out stats.json
python3 $S/collect_events.py --csv work_events.csv --out events.json        # optional
python3 $S/build.py --stats stats.json --events events.json --manual manual.json --out wrapped.html
open wrapped.html
```

`manual.json` (name, scores, awards, three words, next-stop ticket) is optional; see `assets/example-manual.json`. Work CSV format: `assets/example-events.csv`.

## What's inside

| Path | What |
|---|---|
| `SKILL.md` | the workflow and rules Claude follows |
| `assets/template.html` | the animation engine: 15 slide types, built-in SVG icons |
| `scripts/collect_git.py` | offline git stats |
| `scripts/collect_events.py` | CSV to stats (counts only, titles dropped) |
| `scripts/build.py` | assembles the page + an editable slide config |
| `references/stats-catalog.md` | ~60 stats, where they come from, how to compute them, pitfalls |
| `references/animation-playbook.md` | how the scroll-scrubbing works and how to add slides |

## Privacy

Everything runs locally. Use counts, not titles. Don't put customer, ticket or incident text on a slide. At work, follow your employer's policy on AI tools and on sharing individual metrics. See `SKILL.md`.

## License

MIT
