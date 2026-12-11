# 🎬 reel-editor-skills

**A pro reel-editing toolkit for AI agents.** Point any Claude chat (or another coding agent) at this repo, hand it raw clips, and it edits vertical reels like a professional editor: personal, sport, motivation, teasers, church highlights, sermon clips and talking heads.

It has three parts:
- **Skills**: what to do and when (`skills/`)
- **A knowledge base**: how pros do it, with exact numbers (`docs/`)
- **An engine**: a tested Python + ffmpeg editor that does it (`engine/reelkit`)

---

## ⚡ Use it in any chat

Paste this into a chat that can read GitHub and run code (Claude Code, a Claude chat with a code environment, Cowork):

> Use the repo **github.com/PHENOMVALENCE/reel-editor-skills**. Read `CLAUDE.md` and `skills/reel-editor/SKILL.md`, run the setup check, then edit my clips into a reel. *(Attach your clips and say what you want: e.g. "a minimal pro teaser, hook about December, 25s, hide my name".)*

The agent then follows the workflow: setup check → analyse clips → audio → style → hook → draft → captions → FX → preview → render → deliver.

To make the skills available everywhere without mentioning the repo, see **[SETUP.md](SETUP.md) → Install the skills**.

---

## What it can do

| | |
|---|---|
| 🎞 **Clips** | Probe, contact sheets, **score and rank moments** (motion, sharpness, exposure, audio), drop dead or shaky footage, compare and size up clips, trim, speed ramps, 60fps slow motion, Ken Burns on photos, reframe to 9:16, blur burned-in handles |
| 🎵 **Audio** | Compare and choose tracks, **beat grid detection** (checked to about ±10ms), hits, **transcription → word-timed captions** (faster-whisper), voice clean-up, ducking, synthesized copyright-free beats and risers, −14 LUFS mastering |
| 🪝 **Hooks** | POV text hooks with a whip-out, question → payoff on the drop, flash-cut openers, glimpses, start-on-the-peak, story arcs and chapter captions |
| 🔤 **Motion captions** | Minimal-pro hierarchy (small words + hero word + pink serif accent, blur-in, punch-in), hype karaoke, big beat words, stacked statements, scripture cards, flicker, letter-by-letter and pair end cards |
| ✨ **Transitions and FX** | Zoom settle, flash and chroma cuts, whip, flash to white, dissolves, light leaks, bloom, strobe builds, shake, beat pulse, glitch, grain, darken ramps, glimpses |
| 💡 **Lighting** | 24 looks relit in post (spotlight, Rembrandt, rim, neon, golden hour, noir, silhouette…), a lookbook sheet on your own footage, one-command "N looks" series reels with numbered labels |
| 🎥 **Angles and reframing** | Virtual camera from one clip (shot sizes, low/high/worm/bird/Dutch, dolly/track/orbit/crane/handheld), face and body tracking, multicam from a single talking take, numbered angle kit (gold titles, progress checklist, CAM panel, comment-keyword call to action) |
| 🧩 **Motion graphics** | PIL-drawn animated scenes (targets, flying objects, shockwaves, kinetic titles), plus a guide to generated motion graphics |
| ⛪ **Church** | Sunday recaps, sermon clips from long services, worship moments, testimonies: warm grade, scripture, respectful defaults |
| 📦 **Delivery** | Preview stills, ffprobe checks, loudness, safe zones, platform versions, cover frames |

## Quick start (engine)

```bash
git clone https://github.com/PHENOMVALENCE/reel-editor-skills && cd reel-editor-skills
bash scripts/setup.sh                       # ffmpeg check, python deps, fonts
export PYTHONPATH=$PWD/engine

python -m reelkit analyze my_clips/* --sheets sheets/            # find the best moments
python -m reelkit draft my_clips/* --out timeline.json \
  --audio song.mp3 --hook "POV: it's December and you're" "still saying \"next year\"" \
  --chapters "early|Mornings." "late|nights~" "no days|Off!"     # auto-draft on the beat
python -m reelkit preview timeline.json 1 3 6 9 12 15 18 21      # check stills
python -m reelkit render timeline.json --out reel.mp4            # 1080×1920, 30fps, −14 LUFS

python -m reelkit lookbook clip.mp4 looks.jpg --center 0.5 0.3  # all 24 lighting looks on your frame
python -m reelkit series clip.mp4 --out series.json --audio song.mp3   # '24 lighting setups' reel
python -m reelkit angles clip.mp4 --out angles.json --cta-keyword ANGLES  # 'N camera angles' from one clip
```

