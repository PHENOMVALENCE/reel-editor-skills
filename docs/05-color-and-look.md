# 05 · Colour and look

Clips from different phones and lighting should look like one film. Grade everything the same way, then adjust per section.

## The base grade (house look)

```
eq=contrast=1.1:saturation=1.15:gamma=0.97,
colorbalance=rs=0.03:bs=-0.02,
vignette=PI/5
```

Apply it after scaling and add `unsharp=5:5:0.6` after a Lanczos upscale. What it does:

- contrast +10%
- saturation +15%
- slightly darker mids
- warm highlights and shadows nudged away from blue
- a soft vignette

## Looks by mood

| Look | Filter | Use for |
|---|---|---|
| **House / Minimal Pro** | base grade, then brightness 0.82 under captions | solo, motivation |
| **Teaser / Dark** | base grade, `eq=brightness=-0.05:saturation=0.7`, grain | anticipation |
| **Hype / Punchy** | `eq=contrast=1.18:saturation=1.3`, `vibrance=intensity=0.3` | highlights |
| **Warm Worship** | `eq=contrast=1.05:saturation=1.08`, `colorbalance=rs=0.05:gs=0.01:bs=-0.04:rh=0.04:bh=-0.03`, slight bloom | church |
| **Cinematic teal-orange** | `colorbalance=rs=-0.05:bs=0.08:rh=0.08:bh=-0.06`, `curves=preset=increase_contrast` | trailers |
| **B&W** | `hue=s=0` plus `eq=contrast=1.2` (or PIL `ImageOps.grayscale` then colorize from near-black to 235 grey) | strobe alternates, flash glimpses, flashbacks |
| **Faded film** | `curves=all='0/0.06 1/0.94'`, `eq=saturation=0.85`, grain | nostalgia, "last year" |

## Bloom / glow (worship, stage lights)

```python
glow = img.filter(ImageFilter.GaussianBlur(25))
img = Image.blend(img, ImageChops.screen(img, glow), 0.35)
```

## LUTs

If the user has a LUT (`.cube`): `lut3d=file=look.cube`. Apply it after exposure correction and before sharpening.

## Exposure fixes

- **Night football / five-a-side:** lift gamma (`eq=gamma=1.1`), denoise (`hqdn3d=2:1:3:3`) and keep contrast moderate.
- **Blown floodlights:** you can't recover them. Use the flare as style, or crop it out of the frame.
- **Backlit faces:** `curves=all='0/0 0.3/0.38 1/1'` lifts the shadows.

## Brightness under text

Darken footage to about 80% while captions are on screen (`ImageEnhance.Brightness(fr).enhance(0.82)`). It's more subtle than a gradient box and keeps the look clean.

For the POV hook at the top, add a top gradient (black alpha 150 fading to 0 over 400px).

## Accent colour system

Use **one accent per reel**, applied to:

- the accent caption word
- the payoff line ("Chance.", "Ready?")
- underlines and bars
- any progress bar

| Accent | Hex | When |
|---|---|---|
| Hot pink | `#FF2E6E` | minimal pro, modern |
| Red | `#E82C38` | sport, hype, intensity (matches red kit) |
| Warm gold | `#E9B44C` | church, celebration |
| White only | `#FFFFFF` | ultra-minimal or monochrome |

Pull the accent from the footage when you can (the team kit colour, a stage light colour). It makes the edit feel designed.

## Consistency checks

- Put the contact sheets of all graded clips next to each other. Do the skin tones and blacks match?
- Night and day clips in one reel: grade the day clips slightly darker and cooler, so the cut into night feels intentional, or make the change of light a story beat ("then the lights come on").
