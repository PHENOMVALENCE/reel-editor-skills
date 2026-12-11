# 16 · Lighting: 24 looks, shot for real or relit in post

Taken from a reference "24 lighting setups" reel: the same person on the same stool and set, relit 24 ways, with a new look every 0.86s on the beat. Each look has a numbered label ("01 / 24" over an uppercase title), then the reel ends on a talking section with big one-word captions and an end card.

This doc covers:
1. how to **shoot** each look with cheap gear
2. how reelkit **emulates** each look in post (`engine/reelkit/light.py`)
3. the **series format** ("N looks") and how to build it with one command

## 1. Light basics (what changes the look)

| Property | Options | Effect |
|---|---|---|
| **Direction** | front, 45° (Rembrandt), 90° (side/split), behind (back, rim), above (top), below (up) | Shapes the face and sets the mood. Lower and more sideways reads as more dramatic |
| **Quality** | hard (small or bare source, direct sun) or soft (big or diffused: softbox, cloudy window, bounce) | Hard = crisp shadows and contrast. Soft = flattering, calm |
| **Colour** | tungsten (warm, 3200K), daylight (5600K), fluorescent (green-cyan), RGB/neon gels | Emotion and time of day |
| **Ratio** | key vs fill. High key (≤2:1) or low key (8:1 and up) | Bright and open, or moody and dramatic |
| **Pattern** | blinds, window frames, gobos, projector, leaves | Texture and story ("filtered", noir) |

**Cheap kit:** one LED panel or desk lamp, a phone torch, a window, a white sheet (diffusion) or white card (bounce), coloured cellophane (gels), blinds or a cardboard cutout (gobo), and a projector if you have one.

## 2. The 24 looks

The `look` key is what you write in a timeline (`"light": {"look": "rembrandt"}`).

| # | Look (`key`) | Shoot it | Post emulation (reelkit) |
|---|---|---|---|
| 01 | **Spotlight** (`spotlight`) | One hard light high-front, narrow beam (snoot or cardboard tube). Room goes black | Elliptical pool on the subject (up to ×1.5), room down to 12%, warm contrast |
| 02 | **Backlight** (`backlight`) | Lamp behind the subject pointing at camera, plus haze. Face slightly under | Warm radial glow behind, screen blend, bloom, base −15% |
| 03 | **Rim light** (`rim`) | Light behind and to the side skimming edges. Face in shadow | Base −55%, edge glow from the subject's gradient magnitude, warm screen |
| 04 | **Rembrandt** (`rembrandt`) | Key at 45° side and above. A triangle of light on the far cheek | Diagonal gradient plus face pool, shadow side down to 18%, lit side ×1.45 |
| 05 | **Butterfly** (`butterfly`) | Key high and straight in front. Small shadow under the nose. Beauty look | Top-centre pool plus top-down gradient, lifted blacks |
| 06 | **Moonlight** (`moonlight`) | Dim, blue-gelled soft light from a window at night | Desaturate to 45%, blue-lifted low curve, soft side pool |
| 07 | **Flashlight** (`flashlight`) | Phone torch at the face. A small hard circle | Hard-edged circle (inner 70%) plus faint halo, rest at 8% |
| 08 | **Screen light** (`screen`) | Only a phone or laptop lights the face, cool, from low-front | Dark desaturated base plus cool blue pool on the face |
| 09 | **Hard light** (`hard`) | Direct sun or a bare bulb. Sharp window patch on the wall | Contrast up, base −30%, a window parallelogram with mullions added as light |
| 10 | **Soft light** (`soft`) | Big diffused source (softbox, cloudy window, bounce) | Contrast 0.85, lifted shadows, light bloom |
| 11 | **Golden hour** (`golden`) | Low warm sun from the side or back (or a lamp with an orange gel) | Warm curves, orange diagonal light, bloom |
| 12 | **Blue hour** (`bluehour`) | After sunset: ambient cyan with warm practicals | Cyan/teal curves plus a faint warm gradient |
| 13 | **Neon** (`neon`) | Two RGB lights: magenta one side, cyan the other | Desaturated dark base, magenta and cyan added light from opposite sides, plus haze |
| 14 | **Projector** (`projector`) | A projector or gobo throwing a bright disc on the wall behind | Bright cyan-white disc plus teal spill on the subject, base −40% |
| 15 | **Top light** (`top`) | Light straight overhead. Eyes in shadow | Top-down gradient plus head pool, ×1.5 lit, 12% floor |
| 16 | **Side light** (`side`) | Light at 90°. Split face | Hard horizontal split through the subject |
| 17 | **Fluorescent** (`fluorescent`) | Office tubes. Flat, green-cyan | Saturation 0.8, flat curve, slight green-cyan |
| 18 | **Incandescent** (`incandescent`) | Household bulbs (camera on daylight). Amber | Amber curves (blue ×0.55), soft vignette |
| 19 | **Uplight** (`uplight`) | Light from below. Eerie | Bottom-up gradient plus warm floor bounce |
| 20 | **Low key** (`lowkey`) | Mostly shadow, one controlled light | Crushed curve (gamma 1.35, contrast 1.35), subject pool |
| 21 | **High key** (`highkey`) | Light everywhere, bright background | Lift 0.18, gamma 0.75, contrast 0.8, bloom |
| 22 | **Filtered** (`filtered`) | Light through blinds or slats onto wall and subject | Base −38%, diagonal slat stripes added as light on the right side |
| 23 | **Noir** (`noir`) | Hard key plus blinds, mono or warm-tinted mono | B&W, contrast 1.45, warm tint, pool, blind stripes |
| 24 | **Silhouette** (`silhouette`) | Bright background, no light on the subject | Pixels darker than the median go black, the background becomes warm haze, bloom |

