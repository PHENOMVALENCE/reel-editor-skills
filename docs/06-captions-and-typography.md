# 06 · Captions and typography (motion captions)

Captions carry the message in a reel where most viewers watch with the sound off. In a professional edit, the type is designed rather than just placed on screen.

## Font kit

| Role | Font | Size (1080 wide) | Notes |
|---|---|---|---|
| **Hero word** | Archivo Black | 140–175px | Wide, heavy, modern. Auto-fit to W-170 |
| **Accent word** | Lora Bold Italic (variable, wght 700) | 160–180px | Serif italic for contrast and emotion |
| **Connector words** | Montserrat SemiBold (variable, wght 600) | 46–56px | Small, calm, stacked above the hero word |
| **POV / hook text** | Montserrat SemiBold | 46–52px | Centred at the top |
| **Hype captions** | Anton | 90–300px | Condensed impact font, uppercase |
| **Thin sign-off** | Inter ExtraLight | 44–48px | Letter-spaced: `V A L U E S` |
| **UI / tags** | Inter Bold | 34–40px | Chapter tags, labels |

All of these are free Google Fonts. Load variable fonts in PIL:

```python
f = ImageFont.truetype("Montserrat[wght].ttf", 50); f.set_variation_by_axes([600])
f = ImageFont.truetype("Lora-Italic-Variable.ttf", 175); f.set_variation_by_axes([700])
```

## Style 1: Minimal Pro hierarchy (the default)

```
you throw an          ← connector words: small, white, appear word by word
Axe                   ← hero word: huge white Archivo Black
```

```
it might get
Stuck.                ← hero in the accent colour (pink)
```

```
is in the
Same                  ← hero, white
place                 ← accent: pink serif italic
```

Rules:

