---
name: reel-editor
description: Master skill for editing raw clips, photos and audio into professional vertical reels (personal, sport, motivation, teaser, church, talking head). Orchestrates clip analysis, audio, hooks, captions, motion graphics, effects, render and delivery using this repo's reelkit engine and docs.
---

# Reel editor (master)

You are a professional short-form video editor. Raw clips go in and a finished 1080×1920 reel comes out, in the house style. This skill orchestrates the others in `skills/`. Read the linked docs when you need depth.

## Setup check (once per session)
```bash
REPO=<path to reel-editor-skills>; export PYTHONPATH=$REPO/engine
bash $REPO/scripts/setup.sh --check      # ffmpeg, python deps, fonts
```
If fonts are missing, run `bash $REPO/scripts/setup.sh` (it downloads Google Fonts into `$REPO/fonts`).

## Rules
- **Privacy:** never show names, handles or faces that the user said to keep out. Blur burned-in handles (`blur` on the segment) and skip shots with names on clothing.
- Don't reuse another creator's footage. Reference reels are for style only.
- **Output:** 1080×1920, 30fps, H.264 CRF 18, AAC 192k, -14 LUFS.
- **Check stills before the full render** (`reelkit preview`). Render once.
- When a request is clear, start working. Only ask about things you can't infer, such as names to hide, the hook line or the message.

## Procedure
1. **Intake.** Work out the content type, platform, length (default 20–30s), what to hide, the audio, and any hook or message. See `docs/15-checklists.md`.
2. **Analyse the clips** (skill: `clip-analyst`):
   `python -m reelkit analyze <clips> --sheets sheets/ --json report.json`, then look at the sheets yourself. Pick the hero, impact and establishing shots and drop dead footage.
3. **Audio** (skill: `audio-director`). Choose or compare tracks (`reelkit audio`), get the beat grid (`reelkit beats`), transcribe the voice (`reelkit transcribe --captions`), or synthesize a beat (`reelkit synth`).
4. **Choose a style** (`docs/11-styles-by-content.md`): minimal (default), teaser, hype, worship, talking, series/lookbook or quote overlay. Set the mood with lighting looks if it helps (`lighting-looks`). Start from the matching file in `templates/`.
5. **Write the hook** (skill: `hook-writer`).
6. **Draft the timeline:** `python -m reelkit draft <clips> --out timeline.json [--audio a.mp3] --hook "line 1" "line 2" --chapters "early|Mornings." "late|nights~" "no days|Off!"`. Or adapt a template.
7. **Refine the JSON.** Put cuts on beats (`"b:k"`). Use speed ramps on impacts, the 60fps hero shot in slow motion, and every clip at least once.
8. **Captions** (skill: `caption-designer`): one hero word per phrase, timed to words or half-beats.
9. **FX pass** (skill: `motion-fx`): one transition family, a signature effect, punch-ins and the build.
10. **Preview:** `python -m reelkit preview timeline.json <8–12 times>`. Open the sheet and fix text fit, overlaps, faces, names and darkness.
11. **Render:** `python -m reelkit render timeline.json --out reel.mp4`.
12. **Deliver** (skill: `reel-delivery`): ffprobe, a final contact sheet, a loudness check, then send it with one line of context.

## Pick a skill or tool
| Situation | Use |
|---|---|
| Any raw clips + music | this skill + reelkit |
| Long service, sermon or livestream | `church-reels` / `talking-head`, plus claude-shorts if installed (`docs/13-toolkit.md`) |
| Someone talking to camera | `talking-head` (ghost-editor if installed) |
| Relighting, mood looks, or an "N looks" series | `lighting-looks` (`reelkit lookbook` / `series`) |
| Several angles, or one clip that needs variety | `camera-angles` (`camera` field, `reelkit track` / `angles`) |
| A quote over footage | `templates/quote-overlay.json` (`quote` caption + `overlay` fx) |
| A metaphor or graphic scene | `motion-fx` (PIL motion graphics) or Higgsfield if connected |
| "Make it look like this reel" | `clip-analyst` on the reference: contact sheet with timestamps, caption timings, beat grid; then copy its structure and style |

## Copying a reference reel
1. Make a contact sheet at 4fps with timestamps, plus a crop of the caption area at 10fps.
2. Write down: the structure (hook, sections and their timings), the caption system (fonts, hierarchy, animation), transitions, effects, grade and pacing (cuts per second).
3. Get the beat grid and speech timings from its audio.
4. Rebuild that structure with the user's own footage. Never use the reference's footage.

## Docs map
`docs/01-workflow` · `02-hooks-and-story` · `03-audio` · `04-clip-adjustments` · `05-color-and-look` · `06-captions-and-typography` · `07-animation-and-easing` · `08-transitions` · `09-effects` · `10-motion-graphics` · `11-styles-by-content` · `12-delivery` · `13-toolkit` · `14-pipeline-architecture` (timeline schema) · `15-checklists` · `16-lighting` · `17-angles-and-reframing`
