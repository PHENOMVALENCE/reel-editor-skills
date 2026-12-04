# 12 · Delivery and platform specs

## Export settings (house standard)

```bash
-c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 \
-c:a aac -b:a 192k -ar 44100 -movflags +faststart
```

- 1080×1920 (9:16), 30fps (60fps only when the whole reel is 60fps).
- Audio at -14 LUFS integrated, true peak -1 dBTP: `loudnorm=I=-14:TP=-1:LRA=11`.
- Name files with letters, digits, spaces and `. _ -` only.

## Length

| Format | Length |
|---|---|
| Quick transition or trend | 3–15s |
| Standard reel (house default) | 20–30s |
| Story or sermon clip | 30–60s |
| Max Reels / Shorts | about 3 min |

As a pacing guide, about 8–15 cuts per 30 seconds, with captions synced to the beat or to pauses in the voiceover.

## Safe zones (1080×1920)

```
┌──────────────────────────┐  0
│   top ~150–270px: name,  │
│   follow, audio label    │
├──────────────────────────┤
│                          │ ← text and faces here
│      SAFE AREA           │   (~65px left margin,
│      ~900 × 1000–1400    │    ≥120px right margin for
│                          │    the like/comment/share stack)
├──────────────────────────┤
│ bottom ~250–380px:       │
│ caption, buttons         │
└──────────────────────────┘ 1920
```

One rule of thumb treats the area of roughly 1080×1420 pixels centred in the frame as safe. Another puts it more tightly at about 895×980, starting 270px from the top and 65px from the left. In practice:

- **Captions**: 0.70–0.80H is fine for the house stack, but check the bottom line stays above about 1600px.
- **POV hook**: 0.11–0.15H, centred.
- Keep at least 100–120px clear on the **right edge**, where the action buttons sit.
- Check on a phone, not just in an editor preview.

## Thumbnail / cover

- Pick the strongest frame (usually the hero shot) and add the hook line in Archivo Black, centred.
- Profile grids crop the cover to 3:4 (and some placements to 1:1), so keep the title in the middle.

## Captions and accessibility

- Burned-in house captions are the default (style plus reliability). Native auto-captions can be layered on for accessibility.
- Use colour plus weight for emphasis, never colour alone.

## Before you deliver

- [ ] ffprobe: duration as expected, both video and audio streams, 1080×1920, 30fps.
- [ ] Contact sheet of the final file reviewed.
- [ ] First 3s: does it hook with the sound off?
- [ ] No names, handles or watermarks visible (unless allowed).
- [ ] Loudness about -14 LUFS, no clipping.
- [ ] Borrowed audio? Tell the user to re-add it with "Use audio" if the platform mutes it.

## Handing over

Send the file with one line on what it is, one on any trade-off, and one next step (for example "want a 15s cut for Stories?").

## Versions for other platforms

- **TikTok / Shorts:** the same master. Shorts allows up to 60s for most uses.
- **Stories:** cut to at most 15s per segment or let it auto-split, with the hook in the first 15s.
- **Square feed (1:1):** reframe with `crop=1080:1080`, keeping the captions in the middle band.
- **Landscape (YouTube):** a blurred-background fit or a new reframe. Captions at 0.85H.
