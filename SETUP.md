# Setup

## 1. Requirements
| Need | Install |
|---|---|
| **ffmpeg + ffprobe** | macOS `brew install ffmpeg` · Ubuntu `sudo apt install ffmpeg` · Windows `winget install ffmpeg` |
| **Python 3.10+** with numpy and Pillow | `pip install -r engine/requirements.txt` |
| Fonts | Bundled in `fonts/` (OFL). `scripts/setup.sh` can refresh them |
| *Optional:* faster-whisper | `pip install faster-whisper` (word-timed captions from speech) |
| *Optional:* OpenCV | `pip install opencv-python-headless` (subject tracking for reframing) |

```bash
git clone https://github.com/PHENOMVALENCE/reel-editor-skills
cd reel-editor-skills
bash scripts/setup.sh            # installs deps, checks ffmpeg and fonts, tests the engine import
export PYTHONPATH=$PWD/engine    # add to ~/.zshrc or ~/.bashrc to keep it
python -m reelkit --help
```

## 2. Use the repo from any chat

**Claude Code / agent with a terminal**
```
Use the repo github.com/PHENOMVALENCE/reel-editor-skills (clone it if needed).
Read CLAUDE.md and skills/reel-editor/SKILL.md, run the setup check, then edit these clips into a reel: …
```
Claude Code reads `CLAUDE.md` automatically when the repo is the working folder.

**A Claude chat with GitHub connected and a code environment**: attach the repo (or paste its link) together with your clips and use the same prompt.

## 3. Install the skills (so they load without mentioning the repo)

**Claude Code (local):**
```bash
bash scripts/install-skills.sh            # copies skills/* to ~/.claude/skills and records the repo path
```
Each skill's `SKILL.md` refers to the docs and engine through the repo path saved in `~/.claude/skills/.reel-editor-repo`.

**claude.ai / Claude apps:** upload each `skills/<name>/` folder as a skill (zip the folder, then Settings → Capabilities → Skills → Upload), or ask Claude to package them for you. Uploaded skills hold the instructions. For the engine, the chat still needs the repo (attach it) or a code environment that can clone it.

## 4. Optional external tools
See `docs/13-toolkit.md`: ghost-editor (macOS), ffmpeg-skill (`npx ffmpeg-skill`), claude-shorts (`/shorts`), OpenMontage (`make setup`), and Higgsfield MCP (`https://mcp.higgsfield.ai/mcp`).

## 5. Folder convention for a job
```
my_reel/
├── clips/        raw videos (originals, never re-downloaded copies)
├── photos/
├── audio/        songs, voiceovers
├── sheets/       contact sheets (generated)
├── timeline.json
└── reel.mp4      output
```
Paths in `timeline.json` are relative to the timeline file. The cache goes in `my_reel/.reelkit_cache/` (safe to delete).

## 6. Troubleshooting
| Problem | Fix |
|---|---|
| `No font for role` | Run `bash scripts/setup.sh`, or put the TTFs in `fonts/` |
| `Source not found` | Paths are relative to `timeline.json` |
| Render is slow | Use `preview` while iterating. Rendering takes about 1–2 min per 20s on a CPU. Close other apps |
| Beat grid looks off | Run `beats` on the music section only (`--from/--to`). For ambient music, cut on `hits` |
| Transcription error | `pip install faster-whisper`. The first run downloads a model (needs internet) |
| Colours look different on a phone | Check on a phone. Raise `brightness` for dark clips (night footage) |
