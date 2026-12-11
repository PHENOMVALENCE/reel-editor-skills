# 04 · Clip adjustments

Get each clip ready before any styling: trim, speed, reframe, clean, stabilize, upscale and protect privacy.

## Trim and select

```bash
ffmpeg -ss 12.4 -t 3.2 -i in.mp4 -c:v libx264 -crf 16 out.mp4        # accurate trim (re-encode)
ffmpeg -ss 12 -i in.mp4 -t 3 -c copy out.mp4                          # fast trim (keyframe-accurate only)
```

- Cut **dead footage**: black openings, shaky phone-on-the-ground endings, blurry pans, someone blocking the lens.
- Cut **on motion**: start a shot a few frames into an action and leave before it finishes. That gives the viewer forward momentum.
- **Talking:** cut pauses and false starts, keep the best take of each sentence, and snap boundaries to silences (`silencedetect=n=-35dB:d=0.25`).

## Speed

| Effect | How |
|---|---|
| Constant speed-up | `setpts=PTS/2` (2x). Use 2.5–4x for "grind" footage like burpees and runs |
| Slow motion (60fps source) | `fps=60` then show at 0.5x, which stays smooth |
| Slow motion (30fps source) | 0.75x at most without interpolation, or `minterpolate=fps=60:mi_mode=mci` (slow, can warp) |
| **Speed ramp** | Fast then slow inside one cut (below) |
| Freeze frame | Hold one frame for ½–1 beat with a punch-in, then release |
| Reverse | `reverse` filter on short segments: a rewind effect before a replay |

### Speed ramp (fast → slow-mo)

Look up frames by source time so any speed curve works:

```python
def ramp(u):                       # u = 0..1 through the cut → 0..1 through the source range
    return 0.55 * u / 0.35 if u < 0.35 else 0.55 + 0.45 * (u - 0.35) / 0.65
src_time = src_a + (src_b - src_a) * ramp(u)
```

The first 35% of the cut covers 55% of the source (fast), and the rest plays in slow motion through the impact. Put the slow part on the strike, tackle or jump.

Other curves:
- **Slow → fast:** `u ** 2`, for a run-up.
- **Bullet time:** fast, then very slow, then fast: `u + 0.25*sin(2πu)/(2π)` inverted.

## Frame-rate handling

- Extract each source at **its native fps** (`fps=60` for 60fps clips) so slow motion has real frames.
- Output at 30fps. Fast-motion sources simply skip frames.
- Mixed 25, 30 and 60fps sources are fine with frame lookup by source time.

## Reframing to vertical 9:16

```bash
# Fill (crop the centre)
scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920
# Crop off-centre (subject on the left third of a landscape clip)
scale=-2:1920,crop=1080:1920:iw*0.25-540:0
# Blurred-background fit (keep the whole frame, for wide shots you mustn't crop)
split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2
```

- **Follow the subject:** animate the crop x over time, keyframing it on a contact sheet or tracking the subject with OpenCV.
- Keep the subject's eyes about one third down from the top. Leave room at the bottom for captions.

**Virtual angles and multicam from one clip:** see `docs/17-angles-and-reframing.md` (the segment's `camera` field: shot sizes, low/high/Dutch angles, dolly/track/orbit/crane moves, face tracking).

## Upscaling low-resolution phone footage

- `scale=1080:1920:flags=lanczos` then `unsharp=5:5:0.6`. Use `unsharp=5:5:0.8` for 480p sources.
- Don't over-sharpen night footage; it amplifies noise. Denoise first: `hqdn3d=2:1:3:3`.
- Upscaled footage looks softer next to native 1080p. Put the soft clips in fast cuts and strobes, not long holds.

## Stabilization

```bash
ffmpeg -i in.mp4 -vf vidstabdetect=shakiness=6:result=t.trf -f null -
ffmpeg -i in.mp4 -vf vidstabtransform=input=t.trf:smoothing=20:zoom=5,unsharp=5:5:0.6 out.mp4
```

Or cheaply: crop in 6–8% so small shakes stay in frame. Shaky "phone-in-hand" footage is fine in fast cuts and reads as energy.

## Photos as clips (Ken Burns)

```bash
-loop 1 -i photo.jpg -vf "scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,\
zoompan=z='1+0.003*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30"
```

- **Push-in** (`1+0.003*on`) for tension. **Pull-out** (`1.2-0.003*on`) for a reveal or ending.
- Upscale to 2x first (2160x3840) so the zoom doesn't look soft or shimmer.
- 2–3.5s per photo. A pan can follow the subject: `x='iw/2-(iw/zoom/2)+on*2'`.

## Privacy and cleanup

- **Blur burned-in handles and names:** a Gaussian blur over the region on the affected frames only.
  ```python
  box = (0, int(H*0.03), W, int(H*0.23))
  im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(40)), box)
  ```
  ffmpeg version: `[0]crop=1080:380:0:60,boxblur=20[b];[0][b]overlay=0:60:enable='between(t,13.25,17.3)'`
- **Names on clothing:** avoid the shot, crop it out, or blur it with a tracked region.
- **Strangers' faces** in personal reels: fine as background. Blur clear close-ups of minors unless they have permission.
- **Watermarks from other apps:** crop them out or cover them. Never pass off another creator's clip as your own.

## Clip order heuristics

- Alternate **wide and close**, and **left-moving and right-moving** shots, to keep the eye active.
- **Match cuts:** cut from a motion in one clip to a similar motion in the next (a kick into a kick, a turn into a turn).
- Put the **best clip last** in each chapter. Energy should build within chapters, not just across the reel.
- Never place two near-identical shots back to back unless it's a deliberate repeat-beat effect.