Chapter syntax: `"small words|Hero"`. Ending the hero with `~` gives the pink serif italic accent; ending it with `!` gives an accent-coloured hero.

## Repo layout

```
reel-editor-skills/
├── CLAUDE.md / AGENTS.md      ← agent entry point (read first)
├── SETUP.md                   ← install, skill installation, troubleshooting
├── skills/                    ← SKILL.md files (agent skills)
│   ├── reel-editor/           ← MASTER: orchestrates everything
│   ├── clip-analyst/          ← survey, score, compare, pick moments, map references
│   ├── audio-director/        ← choose audio, beats, transcription, mix, synth
│   ├── caption-designer/      ← motion caption systems and timing
│   ├── motion-fx/             ← transitions, effects, motion graphics
│   ├── hook-writer/           ← hooks, story arcs, chapter and end lines
│   ├── church-reels/          ← church formats, sermon clipping, respect rules
│   ├── talking-head/          ← someone talking to camera, takes, zoom cuts, B-roll
│   ├── camera-angles/         ← shot sizes, angles, moves, virtual multicam, angles series
│   ├── lighting-looks/        ← 24 lighting looks, relighting, the 'N looks' series format
│   └── reel-delivery/         ← QA, loudness, versions, hand-off
├── docs/                      ← knowledge base (01–17), see docs/README.md
├── engine/reelkit/            ← python engine (analyze, audio, plan, render, text, fx, light, reframe)
├── templates/                 ← ready timelines per style (minimal, teaser, hype, church, talking)
├── fonts/                     ← bundled OFL fonts (Archivo Black, Montserrat, Lora, Anton, Inter)
├── scripts/                   ← setup.sh, install-skills.sh
└── research/findings.md       ← reference-reel analysis + current best practices with sources
```

## Styles at a glance

| Style | Feel | Template |
|---|---|---|
| **Minimal Pro** (default) | POV hook, blur-in hierarchy captions, pink accent, clean cuts, strobe build, "*soon.*" | `templates/minimal-pro-voiceover.json` |
| **Teaser** | Black screen + flash glimpses, grain, strong flashes, flicker "SOON." | `templates/teaser.json` |
| **Hype** | Flash-cut opener, big beat words, karaoke, red accent | `templates/hype-highlights.json` |
| **Warm Worship** | Dissolves, light leaks, bloom, scripture, gold accent | `templates/church-sunday-recap.json` |
| **Talking Head Pro** | Zoom cuts, word-timed captions, B-roll | `templates/talking-head-sermon-clip.json` |
| **Series / Lookbook** | One take relit 12–24 ways on the beat, numbered labels | `templates/lighting-series.json` |
| **Angles series** | One clip → 17 virtual angles, numbered gold titles, checklist, call-to-action card | `templates/angles-series.json` |
| **Quote overlay** | Dark overlay, centred quote, soft dissolve | `templates/quote-overlay.json` |

## Principles
1. **The hook decides.** Frame 1 shows motion or a bold line, never a logo.
2. **Cut on the beat.** Every cut snaps to `b0 + k·bp`.
3. **Hierarchy over decoration.** One hero word per caption phrase.
4. **Effects mark moments.** One transition family and one signature effect per reel.
5. **Use the clips well.** Every clip at least once, the best ones twice, dead footage never.
6. **Check stills before rendering, and verify the file after.**
7. **Respect people.** Hide names on request, get consent for close-ups, only use licensed audio.
