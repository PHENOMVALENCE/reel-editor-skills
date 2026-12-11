# 14 · Pipeline architecture and the timeline schema (reelkit)

## Design

```
clips/ photos/ audio/
   │
   ▼
analyze ──► report.json (per-clip info, usable range, scored top moments, overall rank) + contact sheets
   │
audio ────► beat grid (b0, bp, bpm, hits) · comparison of candidate tracks · transcript → caption phrases
   │
draft ────► timeline.json  (hook → montage on beats → hero → strobe → end card, captions, fx)
   │            ▲
   │            └── human or agent edits the JSON (pick moments, rewrite captions, add fx)
   ▼
preview ──► stills sheet at chosen times (check before rendering)
   │
render ───► frame-by-frame PIL compositing → rawvideo RGB24 pipe → ffmpeg (x264 CRF 18 + AAC, loudnorm)
```

- **Everything is data.** The timeline is JSON. Changing the beat grid re-times every `b:` reference.
- **Sources are pre-extracted** as graded JPEG frames at their native fps and cached (`.reelkit_cache/`). Frames are looked up by **source time**, so any speed curve works, including ramps.
- **The virtual camera** (zoom, settle, pulse, punch-in, shake) is applied as crop-and-resize on each frame.
- **Captions are drawn after the camera**, so text doesn't zoom or shake unless intended.
- **Effect order per frame:** base frame → camera → under-text effects (chroma, glitch, light leak, bloom, darken, dissolve, cut flash) → captions → over-text effects (flash, fade, whip) → grain.

## Commands

```bash
export PYTHONPATH=engine          # or: pip install -e engine  (see SETUP.md)
python -m reelkit analyze clips/* --sheets sheets/ --json report.json
python -m reelkit audio audio/*.mp3 --len 24 --want energetic
python -m reelkit beats audio/song.mp3 --from 7.5
python -m reelkit transcribe clips/talk.mp4 --captions caps.json
python -m reelkit synth audio/beat.wav --dur 24 --bpm 125 --drop 3
python -m reelkit draft clips/* --out timeline.json --audio audio/song.mp3 \
       --hook "POV: it's December and you're" "still saying \"next year\"" \
       --chapters "early|Mornings." "late|nights~" "no days|Off!"
python -m reelkit preview timeline.json 1 3 6 9 12 15 18 21
python -m reelkit render timeline.json --out reel.mp4
python -m reelkit lookbook clip.mp4 looks.jpg --center 0.5 0.3          # all 24 lighting looks on one frame
python -m reelkit series clip.mp4 --out series.json --audio song.mp3   # 'N looks' series reel
python -m reelkit track clip.mp4 --out track.json                       # face/body track for reframing
python -m reelkit angles clip.mp4 --out angles.json [--subject x y] [--cta-keyword ANGLES]   # 'N angles' from one clip
```

## Timeline schema

Times are seconds **or** beat references `"b:12"` / `"b:12.5"` (= `b0 + k·bp`). Paths are relative to the timeline file.

```jsonc
{
  "output": "reel.mp4",
  "style": "minimal",               // minimal | teaser | hype | worship | talking  (sets defaults below)
  "accent": "pink",                 // pink | red | gold | white | "#RRGGBB" | [r,g,b]
  "grade": "house",                 // house | teaser | hype | worship | cinematic | none | raw ffmpeg filter string
  "duration": 24.9,
  "beats": {"b0": 10.12, "bp": 0.48},
  "options": {                      // override style defaults
    "cut_fx": {"settle": 1.06, "flash": 0.35, "chroma": 18, "frames": 3},
    "pulse": 0.02, "punch": 0.07, "grain": 0
  },
  "audio": {
    "tracks": [ {"file": "audio/song.mp3", "delay": 2.4, "start": 0, "volume": 1.0} ],
    "fade_out": 1.2, "loudnorm": true
  },
  "segments": [ ... ],              // what's on screen
  "captions": [ ... ],              // text layers
  "fx": [ ... ]                     // timed effects
}
```

### Segments

| type | fields |
|---|---|
| `clip` | `src, in, out` (source seconds), `curve` (lin, ramp, slowfast, fastslow, bullet), `zoom: [z0, z1]`, `brightness`, `saturation`, `bw`, `cut_fx` (false = no settle/flash on entry), `pulse` (false), `grade`, `blur: [[x0,y0,x1,y1,src_t0,src_t1], ...]` (hide handles or names) |
| `photo` | `src`, `kenburns` (in or out), `brightness`, `cut_fx` |

