# Animation playbook ("scrolly-mation")

## Core mechanic

Every slide is a tall `<section>` (e.g. `300vh`) containing a `position:sticky; top:0; height:100vh` stage. While you scroll through the section, the stage stays pinned and a progress value `p` (0→1) is computed:

```js
p = clamp((scrollY - section.offsetTop) / (section.offsetHeight - innerHeight))
```

Every animation is a pure function of `p` (so scrolling back reverses it). One `requestAnimationFrame` loop, only for sections near the viewport. No libraries, no network.

Helpers: `lp(a,b,t)` lerp · `ez(t)` ease-out cubic · `sg(p,a,b)` sub-range of p (use it to stagger: item i runs in `sg(p, .05+i*.07, .5+i*.07)`).

Tall sections = slower, more dramatic. Short = snappy. Typical: 220–420vh.

## Slide catalog (JSON → what happens on scroll)

| type | JSON | Scroll effect |
|---|---|---|
| `hero` | `{kicker,title,sub}` | title zooms ×5 and tilts, blobs drift |
| `count` | `{kicker,value,unit,sub}` | number counts up, dots light up (one per unit, capped 150) |
| `heatmap` | `{start,end,days:{date:n},unit,gap:{from,to,label}}` | playhead walks the calendar, cells light, date + running total tick, gap turns red and the headline flips |
| `hours` | `{counts[24],nightEnd,unit}` | clock ticks 12 AM→11 PM, bars rise in turn, night counter builds, ends on peak hour |
| `race` | `{items:[{label,value}],unit:"h"}` | stopwatches race; each gets ✓ at its finish time |
| `bars` | `{items:[{label,value,color?}]}` | staggered bar race with counting numbers |
| `versus` | `{a:{value,label},b:{...}}` | two halves slide in from opposite sides, counters run |
| `terminal` | `{lines:[{status:ok\|warn\|bad,text,note}]}` | lines type in, blinking cursor (✓ ! ✕ status board) |
| `weeks` | `{activeWeeks[],totalWeeks,future,futureLabel}` | life-calendar cells fill, future weeks pulse dashed |
| `ticker` | `{value,unit,words[],words2[]}` | two marquees driven by scroll position, opposite directions |
| `rings` | `{items:[{label,value /10}]}` | score rings fill + count |
| `awards` | `{items:[{icon,title,sub}]}` | cards fly in from random angles and spin into place |
| `words` | `{words[3]}` | words slam in from alternating sides |
| `ticket` | `{title,sub}` | boarding-pass slides in, confetti burst once |
| `end` | `{lines[]}` | letters drop in with rotation then wave; confetti |

## Writing a new slide type

```js
B.mything = s => ({
  h: 300,                                  // default height in vh
  html: `<div class="k">${esc(s.kicker)}</div><div class="n nn">0</div>`,
  init(el){ const n=$('.nn',el);           // grab nodes once
    return p => { n.textContent = fmt(s.value*ez(sg(p,.05,.85))) } }  // pure function of p
});
```
Then use `{"type":"mything",...}` in the config.

## Design rules that make it feel like Wrapped

- **One number per slide**, 20–35vw tall, tight negative letter-spacing (`-.05em` to `-.07em`), weight 900.
- **Flat saturated backgrounds**, rotate palette per slide; dark slides for data-viz (heatmap, terminal, weeks) so greens/yellows pop. Foreground is always a single contrasting color.
- **Kicker above, tiny label below.** Kicker = mono, uppercase, letter-spaced, 12px.
- **Sticky + scrub** beats autoplay: the reader controls the pace and can scrub back.
- **Count-ups use ease-out**; dots/cells use staggered thresholds, not CSS delays (so reversing works).
- **Hard cuts between sections** (next slide slides over the sticky one with a soft shadow).
- **Confetti once**, only on emotional beats (ticket, ending). Use `once(key, fn)` so scrolling back doesn't re-fire.
- **Cursor glow + top progress bar** for ambient polish.
- Respect `prefers-reduced-motion` (blobs hidden; consider reducing section heights).
- Keep each slide's DOM tiny (<300 nodes). The heatmap is the heaviest (≈250 cells), which is fine.
- Test: scroll every slide at 3 positions (30%, 70%, 100%), check the console, confirm every number equals the JSON.

## Assets

Everything is CSS/SVG/canvas, so there is nothing to download. **No emoji**: use the inline SVG icon set (`ICONS` in the template). For extra art:
- ASCII/pixel avatars: generate to an inline `<pre>` or SVG, not an image file.
- Logos or team marks: only if licensed; inline as SVG.
- Fonts: system stack (SF Pro / Inter / system-ui) + `ui-monospace`. No webfonts, so it works offline.

## Sharing

The output is one HTML file: attach it, drop it on an internal static host, or screen-record it (scroll slowly; the tab at 1080×1920 makes a phone-ratio story). Check your org's policy before hosting externally.
