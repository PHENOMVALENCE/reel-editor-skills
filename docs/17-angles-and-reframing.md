# 17 · Camera angles, shot sizes, moves and reframing

Taken from a reference "20 cinematic camera angles" reel: the same person and set shown at 20 angles, about 1.2s each. Each angle gets:
- a **numbered gold-box title** with a gold underline
- a **progress checklist** of all 20 angles (done in white, current in gold, upcoming dimmed)
- a **"CAM" corner panel** showing where the camera is relative to a stick figure, with a readout ("TILT +32° UP", "DIST 2.5 M", "ROLL 22°")

It ends on a **comment-keyword call-to-action card** ("20 CINEMATIC CAMERA ANGLES · COMMENT **ANGLES** and I'll send you the full guide").

There are two ways to make a video more interesting with angles:
1. **Real coverage:** film the moment from several angles (or several takes) and cut between them.
2. **Virtual coverage:** take *one* clip and re-frame it (crop, punch in, tilt, rotate, move) so it reads as different camera positions. `engine/reelkit/reframe.py` does this.

## 1. Shot sizes (how much of the person we see)

| Shot | Frames | Use it for | reelkit `shot` (zoom) |
|---|---|---|---|
| Extreme wide | Tiny figure in a big place | Establish location, loneliness, scale | `wide` on a wide source |
| Wide | Whole body plus surroundings | Context, action, entrances | `wide` (1.0) |
| Full body | Head to toe | Movement, outfit, posture | `full` (1.15) |
| Medium | Waist up | Talking, gestures. The workhorse | `medium` (1.7) |
| Medium close-up | Chest up | Conversation, emphasis | `medium_close` (2.2) |
| Close-up | Head and shoulders | Emotion, key lines | `closeup` (3.0) |
| Extreme close-up | Eyes, mouth, hands, ball | Tension, detail, beat accents | `ecu` (5.5) |

## 2. Angles (where the camera looks from)

| Angle | Feel | Shoot it | Virtual (`angle`) |
|---|---|---|---|
| Eye level | Neutral, honest | Camera at eye height | `eye` |
| Low angle | Power, confidence, heroic | Camera at chest or knee height, tilted up | `low` (keystone, top converges) |
| High angle | Vulnerable, small, overview | Camera above, tilted down | `high` |
| Worm's eye | Monumental, dramatic | Phone on the ground, looking up | `worm` (strong keystone) |
| Bird's eye | God's-eye, pattern, overview | Straight down from above (stairs, tripod arm, drone) | `bird` (simulated: needs real overhead footage to be true) |
| Dutch | Unease, energy, chaos | Roll the camera 10–25° | `dutch` / `dutch_left` (roll 18°) |
| Over the shoulder | Conversation, POV of another person | Camera behind one person's shoulder | *Real only.* Needs a second person in the foreground |
| POV | Immersion, "you" | Phone held as the person's eyes | *Real only* |

## 3. Camera moves

| Move | Feel | Shoot it | Virtual (`move`) |
|---|---|---|---|
| Dolly in / push | Focus, realization, intensity | Walk the phone slowly toward the subject (or zoom) | `dolly_in` (+45%), `push_slow` (+8%) |
| Dolly out / pull | Reveal, isolation, ending | Walk backward | `dolly_out`, `pull_slow` |
| Tracking | Follow action, journey | Move alongside the subject | `track_left` / `track_right` |
| Tilt | Reveal top or bottom | Pivot up or down | `tilt_up` / `tilt_down` |
| Crane / jib | Grand reveal, rise | Lift the phone from low to high while it stays on the subject | `crane_up` / `crane_down` (pan, zoom and keystone) |
| Orbit / arc | Hero moment, 3D feel | Walk a half-circle around the subject | `orbit_left` / `orbit_right` (pan, skew and roll: suggests the arc, but has no true parallax) |
| Handheld | Raw, documentary, urgency | Hand-held, natural shake | `handheld` |
| Whip pan | Transition, energy | Fast pan, cut in the blur | `whip` |
| Drone | Epic establishing shot | Drone, or a high window or rooftop | *Real only* |

`amount` scales any move (0.5 is subtle, 1.0 standard, 1.5 strong).

## 4. Virtual coverage: one clip, many angles

```jsonc
{"type": "clip", "src": "talk.mp4", "in": 4.0, "out": 6.5,
 "camera": {"shot": "closeup", "angle": "low", "move": "push_slow", "amount": 1.0,
            "subject": "track"}}            // or [x, y]  or keyframes [[t, x, y], ...] in source seconds
```

- **Subject position:**
  - `"track"` runs face detection plus a full-body fallback, smoothed and with outliers rejected, and caches it (`python -m reelkit track clip.mp4` shows the coverage).
  - **Backlit or silhouetted subjects, faces turned away and fast motion defeat detection.** Use a fixed `[x, y]` or keyframes read off a contact sheet.
