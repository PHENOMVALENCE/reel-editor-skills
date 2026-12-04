# 01 · Workflow: raw clips → finished reel

This is the default process for any job. The other docs go into each step in depth.

```
SURVEY → SELECT → AUDIO → STYLE → TIMELINE → CAPTIONS → FX PASS → STILLS CHECK → RENDER → VERIFY → DELIVER
```

## 1. Survey: look at everything before cutting anything

Probe each file:

```bash
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate \
  -of compact clip.mp4
```

Make a contact sheet with timestamps. This is the fastest way to "watch" a clip:

```bash
ffmpeg -i clip.mp4 -vf "fps=2,scale=130:-1,drawtext=fontfile=Inter-Bold.otf:text='%{pts\:flt}':fontsize=15:fontcolor=yellow:x=3:y=3,tile=11x4" \
  -frames:v 1 sheet.jpg
```

- For long clips, use `fps=1` or `fps=0.5`.
- For a fast action moment you need to time exactly, use `fps=10` on a short window (`-ss 12 -t 3`).

Write down for each clip:

| Check | Why it matters |
|---|---|
| **fps** (30, 60, 120) | 60fps or more means smooth slow motion (0.5x looks clean) |
| **Resolution and orientation** | 480p needs an upscale and sharpening; landscape needs reframing |
| **Audio**: voice, music, ambience or silent | Decides the soundtrack plan |
| **Burned-in text**: handles, timers, captions, watermarks | Blur them, crop them out, or avoid that range |
| **Dead footage**: black starts, shaky phone-on-the-ground endings, motion blur | Cut it |
| **Exposure**: night shots and blown highlights | Decides the grade |

## 2. Select: rank the moments

Tag every usable moment with one role:

- **HERO**: the single best-looking shot. Often low angle, 60fps or cinematic. It gets the slow motion and the longest hold.
- **IMPACT**: a strike, tackle, jump, hands raised, a laugh. These land on beats and drops.
- **ESTABLISHING**: wide shots, venue, lights, skyline. Use them for openings and breathers.
- **TEXTURE**: close-ups, details, feet, ball, hands. Use them for fast fills in montages and strobes.
- **STORY**: someone talking or a voiceover line that carries meaning. These drive the structure.

Rule: **use the clips well.** Every clip the user supplies should appear at least once unless it's unusable. The best 10% of the footage should appear twice: once in the montage and once as a flash in the build or strobe.

## 3. Audio: decide the spine

In order of preference:

1. Audio or voiceover the user supplied (or a reference reel's audio, if they ask for it).
2. Music already in a clip.
3. A synthesized beat (see `03-audio.md`).

Then compute the **beat grid** (B0, BP). Everything snaps to it.

## 4. Style: pick by content type

See `11-styles-by-content.md`. The defaults are:

- **Solo, sport or motivation** → Minimal Pro.
- **"Something's coming"** → Teaser.
- **Highlights** → Hype.
- **Church** → Warm Worship.
- **Someone talking to camera** → Talking Head Pro.

## 5. Timeline: write it as data, on the beat grid

```
HOOK (1–3 s) → SETUP / VO → PAYOFF (on the drop) → MONTAGE → BUILD → END CARD
```

The cut list is a set of tuples `(start, end, source, src_a, src_b, curve)`. Starts and ends are `B0 + k*BP` values.

## 6. Captions

Use short phrases with **one hero word** each, timed word by word to speech, or to half-beats when there's no speech. See `06-captions-and-typography.md`.

## 7. FX pass

Add these on top, sparingly:

- punch-ins on hero words
- beat pulse
- a flash or chroma on cuts
- shake on impacts
- a strobe in the build

Each effect should mark a moment. Effects that run all the time stop being noticed.

## 8. Stills check: never skip this

Render 8–12 key frames as stills (hook, first caption, the drop, mid-montage, the build, the end card) and tile them:

```bash
ffmpeg -pattern_type glob -i 'prev_*.png' -vf tile=6x2 -frames:v 1 check.jpg
```

Check for:

- text running off the edge
- words overlapping
- burned-in names or handles left visible
- captions covering faces
- baselines that don't line up
- frames that are too dark

## 9. Render

Render frame by frame in Python/PIL, piping RGB24 into ffmpeg with the audio muxed in. See `14-pipeline-architecture.md`.

## 10. Verify

- Run ffprobe on the output and check the duration and that both streams exist.
- Pull a contact sheet of the final file.
- Check loudness (about -14 LUFS integrated).
- Watch the first 3 seconds again: does it hook?

## 11. Deliver

Send the file with one line on what it is and one on any trade-off (for example, borrowed audio may get muted).
