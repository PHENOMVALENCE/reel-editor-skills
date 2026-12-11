---
name: motion-fx
description: Add transitions, effects, animations and motion graphics to reels. Whip, flash, chroma glitch, dissolves, light leaks, strobe builds, punch-ins, beat pulse, shake, speed ramps, grain, bloom, glimpses, and PIL-drawn motion graphics (targets, flying objects, shockwaves, kinetic titles).
---

# Motion, transitions and effects

Every effect should mark a moment: **one transition family and one signature effect per reel**, plus the basics. Catalogues: `docs/08-transitions.md`, `docs/09-effects.md`, `docs/10-motion-graphics.md`, `docs/07-animation-and-easing.md`.

## Basics (on by default via `style`)
- **Zoom settle** on every cut (1.06 → 1.0 over 0.22s). **Cut flash + chroma** (minimal 0.35 / 18px, hype 0.55, teaser 0.75).
- **Beat pulse** (zoom +2–4% on every beat) and **punch-in** on hero caption words (+7%).
- Tune them in `options` in the timeline, for example `{"cut_fx": {"settle":1.06,"flash":0.35,"chroma":18,"frames":3}, "pulse":0.02}`.

## Timed FX (`fx` list)
| Moment | FX |
|---|---|
| Hook → body | `whip` (0.3s before the cut) + `flash` with tint `[255,200,220]` at the cut |
| Payoff line before the drop | `flash` 0.06 at its start, `fade` to white over the last 0.12–0.25s, cut on the drop |
| Hard word ("STUCK") | `shake` (0.35s, 30px) + `chroma` or `glitch` |
| Before a build | `darken_ramp` over the last 1.5 beats of the hero shot |
| End card | `flash` 1.0 at its start, `fade` out over the last 0.6s |
| Church section change | `dissolve` (0.8 beat), `light_leak` (gold), `bloom` on stage lights |
| Teaser | `grain` over everything (style `teaser` does this) |

## Lighting and overlay
- `"light": {"look": "golden", "strength": 0.7}` on a segment relights it (24 looks, `docs/16-lighting.md`, skill `lighting-looks`).
- `overlay` fx: a dark layer under the text (alpha 0.5–0.7), for quote reels and end cards.

## Segment-level motion
- **Speed ramp:** `"curve":"ramp"` (fast, then slow motion through the impact). Also `slowfast`, `fastslow`, `bullet`.
- **Slow motion:** with a 60fps source, set `out - in = 0.5–0.75 × (end - start)`.
- **Slow push:** `"zoom":[1.0,1.05]`. **Ken Burns** on photos: `"kenburns":"in"|"out"`.
- **Strobe build:** segment `strobe` with `steps: [["b:16",0.24],["b:20",0.12]]` (½ beats, then ¼ beats), alternating B&W, flash and chroma on each cut.
- **Glimpses:** segment `glimpses` (black with 4–5-frame flashes of footage that speed up) under a teaser voiceover.

## Motion graphics (custom PIL)
When a voiceover has a metaphor, animate it literally. See the recipe in `docs/10-motion-graphics.md` (target rings + spinning axe on an arc + shockwave + shake, landing on the spoken word). Build it as a small Python function that draws frames, render it to an mp4, then use it as a `clip` segment. Or generate it with Higgsfield Editorial Motion Graphics if that's connected (`docs/13-toolkit.md`).

## Style budgets
| Style | Use | Avoid |
|---|---|---|
| Minimal Pro | whip hook, flash + chroma cuts at 0.35, strobe build | grain, brackets, heavy shake |
| Teaser | glimpses, strong flashes, grain, flicker end card | bright colours, long holds |
| Hype | beat pulse, shake, karaoke pops, flash-cut opener | dissolves |
| Worship | dissolves, light leaks, bloom, slow push | glitch, strobe, shake |
