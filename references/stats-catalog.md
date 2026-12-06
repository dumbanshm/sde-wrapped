# Stats catalog

Pick 8–14. A great stat is **surprising, true, and visual**. Odd, specific stats beat generic totals.
Legend: [auto] script does it · [csv] one-liner or CSV export · [manual] needs a manual or tool-specific export

## A. Code (git) [auto] `collect_git.py`

| Stat | How | Watch out |
|---|---|---|
| Total commits, active days | `git log --no-merges` | Squash-merge workflows undercount you. Say "commits on your branches". |
| Lines written (+/-), net, files touched | `git log --numstat`, lockfiles/min/json/csv excluded | Generated code, vendored dirs, formatters, big renames inflate it. Exclude paths; never headline LOC as "productivity". |
| Heatmap (commits per day) | daily counts | Timezone = committer clock. |
| Peak hour, % after midnight | hour histogram | Travel, CI-authored commits and rebases (author date vs commit date) blur this. |
| Busiest day / weekday | counter | |
| Longest streak / longest gap | consecutive active days / max diff | A gap may be vacation, other tools, or other repos not scanned. Don't shame; just show it. |
| Speedruns (first→last commit per repo) | `span_hours` | Only meaningful for repos born this year. |
| Top repos by commits | per-repo | Redact names if sensitive. |
| feat vs fix ratio | conventional-commit prefixes | Only if you use the convention. |
| Commits per month ("systems check") | month counter | Partial current month looks like neglect. Note it. |
| Languages | `git ls-files` by extension, or `cloc` | Optional. |
| Reverts / "oops" commits | count messages matching `revert|oops|typo|wip` | Funny, low-risk. |

Extras worth adding by hand: biggest single commit (`git log --shortstat`), file you touched most (`git log --name-only | sort | uniq -c | sort -rn`), longest commit message, most-used word in messages.

## B. Work items (non-git) [csv] `collect_events.py`

Everything below is "export a list → CSV → `date,category,count,hours`". Map them however your org's tools allow. Typical sources (names vary by company; **use your org's own dashboards/exports, do not scrape**):

| Stat | Source type | `hours` meaning |
|---|---|---|
| Tickets / SIMs closed (or resolved) | ticketing tool's "resolved by me" report | open→resolve time (gives "fastest / longest ticket") |
| Bugs fixed | tickets labelled bug | same |
| Investigations performed / RCAs | tickets or docs tagged investigation / COE-style reviews | time spent or open→close |
| Pipelines managed / deploys shipped | pipeline/deploy tool history; count of promotions you triggered or owned | pipeline duration or approval wait |
| Code reviews written | code review tool "reviews by me" | |
| Review docs / design docs built | doc tool (wiki/docs) authored-by-me list | |
| On-call pages handled, ack time | paging tool export | time-to-ack |
| Operational reviews / meetings run | calendar export, filtered by title keyword | meeting length |
| Alarms tuned / dashboards built | monitoring tool change history | |
| Launches / releases | release calendar | |
| Mentoring sessions / interviews conducted | calendar or recruiting tool | |
| Docs/Wiki pages edited | doc history | |
| Incidents joined | incident tool | duration |

Good derived stats: **median time-to-close**, **fastest ticket**, **longest-lived ticket** (race slide!), **busiest on-call week**, **reviews written vs. received**, **streak of weeks with a deploy**, **tickets closed per month** (terminal "systems check").

Simple CSV recipe:
```
date,category,count,hours
2026-03-04,Tickets closed,1,6.5
2026-03-04,Reviews written,2,
2026-03-05,Pipelines managed,1,0.8
```
Keep titles out. If a tool only exports JSON, ask Claude to write a 10-line converter. Run it locally.

## C. AI / chat history [manual] (personal only, optional)

- Claude Code sessions live on disk per machine. Titles + dates give a timeline; counting sessions per project gives a "top topics" bar chart.
- Use verbatim quotes sparingly, and only your own.
- It's a **partial** record: only that machine, only that app. Say so on the page's notes, not as a slide.

## D. Fun / "random ass" stats

- % of commits between 00:00 and 05:59 · commits on weekends · commits on your birthday
- Longest gap vs. longest streak, side by side
- Hour of your most-productive day (hours slide)
- "Lines deleted" vs "lines added" (deleting more than you add = a refactor year)
- Number of repos started vs. repos with >20 commits (focus score)
- Time from first commit to "shipped" for each project
- Ratio of commits on a project's first 48h vs. the rest (sprinter vs. marathoner)
- Most-repeated word in commit messages
- Projects you came back to after >30 days
- Number of times you wrote "final", "really final", "fix again" (grep)

## E. Scores / awards / personality (opinion; label as such)

- Scores out of 10 need one-line evidence each (a number from the data). If you can't cite evidence, don't score it.
- Awards: tie each to a stat ("Went Dark · 69 days no commits"). A joke without a number is filler.
- Three words: pick from patterns that repeat in the data.

## F. Data hygiene checklist

- [ ] `--author` set correctly (all your emails: personal, work, noreply)
- [ ] Right date range; partial last month noted
- [ ] Repos outside the scanned folder? (`find ~ -name .git -maxdepth 4`)
- [ ] Cloned/vendored third-party repos not counted as yours (author filter fixes most)
- [ ] Bots excluded
- [ ] Squash merges / rebases explained
- [ ] Numbers on slides match JSON
- [ ] Anything sensitive in repo names, labels, awards?

## G. Team merge (optional)

Each teammate runs the collectors locally and shares `stats.json` / `events.json` (counts only). A team page can:
- sum totals (commits, tickets closed, reviews), heatmap = summed days,
- show **team** bars by category (not by person unless everyone opts in),
- awards for the *team* ("Busiest week", "Fastest ticket", "Reviews written: 1,204").
Never rank individuals publicly without their consent.
