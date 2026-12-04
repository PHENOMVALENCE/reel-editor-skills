---
name: clip-analyst
description: Survey, compare and rank raw video clips and photos for a reel. Finds the best moments inside each clip (action, hero, establishing), trims dead or shaky footage, sizes clips up (fps, resolution, slow-mo, audio), and maps reference reels.
---

# Clip analyst

## Quick run
```bash
python -m reelkit analyze clips/* --sheets sheets/ --json report.json --n 6
```
Prints, for each clip: resolution, fps, duration, audio, `slowmo` (≥50fps), the usable range, the top moments with scores and tags (`impact`, `hero`, `shaky`, `dead`, `bad_exposure`), and an overall rank. Clips are sorted best first.

**How scoring works** (`engine/reelkit/analyze.py`):
- motion 40%, sharpness 30%, exposure 15%, audio peaks 15%
- shaky or whip moments ×0.45
- messy first 0.4s and last 1.5s ×0.7
- dead frames (black or very blurry) count as 0

## Always look yourself
Scores don't understand story. Open each `sheets/*_sheet.jpg` (2fps, timestamped) and check:
- **Hero:** best-looking, often low angle or 60fps. **Impact:** strike, tackle, jump, hands raised. **Establishing:** wide, lights, venue. **Texture:** close-ups.
- Burned-in **handles, names, timers or watermarks**: note the time range and screen box, so you can blur them with the segment's `blur: [[x0,y0,x1,y1,t0,t1]]` (1080×1920 pixel coordinates).
- **Faces** that need consent or should be avoided.

To time an exact moment, take a short dense sheet:
```bash
ffmpeg -ss 12 -t 3 -i clip.mp4 -vf "fps=10,scale=120:-1,drawtext=text='%{pts\:flt}+12':fontsize=14:fontcolor=yellow,tile=10x3" -frames:v 1 dense.jpg
```

## Comparing and sizing up
- Prefer 60fps, 1080p or higher, sharp, well-exposed clips for long holds and slow motion.
- 480p or night clips go into fast cuts and strobes.
- Several takes of the same action: keep the sharpest with the clearest motion, and use the others as strobe fills.
- Photos: Ken Burns, 2–3.5s, push-in for tension and pull-out for endings.

## Output to the timeline
For each chosen moment, write a segment: `{"type":"clip","src":..., "in": t_in, "out": t_out, "curve": "ramp" if impact}`. Make sure every clip appears at least once, and the best 10% twice (once in the montage, once in the strobe).

## Mapping a reference reel
1. `python -m reelkit sheet ref.mp4 ref_sheet.jpg --fps 4`
2. Caption band at 10fps: `-vf "fps=10,crop=iw:ih*0.5:0:ih*0.45,scale=180:-1,drawtext=...,tile=13x4"`
3. Write down the section timings, caption words with their times, the caption design, transitions, effects and pacing. See `docs/02-hooks-and-story.md` and `research/findings.md` for examples.
