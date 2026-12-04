# 07 · Animation and easing

Motion looks professional when it starts fast and settles gently. Linear motion looks cheap, so nothing should move linearly unless it's a deliberately constant drift.

## Easing functions

```python
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out_cubic(x):  x = clamp(x); return 1 - (1 - x) ** 3      # default for things arriving
def ease_in_cubic(x):   x = clamp(x); return x ** 3                 # things leaving or accelerating
def ease_in_out(x):     x = clamp(x); return 3 * x**2 - 2 * x**3    # camera moves
def ease_out_back(x, s=1.70158):                                     # overshoot then settle
    x = clamp(x) - 1; return 1 + (s + 1) * x**3 + s * x**2
def decay(dt, rate):    return math.exp(-rate * max(0, dt))          # punch, pulse, shake fall-off
def spring(dt, freq=40, damp=6): return math.exp(-damp * dt) * math.sin(freq * dt)   # wobble
```

| Use | Easing | Duration |
|---|---|---|
| Caption word in | ease-out cubic | 0.25s |
| Hero word scale settle | ease-out cubic | 0.30s |
| Pop-in (hype) | `1 + 0.35*(1-k)**3` with k linear over 0.15s | 0.15s |
| Shot zoom settle on a cut | ease-out cubic, 1.06 → 1.0 | 0.20–0.25s |
| Punch-in on a hero word | `1 + 0.07*decay(dt, 5)` | about 0.6s tail |
| Beat pulse | `1 + 0.03*decay(dt, 10)` | about 0.3s |
| Whip out | ease-in cubic | 0.30s |
| Object flight (axe) | ease-in with an arc `-500*sin(πk)` | about 1.3s |
| Landing wobble | `9*decay(dt,6)*sin(40*dt)` degrees | about 0.5s |
| Underline grow | ease-out cubic from the centre | 0.4s |
| Letter stagger | ease-out, 0.03s apart, rising 60px | 0.3s each |
| Shake | random ±amp × (1 - dt/dur) | 0.25–0.35s |

## Animation principles applied to reels

1. **Anticipation:** a tiny pull back before a big move (scale 0.97 for 2 frames before a punch). A riser before the drop is anticipation in sound.
2. **Overshoot and settle:** pops go to 1.3x and settle to 1.0. Landings wobble and settle.
3. **Staggering:** never animate a group all at once. Stagger words and letters by 0.03–0.2s.
4. **Hierarchy in motion:** big words get bigger motion (scale and blur). Small words just fade and rise.
5. **One star per moment:** when a hero word punches in, nothing else should be moving heavily.
6. **Motion follows the beat:** start animations on the beat, or a frame before it (perception lag). Land impacts exactly on the beat.
7. **Exits are faster than entries:** about 0.15–0.18s out against 0.25s in.

## Camera moves (virtual camera on top of the footage)

Everything here is done with crop-and-resize on the composed frame:

```python
def zoom(im, z, cx=W/2, cy=H/2, dx=0, dy=0):
    cw, ch = W / z, H / z
    x0 = clamp(cx - cw/2 - dx, 0, W - cw); y0 = clamp(cy - ch/2 - dy, 0, H - ch)
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BICUBIC)
```

- **Slow push** under a voiceover: 1.00 → 1.04 over the phrase. It's tension you barely notice.
- **Push into a target:** zoom around a point of interest (cx, cy) from 1.0 to 1.25 with ease-out. Use it to "go into" something.
- **Shake:** dx, dy random, fading out. Use it on impacts and hard words.
- **Pulse:** a tiny zoom on every beat.
- **Stack the multipliers:** `z = pulse * punch * settle`.

## Keyframing pattern (data-driven)

Keep animation parameters as functions of time relative to an event:

```python
events = {"hero": [0.6, 1.5, 3.1], "beats": beats, "cuts": cut_starts}
def last(evts, t): past = [e for e in evts if e <= t]; return past[-1] if past else -99
punch = 1 + 0.07 * decay(t - last(events["hero"], t), 5)
pulse = 1 + 0.03 * decay(t - last(events["beats"], t), 10)
```

This way, changing the timing (or snapping it to a new beat grid) re-times every animation automatically.
