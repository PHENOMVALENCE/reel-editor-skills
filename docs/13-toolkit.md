# 13 · Toolkit: external tools and when to use them

The built-in engine (`engine/reelkit`) covers most reels. These external tools add capabilities. **Check what the current session actually has** (skills listed, MCP tools loaded, repos on disk) before relying on any of them. Whatever renders, the **house style** (docs 05–11) decides the look: map each tool's presets onto our caption, transition and grade rules instead of using their defaults unchanged.

| Tool | What it is | Use it for | Needs |
|---|---|---|---|
| **reelkit** (this repo) | PIL + ffmpeg engine: analyze, score, beats, transcribe, draft, preview, render | Default for everything | Python 3.10+, ffmpeg, numpy, Pillow, fonts |
| **ghost-editor** ([github](https://github.com/kurbaitaev/ghost-editor)) | Claude Code skill on HyperFrames. Turns talking-to-camera footage into reels: cuts pauses and false starts, keeps best takes, word-timed captions placed clear of faces and UI, B-roll matched to speech, motion graphics, sound effects and music. Presets: clean / meme / cinematic / kinetic / pop. Can copy a reference reel's edit. Shows a preview to approve before rendering | Someone talking to camera, testimonies, sermons | Mac with Apple silicon, about 4 GB of dependencies (Whisper, OpenCV). Optional Gemini key (B-roll checks) and ElevenLabs key (narration) |
| **ffmpeg-skill** ([github](https://github.com/kajisho5/ffmpeg-skill)) | 42 offline FFmpeg tools with an MCP server and a probe → edit → check → verify loop: cut, join, silence removal, fit to duration or aspect, captions and karaoke, overlays, LUTs, HDR → SDR, voice clean-up, loudness normalization, multicam sync, platform presets with spec checks | Prep and **final delivery checks** on every job | `npx ffmpeg-skill`, then `npx ffmpeg-skill doctor`. No API keys |
| **claude-shorts** ([github](https://github.com/AgriciDaniel/claude-shorts)) | Long video → 1080×1920 clips. Transcribes, scores segments (hook, coherence, emotion, value, payoff; threshold 60), snaps cuts to word and silence boundaries, renders Bold / Bounce / Clean captions with Remotion | **Long recordings**: full services, sermons, livestreams, podcasts. Pick the moments here, then restyle with reelkit | FFmpeg, Python 3.10+, Node 18+, optional NVIDIA GPU. Run `/shorts` |
| **OpenMontage** ([github](https://github.com/OpenMontageInc/OpenMontage), AGPL-3.0) | Full production system: research → proposal → script → scene plan → assets → edit → compose, with approval gates and render quality checks. Pipelines include trailers, documentary montages, explainers, talking heads and podcast clips. Zero-key mode (Piper TTS, FFmpeg, Remotion, HyperFrames) | Big productions: event recaps, church announcement trailers, multi-asset teasers, explainers | Python 3.10+, Node 22/24/26, `make setup`. Optional provider keys |
| **Higgsfield: Editorial Motion Graphics** ([skill page](https://higgsfield.ai/skills/editorial-motion-graphics)) | MCP connector (`https://mcp.higgsfield.ai/mcp`, uses Higgsfield credits). Generates faceless explainer motion graphics with cutouts, animated labels, diagrams, timelines, voiceover and subtitles. Higgsfield also has image and video models and motion design with editable After Effects output | Generated **inserts and intros**: scripture timelines, metaphor scenes, animated titles | Higgsfield account. **Never** generate real faces or names of real people |

## Picking a tool for the job

```
Raw clips + music / voiceover (most reels) ─▶ reelkit (analyze → draft → preview → render)
Someone talking to camera ────────────────────▶ ghost-editor for the cut, then house captions
Long recording (service, sermon, livestream) ─▶ claude-shorts to pick segments ▶ reelkit to finish
Big multi-asset production / trailer ─────────▶ OpenMontage
A scene you can't film (metaphor, timeline) ──▶ Higgsfield Editorial Motion Graphics ▶ cut in on the beat
Before delivery, always ──────────────────────▶ loudness -14 LUFS + platform spec check (ffmpeg-skill or reelkit)
```

## Other useful free tools

- **faster-whisper**: word timestamps for captions (`pip install faster-whisper`; `python -m reelkit transcribe`).
- **OpenCV**: face and subject tracking for smart vertical reframing.
- **Remotion / HyperFrames**: React or HTML-based motion graphics rendering, used by claude-shorts, ghost-editor and OpenMontage.
- **CapCut / Instagram editor**: adding the platform's licensed trending sound after export ("Use audio").
