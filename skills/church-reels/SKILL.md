---
name: church-reels
description: Edit church content into reels. Sunday recaps, worship moments, sermon clips from long services, event promos and testimonies, in the Warm Worship style with scripture cards, gentle transitions, licensed audio and respect for people's privacy.
---

# Church reels

Template: `templates/church-sunday-recap.json` (`style: "worship"`, gold accent). Style spec: `docs/11-styles-by-content.md`.

## Formats
| Format | Length | Structure |
|---|---|---|
| **Sunday recap** | 20–35s | peak-moment hook → arrival/welcome → worship → word (sermon line or scripture card) → community → "see you *Sunday.*" |
| **Sermon clip** | 30–60s | open on the most quotable line → word-timed captions + punch-ins → B-roll every 4–6s → title card |
| **Worship moment** | 15–30s | one long take, minimal cuts, bloom on the lights, a scripture line |
| **Event promo** | 15–25s | hype style with the gold accent: date, place, call to action |
| **Testimony** | 30–60s | talking head, warm grade, soft music bed, one key line as the hook |

## From a long service (sermon or livestream)
1. Always edit from the **original recording**, not a re-downloaded YouTube or Facebook copy.
2. Find moments with `claude-shorts` if installed (segment scoring), or transcribe:
   `python -m reelkit transcribe service.mp4 --json words.json`. Search the words for strong, quotable sentences of 15–45s and snap to silences.
3. Cut the clip: `ffmpeg -ss START -t LEN -i service.mp4 -c:v libx264 -crf 16 sermon_clip.mp4`.
4. Re-run transcribe on the clip with `--captions` and build from `templates/talking-head-sermon-clip.json`.

## Look and feel
- **Grade:** `worship` (golden, soft contrast) plus `bloom` on stage lights.
- **Transitions:** `dissolve`, `light_leak` (gold), dips to black. Gentle flashes only on musical swells. **No glitch, strobe or heavy shake.**
- **Pacing:** cuts every 2–4 beats. Holds of up to 3s are fine.
- **Captions:** the minimal hierarchy with serif-italic accent words (*grace, faith, home, belong*). `scripture` cards for verses, with a gold reference.

## Audio
- Worship songs are usually copyrighted. Use the church's own recordings only if the church holds the rights or a streaming licence (for example CCLI). Otherwise use instrumental beds.
- Sermon audio: clean it up (`docs/03-audio.md`), music bed at volume 0.1–0.15, never cut mid-sentence.

## Respect and privacy
- Get consent for close-ups, especially of children. Wide crowd shots are fine.
- No meme sounds or comedic effects over prayer, altar calls or baptisms.
- Scripture: use public-domain translations (KJV, WEB) or the one the church uses. Quote verses accurately and always give the reference.
- Show the church's name or logo only if the user asks for it.
