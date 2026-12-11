# 11 · Styles by content type

Pick one style per reel. Each style is a bundle of hook, captions, transitions, effects, grade and pacing. Matching templates are in `templates/`.

## Minimal Pro (default for solo, sport and motivation)

*Reference: the "text animation" reel and Teaser v6.*

| | |
|---|---|
| Hook | POV text at the top over the best action shot, 2.4s, whip out with a tinted flash |
| Spine | One continuous slow-motion hero shot (60fps at 0.75x) under the voiceover, darkened to 82% |
| Captions | Hierarchy: small Montserrat connector words plus an Archivo Black hero word plus a pink Lora italic accent, blur-in, left-aligned stack |
| Payoff | Cut to black: "not a" / "**Chance.**" in pink, on the music drop |
| Montage | Hard cuts on the beat, zoom settle, chroma + flash (0.35) on each cut, speed ramps; chapter captions ("early **Mornings.**") |
| Build | Strobe ½ → ¼ beats, alternating B&W, "are you **Ready?**" |
| End | Black, "see you" / "*soon.*" blurring in |
| Grade | House grade, no grain |
| Accent | Pink #FF2E6E |

## Teaser / anticipation

*Reference: Teaser v5.*

| | |
|---|---|
| Hook | Black screen with 4–5-frame footage glimpses on voiceover words, speeding up |
| Captions | Hype karaoke or blur-in, centred during glimpses |
| Effects | Grain everywhere, strong flashes (0.85), glitch on hard words |
| Montage | Shorter: 6–8 cuts, then darken into a longer strobe |
| End | "SOON." flickering on, with one last flash glimpse |
| Grade | Darker, desaturated in the glimpses |

## Hype / highlights

*Reference: v3–v4.*

| | |
|---|---|
| Hook | Flash-cut opener: 8 × 0.25s cuts with huge beat words (WHERE · WILL · YOU · BE) |
| Captions | Anton uppercase karaoke, live word on a tilted red box |
| Overlays | Optional docu kit: corner brackets, chapter tags "01 / DAWN", red progress bar |
| Effects | Beat pulse 4%, shake on impacts, flash cuts 0.55 |
| Hero | Slow-motion walk-in with a big see-through word drifting behind (alpha 0.18) |
| End | Letter-by-letter title with an underline |
| Accent | Red #E82C38 |

## Church: Warm Worship

| | |
|---|---|
| Hook | The peak moment first (hands raised, choir climax, a powerful sermon line), or a POV line ("POV: Sunday hit different") |
| Pacing | Slower: cuts every 2–4 beats, holds of up to 3s |
| Transitions | Cross-dissolves, dips to black, light leaks. Gentle white flashes only on musical swells |
| Captions | Scripture or sermon lines in the Minimal Pro hierarchy, with a serif italic accent on the key word (*grace*, *faith*, *home*) and the reference below in small gold type |
| Effects | Bloom on stage lights, slow push, light leaks. **No** glitch, strobe or heavy shake |
| Grade | Warm Worship (golden, soft contrast) |
| Accent | Gold #E9B44C or white |
| Structure | Welcome / arrival → worship → word (sermon line) → community (fellowship, smiles) → sending ("see you Sunday") |
| Audio | Church-owned or licensed recordings, or an instrumental bed. Sermon audio cleaned and with music ducked |
| Sensitivities | Respect: no mocking edits, no meme sounds over prayer, get consent for close-ups of people (especially children), use public-domain scripture translations |

### Church formats

- **Sunday recap (20–35s):** the structure above.
- **Sermon clip (30–60s):** pick the most quotable 30–60s (claude-shorts scoring), word-timed captions, punch-ins on key words, B-roll from the service, a title card with the sermon name.
- **Event promo / hype:** Hype style with a gold accent, dates and a call to action.
- **Testimony:** Talking Head Pro, warm grade, soft music, lower third (if allowed).
- **Worship moment:** one long take, minimal cuts, scripture or lyric captions (owned songs only), bloom.

## Talking Head Pro (someone talking to camera)

| | |
|---|---|
| Edit | Cut pauses and false starts, keep the best takes (ghost-editor or silencedetect) |
| Cuts | Virtual multicam: alternate `camera.shot` medium / close-up / medium close-up on sentence breaks, punching to close-up on the key line (docs/17 §4) |
| Captions | Word-timed Minimal Pro hierarchy, punch-in on keywords |
| B-roll | Every 3–5s, matched to the words being said |
| Hook | Open mid-sentence on the strongest line |
| Audio | Voice clean-up, -14 LUFS, music ducked 15–18 dB |

## Day-in-the-life / vlog

| | |
|---|---|
| Pacing | 1–2 beats per clip, many textures |
| Captions | Small time stamps ("06:33"), short labels |
| Transitions | Hard cuts, a few whip pans, match cuts between activities |
| Effects | Speed-ups for routine, slow motion for moments |

## Series / lookbook ("N looks")

*Reference: the 24-lighting-setups reel.*

| | |
|---|---|
| Source | One locked-off take of the subject talking or gesturing |
| Structure | A new look on every beat (about 0.86s), hard cuts, 12–24 looks → outro with big centred words → dark end card |
| Labels | `series_label`: small "01 / 24" over a large uppercase letter-spaced title, top-left |
| Variables | Lighting (`light` looks), outfits, locations, grades, times of day |
| Build | `python -m reelkit series clip.mp4 --out series.json --audio song.mp3` (see docs/16) |

## Angles / numbered list

*Reference: the 20-cinematic-camera-angles reel.*

| | |
|---|---|
| Source | Real multi-angle clips and/or one clip re-framed (`camera`) |
| Overlays | `angle_label` + `checklist` (progress) + optional `cam_hud`, about 1.2s per item |
| End | `cta` comment-keyword card ("COMMENT **ANGLES**") |
| Build | `python -m reelkit angles clip.mp4 --out angles.json` (docs/17) |

## Quote over dark overlay

| | |
|---|---|
| Look | Footage under a black overlay (alpha 0.5–0.7, so it's still visible "from afar"), a centred quote in Inter Bold (the IG/TikTok classic font), white with a soft shadow |
| Motion | Lines blur in one after another (0.7s, staggered 0.14s), slow 1.00 → 1.06 push, soft dissolve between clips |
| Audio | Usually added in-app |
| Template | `templates/quote-overlay.json` |

## Choosing a style quickly

```
Is there a voiceover message?            → Minimal Pro
Is the goal "something is coming"?       → Teaser
Is it sports or action highlights?       → Hype (or Minimal Pro if a classy look is asked for)
Is it church or worship?                 → Warm Worship
Is someone talking to camera?            → Talking Head Pro
Is it daily life or a routine?           → Day-in-the-life
One take, showing many versions of it?   → Series / lookbook
A quote or message to read?              → Quote over dark overlay
```
