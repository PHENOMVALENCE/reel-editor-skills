---
name: reel-delivery
description: Final QA and delivery for reels. Preview stills, ffprobe checks, final contact sheet, loudness, safe zones, privacy check, platform versions (Reels, TikTok, Shorts, Stories, square) and the hand-off message.
---

# Reel delivery

## Before the full render
```bash
python -m reelkit preview timeline.json 0.5 2 3.5 6 8 10 12 15 18 21 23
```
Open `*_preview.jpg` and check:
- text fit and safe zones
- overlaps
- names or handles
- faces covered by captions
- frames that are too dark
- the hook frame

## After the render
```bash
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate,duration -of compact reel.mp4
python -m reelkit sheet reel.mp4 final_sheet.jpg --fps 2
ffmpeg -i reel.mp4 -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input Integrated|Input True"
```
Targets:
- 1080×1920
- 30fps
- both streams present
- integrated loudness about −14 LUFS (−13 to −16 is fine)
- true peak ≤ −1 dBTP

## Versions for other platforms
- **TikTok / Shorts:** the same file.
- **Stories:** ≤15s per part. Make a 15s cut by trimming the montage, keeping the hook and end card.
- **Square (1:1):** `ffmpeg -i reel.mp4 -vf "crop=1080:1080:0:420" -c:a copy square.mp4`. Check the captions sit inside 420–1500px.
- **Cover:** export the hero frame (`ffmpeg -ss T -i reel.mp4 -frames:v 1 cover.jpg`) and add the hook line in Archivo Black, centred. Profile grids crop the cover to 3:4.

## Hand-off message
One line on what it is, one on any trade-off (borrowed audio may be muted, so re-add it in the app with "Use audio"; low-res clips look softer), and one next step (a 15s cut, another hook option, a church version).

Spec: `docs/12-delivery.md`.
