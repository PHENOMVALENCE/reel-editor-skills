# 09 · Effects catalogue

Each effect should mark a moment. Use one or two signature effects per reel, plus the always-on basics (zoom settle and beat pulse).

## Camera and motion

| Effect | Recipe | When |
|---|---|---|
| **Punch-in** | zoom × `1 + 0.07·e^(-5·dt)` from the hero-word time | Every hero caption word |
| **Beat pulse** | zoom × `1 + 0.02–0.04·e^(-10·dt)` from the last beat | Montages |
| **Camera shake** | Random dx, dy of ±amp × (1 − dt/dur). Amp 14–34px, 0.25–0.35s | Impact words, hits, "STUCK", payoff line |
| **Slow push** | Zoom 1.00 → 1.04 over a phrase or shot | Voiceover spine shot, stacked text cards |
| **Zoom settle** | 1.06–1.08 → 1.0 over 0.2s on each cut | All montage cuts |
| **Ken Burns** | Push-in or pull-out on photos, 0.003–0.004 per frame | Photos |
| **Speed ramp** | Fast for 35%, then slow motion through the impact | Strikes, tackles, jumps |
| **Freeze frame** | Hold one frame for ½–1 beat plus punch-in, optional B&W and an outline glow | Introducing a person, a key moment |
| **Rewind** | Reverse 0.5–1s at 2x with a VHS-style chroma | "Wait, watch that again" |
| **Velocity edit** | Rapid speed oscillation (2x ↔ 0.3x) synced to beats | Dance, skills, hype |

## Light and colour

| Effect | Recipe | When |
|---|---|---|
| **White flash** | Alpha overlay, 2–3 frames | Cuts, hits |
| **Tinted flash** | Pink-white (255,200,220) or gold-white | Whip transitions |
| **Strobe** | Flashes on every ½ or ¼ beat, alternating B&W | Builds |
| **Light leak** | Screen-blend a moving blurred warm blob | Church, warm, nostalgic |
| **Bloom / glow** | Screen-blend a blurred copy at 0.35 | Stage lights, worship, night |
| **Flicker** | Brightness jitter 0.85–1.1 for 3–6 frames, or text on/off gaps | End cards, a faulty-light look |
| **B&W hit** | One beat in grayscale, then colour returns | Contrast moment |
| **Colour pop** | Desaturate everything except the accent hue | Stylised hero moment |
| **Darken / vignette ramp** | Black overlay growing before a build | Tension |
| **Dim under text** | Footage at 80% brightness while captions are on | Always, under captions |

## Relighting (post)

24 lighting looks applied per segment with `light: {look}`, from spotlight and Rembrandt to neon, noir and silhouette. See `docs/16-lighting.md`.

## Texture

| Effect | Recipe | When |
|---|---|---|
| **Film grain** | ±8–14 per 4×4 block of noise, regenerated each frame | Teaser, dark, film looks |
| **Chromatic aberration** | Red and blue channel offset of ±6–22px | Glitch cuts, hard words |
| **RGB-split glitch slice** | Roll horizontal bands of the red channel by random amounts for 3–5 frames | Glitch moments |
| **VHS** | Chroma offset plus scanlines (every 3rd row at 0.85) plus slight blur plus timestamp text | Retro, "last year" flashbacks |
| **Blur reveal** | Gaussian 20 → 0 over 0.4s on a shot | Openings, soft starts |
| **Motion blur** | Average the last 2–3 frames on fast pans | Smoothing speed-ups |

## Overlays

| Effect | Recipe | When |
|---|---|---|
| **Corner brackets** | 4 white L-shapes (70px, 5px), inset 54px, animating in from +30px | Docu style |
| **Chapter tag** | Accent bar wipes in, then text revealed by a widening crop: "01 / THE WORK" | Docu or hype |
| **Progress bar** | Accent line along the bottom, width = progress | Docu style, tutorials |
| **REC / timecode** | Red dot plus "REC 00:07" in a monospace font | Vlog style |
| **See-through big word** | 400px word at alpha 0.18, drifting 120px/s | Hero shots |
| **Gradient top** | Black alpha 150 fading to 0 over 400px | Under POV text |

## Recipes (Python/PIL, from `engine/reelkit/fx.py`)

```python
def flash(img, a, color=(255,255,255)):
    img.alpha_composite(Image.new("RGBA", img.size, color + (int(255*clamp(a)),)))

def chroma(img, px):
    arr = np.array(img.convert("RGB"))
    arr[..., 0] = np.roll(arr[..., 0], int(px), axis=1)
    arr[..., 2] = np.roll(arr[..., 2], -int(px), axis=1)
    return Image.fromarray(arr)

def grain(img, amt=12):
    n = rng.integers(-amt, amt, (H//4, W//4), dtype=np.int16)
    n = np.kron(n, np.ones((4, 4), dtype=np.int16))[..., None]
    return Image.fromarray(np.clip(np.array(img.convert("RGB")).astype(np.int16) + n, 0, 255).astype(np.uint8))

def light_leak(img, t, color=(255,170,60), strength=0.45):
    leak = Image.new("RGB", img.size, (0,0,0)); d = ImageDraw.Draw(leak)
    x = -400 + 1800 * t; d.ellipse((x-500, 200, x+500, 1400), fill=color)
    leak = leak.filter(ImageFilter.GaussianBlur(220))
    return Image.blend(img.convert("RGB"), ImageChops.screen(img.convert("RGB"), leak), strength)
```

## Effect budgets by style

| Style | Always on | Signature | Avoid |
|---|---|---|---|
| Minimal Pro | Zoom settle, punch-in, dim under text | Whip hook, chroma + flash (0.35) cuts, strobe build | Grain, brackets, heavy shake |
| Teaser | Grain, dark grade | Glimpses, strong flashes, flicker end card | Bright colours, long holds |
| Hype | Beat pulse, flash cuts | Shake, karaoke pops, strobe, big words | Dissolves |
| Church | Warm grade, slow push | Light leaks, bloom, dissolves | Glitch, strobe, shake |
| Talking head | Punch-ins on keywords, zoom cuts between takes | Captions, B-roll | Constant movement |

It's better to use a few effects well than many effects at once. One motion effect, captions, a clean grade or a speed ramp is often enough, because layering too many effects makes a reel look cluttered.
