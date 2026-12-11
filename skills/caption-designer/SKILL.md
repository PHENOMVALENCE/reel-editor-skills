---
name: caption-designer
description: Design and time motion captions for reels. Minimal-pro hierarchy (small connector words, one hero word, pink serif-italic accent, blur-in, punch-in), hype karaoke, POV hooks, big beat words, stacked statements, scripture cards and end cards.
---

# Caption designer

Captions carry the reel for viewers who watch with the sound off. Design them with intent. Full spec: `docs/06-captions-and-typography.md`.

## Choose the style
| Style | Caption type | Look |
|---|---|---|
| Minimal Pro (default) | `minimal` | small Montserrat connector words + huge Archivo Black hero + pink Lora italic accent; left stack at 0.72H; blur-in |
| Hype | `karaoke` | Anton uppercase, words pop into fixed slots, live word on a tilted accent box |
| Hook | `pov` | 2 lines of Montserrat SemiBold at the top over a gradient |
| Beat words | `bigword` | one huge word per beat (WHERE · WILL · YOU · BE), the last one in the accent colour |
| Statement card | `stack` | Anton lines building word by word on black, the last line in the accent colour |
| Church | `scripture` | serif italic lines fading up, plus a gold letter-spaced reference |
| Quote | `quote` | centred Inter Bold block, lines blur in; also big one- or two-word outro captions |
| Series | `series_label` | "01 / 24" + uppercase tracked title, top-left, changes on the cut |
| End | `endcard` | `pair` (see you / *soon.*), `flicker` (SOON.), `letters` (title + underline) |

## Writing phrases (minimal)
- **2–6 words a phrase. One hero word.** The hero is the word that carries the meaning or feeling.
- Word styles: `s` small, `h` hero white, `hp` hero in the accent colour (hard or impact words: *Stuck. Chance. Ready? Off.*), `a` serif italic accent (soft or emotional words: *target, place, nights, soon, grace*).
- A full stop on the hero word adds finality ("Coming."). Small words are lowercase.
- At most 3 lines.

```json
{"style":"minimal","start":3.6,"end":5.1,
 "lines":[[["where","s",3.6],["you","s",3.9],["don't","s",4.0],["wanna","s",4.4],["get","s",4.6]],
          [["stuck","a",4.8]]]}
```

## Timing
- **Speech:** each word appears at its spoken time (Whisper word timestamps, or read off a sheet). The phrase ends when the next phrase starts.
- **Music:** small words on half-beats from the section start, and the hero on a full beat (`"b:k"`).
- **Readability:** a phrase needs about 0.9s on screen for 3 words. Shorten the words before you speed them up.
- Hero words automatically trigger a **punch-in** (zoom +7% that decays). That's on by default in the minimal style.

## Placement
- Default `y: 0.72`. Use `0.84` if the clip has burned-in text low down, `0.5` with `center: true` on black cards or strobes.
- Keep text inside the safe zone (about 0.11–0.80H, at least 120px from the right edge). Never cover the face or ball at the key moment.
- Hero words auto-fit to W−170 so they never run off the edge.

## Hype karaoke example
```json
{"style":"karaoke","start":"b:8","end":"b:16","words":[["THEN","b:8.2"],["THE","b:8.7"],["LIGHTS","b:9.2"],["COME","b:9.7"],["ON","b:10.2"]],"red":["ON"]}
```

## Church scripture example
```json
{"style":"scripture","start":"b:12","end":"b:18","text":["“For God so loved","the world”"],"ref":"John 3:16","y":0.62}
```
Use public-domain translations (KJV, WEB) or the church's own. Never caption copyrighted lyrics.
