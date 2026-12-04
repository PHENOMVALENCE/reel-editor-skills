# AGENTS.md

This repo is a professional reel-editing toolkit for AI agents (Claude Code, Codex, Cursor and others).

**Read [`CLAUDE.md`](CLAUDE.md) first.** It holds the full agent instructions. Then follow [`skills/reel-editor/SKILL.md`](skills/reel-editor/SKILL.md).

Quick start:
```bash
bash scripts/setup.sh --check && export PYTHONPATH=$PWD/engine
python -m reelkit analyze <clips> --sheets sheets/
python -m reelkit draft <clips> --out timeline.json [--audio a.mp3] [--hook "..."] [--chapters "..."]
python -m reelkit preview timeline.json 1 3 6 9 12 15
python -m reelkit render timeline.json --out reel.mp4
```
