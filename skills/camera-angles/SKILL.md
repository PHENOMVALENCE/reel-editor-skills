---
name: camera-angles
description: Use multiple camera angles and reframe single clips into new views. Shot sizes (wide to extreme close-up), angles (eye, low, high, worm, bird, Dutch), moves (dolly, track, tilt, crane, orbit, handheld, whip), face-tracked virtual multicam, real multi-angle editing rules, and the 'N camera angles' series with numbered titles, progress checklist, CAM panel and comment-keyword call to action.
---

# Camera angles and reframing

Full reference: `docs/17-angles-and-reframing.md`. Engine: `engine/reelkit/reframe.py`.

## 1. Locate the subject
```bash
python -m reelkit track clip.mp4 --out track.json     # face detection + full-body fallback, smoothed
```
- Good coverage (more than about 50%) means you can use `"subject": "track"`.
- Low coverage (backlit, silhouette, face turned away, fast action) means reading the face position off a contact sheet. Use a fixed `[x, y]`, or keyframes `[[t, x, y], ...]` in source seconds if the subject moves.

## 2. Reframe any clip segment
```json
"camera": {"shot": "closeup", "angle": "low", "move": "push_slow", "amount": 1.0, "subject": "track"}
```
- `shot`: wide, full, medium, medium_close, closeup, ecu.
- `angle`: eye, low, high, worm, bird, dutch, dutch_left. Optional `roll`, `keystone`, `offset: [dx, dy]`, `mirror`.
- `move`: static, dolly_in, dolly_out, push_slow, pull_slow, track_left, track_right, tilt_up, tilt_down, crane_up, crane_down, orbit_left, orbit_right, handheld, whip.
- **Resolution budget:** 4K gives about 2× clean, 1080p about 1.5×. Keep close-ups and extreme close-ups from low-res clips under 1s. Check stills.

## 3. Virtual multicam for talking clips (default for talking heads)
Alternate `medium` → `closeup` → `medium` → `medium_close` on sentence boundaries (from the transcript or silences). Jump at least two shot sizes per cut, punch to a close-up or extreme close-up on the key line, and go wide for the final line. That gives a static single-camera recording the energy of a multicam edit.

## 4. Real multi-angle footage
- Order: wide → medium → close, re-establishing when the energy or place changes.
- Follow the 180° and 30° rules, cut on action, match eyelines, use J/L-cuts, and cut into moves from moves.
- Use low angles for hero beats, high angles for struggle, and Dutch for chaos (docs/17 §5).

## 5. "N camera angles" series reel
```bash
python -m reelkit angles clip.mp4 --out angles.json --per 1.2 [--subject 0.5 0.35] [--pick ...] [--cta-keyword ANGLES]
python -m reelkit preview angles.json 0.5 1.7 2.9 4.1 && python -m reelkit render angles.json
```
- **Overlays** (`docs/06`, `docs/14`):
  - `angle_label`: gold number box, condensed title, underline
  - `checklist`: progress list
  - `cam_hud`: CAM panel with readout
  - `cta`: comment-keyword end card
- **Move the label** (`"y"`) if it covers the face.
- **Mix in real clips** for over-the-shoulder, POV and drone (those can't be faked).
- Reuse the kit for any numbered list reel ("5 drills", "7 moments") and for lead-magnet calls to action ("COMMENT SUNDAY").

## Taste
- Shot changes should mean something: closer for emotion, wider for context, low for strength.
- Don't stack effects: a reframe plus a hero caption plus a punch-in is enough. Skip the flash on every cut.
- Keep honesty limits in mind: orbit, crane and bird's eye from one clip are suggestions. Shoot them for hero content.