Any `clip` can take `camera: {shot, angle, move, amount, subject, roll, keystone, offset, mirror, zoom}` to re-frame it (virtual angles, docs/17). `subject` is `"track"` (auto face/body track, cached), `[x, y]`, or keyframes `[[t, x, y], ...]` in source seconds. The camera is applied before `light`.

Any `clip` or `photo` can also take `light: {look, strength, center, auto}`, which relights it in post with one of the 24 looks (docs/16). The top-level `"subject": [x, y]` sets the default `center`.
| `card` | `color` (solid background for text cards) |
| `strobe` | `sources: [[src, src_t], ...]`, `steps: [[until, step_seconds], ...]`, `alt_bw` (true), `flash` (0.6), `chroma` (14) |
| `glimpses` | `items: [[start, length, src, src_t], ...]`, `saturation` (0.55), `brightness` (0.75). Black between items |

`in`/`out` set the **source range**. The segment's on-screen length is `end - start`, so the ratio sets the speed: `out - in = 2 × (end - start)` plays at 2x.

### Captions

| style | fields |
|---|---|
| `minimal` | `start, end, lines: [[ [text, s or h or hp or a, t_in], ...], ...]`, `x` (80), `y` (0.72), `center` |
| `karaoke` | `start, end, words: [[TEXT, t], ...]`, `red: [words to keep in accent]`, `y` (0.79), `size` (96) |
| `pov` | `start, end, text: [line1, line2]`, `y` (0.11), `size` (50) |
| `bigword` | `start, end, words: [[TEXT, t_in, t_out?], ...]`, `color_last` (true), `size` (300), `y` |
| `stack` | `start, end, lines: [{words: [[w, t], ...], accent: bool}, ...]`, `size` (190), `x`, `y` |
| `scripture` | `start, end, text: [lines], ref`, `y`, `size` (100) |
| `endcard` | `start, end, mode` (pair, flicker, letters), `text`, `sub` |
| `quote` | `start, end, text` (string auto-wraps, or a list of lines), `size` (78), `y` (0.5), `max_w` (0.8), `line_h`, `delay`, `stagger`, `fade_in`, `fade_out` |
| `angle_label` | `start, end, index, title`, `x` (0.11), `y` (0.53), `size` (110), `color` (gold): gold number box + condensed title + underline |
| `checklist` | `start, end, items[]`, `times[]` (or `current`), `y` (0.62), `size` (34), `cols` (2): progress list, done / current / upcoming |
| `cam_hud` | `start, end, index, total, readout, cam_angle` (deg), `cam_dist`: top-right CAM panel |
| `cta` | `start, end, number, title[2], sub, keyword, promise[]`: comment-keyword call-to-action card with gold corners |
| `series_label` | `start, end, index, total, title`, `x` (0.055), `y` (0.12), `size` (54), `anim` (cut or fade) |

Minimal word styles: `s` = small connector word, `h` = hero white, `hp` = hero in the accent colour, `a` = serif italic accent.

### FX

| type | fields |
|---|---|
| `flash` | `at, dur, alpha, color` |
| `fade` | `start, end, direction` (out = to colour, in = from colour), `color` |
| `whip` | `start, end, color` (tint) |
| `shake` | `at, dur, amp` |
| `chroma` | `at, dur, px` |
| `glitch` | `at, dur` |
| `light_leak` | `start, end, color, strength` |
| `bloom` | `start, end, strength` |
| `darken_ramp` | `start, end, max` (alpha 0–255) |
| `dissolve` | `start, end` (cross-fade from the previous segment into the current one) |
| `grain` | `start, end, amt` |
| `overlay` | `start, end, alpha` (0–1), `alpha_to` (animate), `color`: a dark (or coloured) layer over the footage, under the text |

## Style defaults

| style | grade | accent | cut_fx (settle, flash, chroma) | pulse | punch | grain |
|---|---|---|---|---|---|---|
| minimal | house | pink | 1.06, 0.35, 18 | 0.02 | 0.07 | 0 |
| teaser | teaser | red | 1.08, 0.75, 0 | 0.04 | 0 | 10 |
| hype | hype | red | 1.06, 0.55, 0 | 0.035 | 0 | 0 |
| worship | worship | gold | 1.03, 0, 0 | 0 | 0.04 | 0 |
| talking | house | pink | none | 0 | 0.06 | 0 |

## Extending

- **New caption style:** add a function `(img, cap, t, accent)` to `text.py` and register it in `STYLES`.
- **New effect:** add it to `fx.py` and handle its `type` in `Timeline.frame()` (choose under-text or over-text).
- **New segment type:** handle it in `Timeline.base_frame()`.
- **Performance:** about 1–2 min per 20s reel on a laptop CPU. Use `preview` for iteration and render once. The cache makes re-renders faster.