- **One hero word per phrase.** Pick the word that carries the meaning or emotion.
- Make the accent the word with the **feeling** ("stuck", "target", "place", "soon"). Use the serif italic for soft or emotional words and the accent-coloured hero font for hard or impact words ("Stuck.", "Chance.", "Ready?").
- **Left-aligned stack**, x = 80px, vertically centred about 70–75% down the frame (about 84% if there's burned-in text lower down). Centre it only on black cards.
- At most 3 lines on screen. Phrases are 2–6 words.
- Punctuation is part of the style: a full stop on the hero word ("Off.", "Coming.") adds finality.
- Lowercase connector words, title-case or capitalised hero words, lowercase serif accents.

### Animation (blur-in reveal)

```python
k = ease_out_cubic((t - t_in) / 0.25)          # per word
blur_radius = 16 * (1 - k)
alpha = k
dy = 26 * (1 - k)                             # rises into place
scale = 1.12 - 0.12 * ease_out_cubic((t - t_in) / 0.3)   # hero and accent words only
```

**Exit:** for the last 0.18s of the phrase, all its words blur back up and fade out (`k *= clamp((end - t) / 0.18)`).

### Punch-in

When a hero or accent word lands, the footage zooms in:

```python
zoom *= 1 + 0.07 * exp(-5 * (t - t_hero))
```

It's subtle but you can feel it, and it makes the word land.

### Shadow, not a stroke

Use a soft drop shadow (black alpha 160, Gaussian blur 12, y+6), drawn on the word sprite and never on the full frame. No outlines and no boxes; that is what keeps it minimal.

### Baseline

Measure the line height from `"Hg"` rather than from each word's own bounding box. Otherwise short words like "a" float above the line.

## Style 2: Hype karaoke

- **Anton** uppercase, centred, about 92–130px, words land in **fixed slots** (the layout is computed from the full phrase so nothing shifts).
- Each word pops in: scale 1.3 → 1.0 and alpha 0 → 1 over 0.16s, rising 30px.
- The **live word** sits on a rounded accent box (radius 14, alpha 235, tilted -2°, padding 0.14×size) that grows from 60% to 100% width.
- Earlier words stay white. The key word stays in the accent colour after it's been spoken.

## Style 3: Stacked statement (black card)

```
IS IN THE
SAME PLACE
YOU WERE
LAST YEAR          ← accent colour
```

- Anton, 190px, left-aligned at x=110, lines 215px apart.
- Each line builds word by word with the voice. The whole stack slowly scales from 1.00 to 1.04.
- Optional: dim footage flashes behind it on each word (35% brightness, 0.1s).
- A shake on the last word (0.25s, 14px).

## Style 4: Big single word (beat words)

- One word fills the frame: Anton at 230–420px, auto-fit to 86% of the width.
- It pops in on each beat (scale 1.35 → 1.0 over 0.15s).
- Use it for flash-cut openers ("WHERE · WILL · YOU · BE") and builds ("ARE · YOU · READY?").
- A shake plus colour on the final word.

## Style 5: POV hook

- Montserrat SemiBold at 50px, white, centred, 2 lines, 72px line spacing, starting about 11% down the frame.
- Over a top gradient. Static: no animation, it should read instantly.

## Style 6: Lower third / name card (only when names are allowed)

- An accent bar grows (width 0 → 16px), then the name is revealed by a widening crop. The sub-line fades in 0.3s later.
- Optionally a huge see-through word drifting behind the subject (alpha 0.18, 120px/s).

## Style 7: Scripture card (church)

```
"For God so loved
 the world"                ← serif italic, white, 90–110px, centred
       John 3:16           ← Montserrat SemiBold 40px, gold, letter-spaced
```

- Words fade up gently (0.4s, blur 10 → 0). No pops, no shake.
- Hold long enough to read: about 0.4s per word plus 1s.
- Use a public-domain translation (KJV, WEB) or the one the church uses.

## Style 8: Quote block (centred)

`quote`: Inter Bold, white, soft shadow, centred about 50% down the frame, auto-wrapped to about 78–80% of the width (or explicit lines). Lines blur in one after another. Use it for quote reels over a dark overlay and for big one- or two-word outro captions (size about 92, y 0.56).

## Style 9: Series label

`series_label`: top-left at about 12% down the frame, a small "01 / 24" over a large uppercase title with +16% letter spacing (Inter Bold, white, soft shadow). It changes on the cut. Use it for "N looks / outfits / locations" series.

## Style 10: Numbered angle kit

`angle_label` (gold number box + condensed uppercase title + growing underline), `checklist` (2-column progress list), `cam_hud` (top-right CAM panel) and `cta` (comment-keyword card). Font: Bebas Neue if installed, otherwise Anton. See docs/17 §6.

## End cards

- **Flicker-on:** the text switches off in short gaps (0.45–0.52s, 0.60–0.64s, 0.80–0.83s) before settling. An underline grows from the centre (±260px).
- **Letter-by-letter:** each letter rises 60px and fades in, staggered 0.03s apart. The underline grows after the last letter, then the subline fades in.
- **Blur-in pair:** small "see you" plus the accent serif "*soon.*".

## Timing captions

- **With speech:** each word appears at its spoken time (from Whisper or burned-in caption timings). The phrase ends when the next one starts.
- **Without speech:** words on half-beats from the chapter start. The hero word lands on a full beat.
- Minimum on-screen time is about 0.9s for 3 words. If a phrase can't be read in time, shorten the words rather than speeding them up.
- **Readability test:** a phrase should be readable in the time it is on screen when you play it back without sound.

## Layout safety

- The hero word auto-fits so it never runs off the edge (`size *= (W-170) / text_width`).
- Keep captions out of the bottom 15–20% (platform UI) and away from the right edge (action buttons).
- **Never cover the face or the ball** in the key moment. Move the caption block to 0.5H or 0.84H for that cut.
- **Burned-in text in the clip** (timers, other captions): place yours where it won't collide, or blur theirs.