**Accuracy note:** post emulation has no depth or 3D information. It sells the *mood* of each light (direction, colour, contrast, pattern), but it can't recreate true shadows cast by the face. For hero content (rim, silhouette, Rembrandt on a close-up) shoot it practically. Use post looks for series, B-roll and mood changes.

**Placement:** most looks centre on the subject's face. Set `"center": [x, y]` (0–1) per segment, or `"subject"` once at the top of the timeline. Read the face position off a contact sheet.

**Dark footage** (night clips) is lifted automatically (gamma up to 0.6, aiming for a mean of about 92) before the look is applied. Set `"auto": false` to keep it as is. Added light scales down on bright frames so highlights don't blow out.

## 3. Choosing a look by mood

| Mood | Looks |
|---|---|
| Drama, intensity | rembrandt, side, lowkey, noir, top |
| Mystery, suspense | silhouette, moonlight, flashlight, screen, uplight |
| Warm, hopeful, faith | golden, incandescent, backlight, soft |
| Clean, commercial | highkey, soft, butterfly, fluorescent |
| Night-life, energy | neon, projector, bluehour |
| Story or texture | filtered, hard, noir |

**Church:** golden, backlight (stage haze), soft, highkey for joy, silhouette for worship-with-raised-hands moments. Avoid neon or uplight unless it's a youth or event promo.

## 4. The series format ("N looks")

How the reference reel is built:
- **Locked-off camera, one continuous performance** (the person keeps talking and moving). Only the light changes.
- **A new look every beat** (0.86s ≈ 70 BPM), with hard cuts. 24 looks take about 21s.
- **Label on every look, top-left at about 12% down the frame:** a small "01 / 24" (about 27px) over a large uppercase letter-spaced title (about 54px, tracking +16%), in a clean grotesk (Inter), white with a soft shadow. It changes on the cut with no animation.
- **Outro** (about 6s): normal light, one or two big lowercase words per caption, centred at about 56% down the frame ("los hice · quieres · todos los · 'LUZ' · la paso.").
- **End card:** footage darkened about 70% under a centred handle or logo. *Omit handles when names must be hidden.*

**Variations of the format:** 10 outfits, 12 locations, 8 lenses, 5 colour grades, 6 times of day, "every camera move", "24 transitions". The structure is the same: a constant subject, one variable per beat, numbered labels.

### One command
```bash
python -m reelkit lookbook clip.mp4 looks.jpg --at 2.0 --center 0.5 0.3     # see all 24 on one frame, pick
python -m reelkit series clip.mp4 --out series.json --center 0.5 0.3 \
       --audio song.mp3                       # cuts on the song's beat (or --per 0.86)
       [--looks spotlight rim rembrandt neon noir silhouette golden] [--outro 6]
python -m reelkit preview series.json 0.4 1.3 2.2 3.0
python -m reelkit render series.json --out lighting_series.mp4
```
Then edit `series.json` to rename titles (Spanish or English), add outro captions (`quote` style) or adjust `center` per segment if the subject moves.

### Using looks inside normal reels
Add `"light": {"look": "golden", "strength": 0.7}` to any `clip` segment. Ideas:
- Hook shot in `flashlight` or `spotlight` for focus.
- Strobe-build alternates between `noir` and `neon`.
- Payoff shot in `golden`.
- Church worship moment in `backlight` plus `bloom`.
