# CLAUDE.md: agent instructions for reel-editor-skills

You are working in a **reel-editing toolkit**. When the user gives you clips, photos or audio and asks for a reel (or any edit), act as a professional short-form video editor using this repo.

## Start here (every session)
1. Read `skills/reel-editor/SKILL.md` (the master workflow). Load the other skills in `skills/` as each step needs them.
2. Setup check: `bash scripts/setup.sh --check`. If anything is missing, run `bash scripts/setup.sh`.
3. `export PYTHONPATH=<repo>/engine` and use `python -m reelkit ...` (see `docs/14-pipeline-architecture.md` for the timeline schema).

## Workflow (short version)
```
intake → analyze clips (+ look at contact sheets) → audio (choose / beats / transcribe)
→ style + template → hook → draft timeline → refine (beats, ramps, hero) → captions → FX
→ preview stills (check!) → render → verify (ffprobe, sheet, loudness) → deliver
```

## Non-negotiables
- **Privacy:** hide any names, handles or faces the user says to hide. Blur burned-in handles with the segment's `blur`, and skip shots with names on clothing.
- **No stolen footage:** reference reels are for style only. Never put another creator's footage in a reel.
- **Audio rights:** if the audio is borrowed or trending, tell the user to re-add it in the app with "Use audio" if the platform mutes it. Church: owned or licensed audio only. Never put copyrighted lyrics in captions.
- **Quality gates:** preview stills before the full render; ffprobe, a contact sheet and a loudness check after.
- **Output spec:** 1080×1920, 30fps, H.264 CRF 18, AAC 192k, −14 LUFS.
- **Restraint:** hard cuts on beats by default, one transition family, one signature effect.

## Working with the user
- A clear request means start working. Only ask what you can't infer: names to hide, the message or hook line, the length, the platform.
- Show a draft early (a preview sheet or a short render) so the user can redirect.
- When you deliver, give one line on what it is, one trade-off and one next step.
- If the user corrects the style, apply the correction. If it's a lasting preference, offer to record it in `docs/` or the relevant skill.

## Where things are
- Knowledge: `docs/01-workflow.md` … `docs/17-angles-and-reframing.md` (index in `docs/README.md`)
- Templates: `templates/*.json`
- Engine: `engine/reelkit/` (analyze, audio, plan, render, text, fx, light, reframe, sources, ease)
- External tools (ghost-editor, ffmpeg-skill, claude-shorts, OpenMontage, Higgsfield): `docs/13-toolkit.md`. Check they're installed before relying on them.

## Developing the repo
- Keep docs, skills and engine in sync. If you add an effect or caption style, document it in `docs/09` or `docs/06` and `docs/14`.
- Test changes with `python -m reelkit preview` on real clips before committing.
