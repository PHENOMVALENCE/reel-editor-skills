---
name: lighting-looks
description: Apply or plan lighting looks for reels. 24 setups (spotlight, backlight, rim, Rembrandt, butterfly, moonlight, flashlight, screen, hard, soft, golden hour, blue hour, neon, projector, top, side, fluorescent, incandescent, uplight, low key, high key, filtered/blinds, noir, silhouette). Relit in post with reelkit or shot practically, plus the 'N looks' series reel format with numbered labels.
---

# Lighting looks

Full reference: `docs/16-lighting.md`. Engine: `engine/reelkit/light.py`.

## See every look on the user's footage first
```bash
python -m reelkit lookbook clip.mp4 looks.jpg --at 2.0 --center 0.5 0.3
```
`--center` is the face position (0–1, x then y). Read it off a contact sheet. Open `looks.jpg` and pick the looks that suit the mood (mood table in docs/16 §3).

## Relight a segment
```json
{"type":"clip","src":"clips/a.mp4","in":3,"out":5,"light":{"look":"rembrandt","strength":0.9,"center":[0.5,0.3]}}
```
- `strength` 0–1 blends with the original. Use 0.5–0.7 for subtle mood and 1.0 for the full look.
- Dark night footage is lifted automatically before the look (`"auto": false` turns this off).
- Keys: `spotlight backlight rim rembrandt butterfly moonlight flashlight screen hard soft golden bluehour neon projector top side fluorescent incandescent uplight lowkey highkey filtered noir silhouette`.

## Build an "N looks" series reel (the 24-lighting format)
```bash
python -m reelkit series clip.mp4 --out series.json --center 0.5 0.3 --audio song.mp3   # or --per 0.86
python -m reelkit preview series.json 0.4 1.3 2.2 3.0 5.0
python -m reelkit render series.json --out series.mp4
```
- **Best source:** a locked-off camera, one continuous take, the subject roughly still and talking or gesturing. Phone footage is fine.
- **Labels:** `series_label` captions ("01 / 24" + an uppercase tracked title, top-left, cut on the beat). Rename titles in the JSON (for example in Spanish: LUZ DURA, LUZ SUAVE, CENITAL, LATERAL, ASCENDENTE, FILTRADA, SILUETA).
- **Outro:** `--outro 6`, then add big centred captions (`quote` style, size about 92, y 0.56, one or two lowercase words each).
- **End card:** dark overlay with "see you *soon.*" by default. Use `--no-end` to drop it. Never put a handle on it if names must be hidden.
- **Same format, other variables:** outfits, locations, grades or times of day. Swap the `light` field for different clips and keep the labels.

## Practical shooting advice
When the user will film, give the matching "Shoot it" line from docs/16 (cheap kit: lamp, phone torch, window, sheet, cellophane gels, blinds). Real light beats post for rim, silhouette and Rembrandt close-ups.

## Taste
- In normal reels, use **one** look per section to set the mood (golden for hope, noir for a struggle, backlight for worship). Don't change looks on every cut unless it's a series reel.
- Keep skin tones believable for church and testimony content (soft, golden, butterfly, high key).
- Check stills before rendering: a look centred in the wrong place (flashlight, spotlight) is the most common mistake.