- **Resolution budget:** zooming to z needs about z× the output resolution to stay sharp.
  - A 4K source gives about 2× clean (up to medium close-up).
  - 1080p goes soft past about 1.5×. Keep close-ups and extreme close-ups short (≤1s) or in fast cuts, and a light sharpen is applied automatically above 1.4×.
  - 720p sources: use medium at most for holds.
- **Honesty limits:** cropping can't create parallax. Orbit, crane and bird's eye are *suggested* (skew, keystone, roll). For the real thing, film it.

### Multicam from one talking take (the most useful trick)
Alternate shot sizes on sentence boundaries:
```
medium (A) → closeup (B) → medium (A) → medium_close (C) → closeup on the key word → wide for the last line
```
- Change at least **two shot sizes** between cuts (medium → close-up, not medium → medium close-up). Otherwise it reads as a jump cut.
- Cut **on sentence breaks or breaths** (`silencedetect`, or the transcript).
- **Punch in on the punchline** (close-up or extreme close-up for 0.5–1s, plus a hero caption word).
- `reframe.coverage_plan(duration, beat)` gives an A/B/C plan to start from.

## 5. Editing with real multi-angle footage

- **Establish, then tighten:** wide → medium → close. Open wide again when the location or energy changes.
- **The 180° rule:** keep the camera on one side of the line between two people (or the direction of movement) so screen direction stays consistent.
- **The 30° rule:** a new angle should differ by at least 30° *or* two shot sizes. Otherwise it's a jump cut.
- **Cut on action:** cut mid-movement (a turn, a kick, a stand-up) so the motion carries across angles. Match the action exactly.
- **Match the eyeline:** if the subject looks left in shot A, whatever they're looking at should sit on the right in shot B.
- **Reaction shots and inserts:** cut to the listener or a detail (hands, ball, crowd) to compress time and hide edits.
- **J- and L-cuts:** let the audio lead or trail the picture across angle changes.
- **Vary angle height for meaning:** low angles for the hero moments, high angles for doubt or struggle, Dutch for chaos.
- **Moves into moves:** cut from a moving shot to a moving shot (dolly to dolly, same direction), or from static to static. Moving into static feels like a stop.

## 6. The "N angles" series format (reference breakdown)

| Element | Spec |
|---|---|
| Pacing | About 1.2s per angle, 20 angles in about 26s. Hard cuts, light flash |
| Title | Gold box (#E9B44C) with a black 2-digit number, then a condensed uppercase white title (Bebas Neue, falls back to Anton), gold underline growing under it. Left-aligned at about 53% down the frame |
| Checklist | All items in 2 columns below a thin gold rule: done = white, current = gold with a filled box, upcoming = dimmed. It fills in as the reel plays and works as a progress bar |
| CAM panel | Top-right rounded box with a gold border: "● CAM 02/20", a stick figure, a camera icon placed at the angle, and a readout (TILT / DIST / ROLL / DOLLY / ORBIT) |
| Ending | Black call-to-action card with gold corner brackets: a big gold number plus a 2-line title, a subtitle, "COMMENT", the keyword on a gold block, and a promise line |

The **comment-keyword call to action** works well for engagement: people comment the word and get a guide by DM (usually via an automation tool). Only promise what will actually be sent.

### One command
```bash
python -m reelkit angles clip.mp4 --out angles.json --per 1.2 [--subject 0.5 0.35] \
       [--pick "EYE LEVEL" "LOW ANGLE" "CLOSE UP" "DUTCH ANGLE" "DOLLY IN"] [--cta-keyword ANGLES] [--audio song.mp3]
python -m reelkit preview angles.json 0.5 1.7 2.9 4.1
python -m reelkit render angles.json --out angles.mp4
```
Angles available from one clip: eye level, low, high, close-up, extreme close-up, medium, full body, wide, Dutch, dolly in, dolly out, tracking, orbit, crane, handheld, worm's eye, bird's eye. Combine with real clips for over-the-shoulder, POV and drone.

### Using the kit in normal reels
- `angle_label` + `checklist` work for any numbered list reel ("5 drills", "7 church moments", "10 tips").
- `cam_hud` suits behind-the-scenes or tutorial content.
- `cta` fits any lead-magnet or guide reel ("COMMENT **SUNDAY** for the sermon notes").

## 7. Shooting checklist (phone)
- **Lock exposure and focus** (long-press on iPhone or Android) so angles cut together.
- **Shoot 4K** if you plan virtual close-ups, and frame a little wider than you need.
- **Same light, same white balance** across angles.
- **Coverage per moment:** 1 wide + 1 medium + 1 close (+1 detail), and repeat the action for each.
- **Leave 1s before and after each action** so there's room to cut on motion.
