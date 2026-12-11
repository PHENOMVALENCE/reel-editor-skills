---
name: talking-head
description: Edit someone talking to camera (solo creator, testimony, sermon, interview) into a pro reel. Remove pauses and false starts, keep the best takes, use zoom cuts, word-timed captions with punch-ins, B-roll matched to speech, and voice clean-up with a music bed.
---

# Talking head pro

Template: `templates/talking-head-sermon-clip.json` (`style: "talking"`). If **ghost-editor** is installed (macOS only), it can do the cut and the B-roll matching; then restyle its captions to the house style (`docs/13-toolkit.md`).

## Steps
1. **Transcribe:** `python -m reelkit transcribe talk.mp4 --json words.json --captions caps.json`.
2. **Find the pauses:** `ffmpeg -i talk.mp4 -af silencedetect=n=-35dB:d=0.35 -f null - 2>&1 | grep silence_`.
3. **Pick the takes.** Where a sentence repeats, keep the last clean take (fewest "um"s, best energy).
4. **Hook:** open mid-sentence on the strongest line, even if it comes from the middle of the recording.
5. **Build segments**, one `clip` per kept span with `in`/`out` from the transcript. Give each one a `camera` and alternate `{"shot":"medium"}`, `{"shot":"closeup"}` and `{"shot":"medium_close"}` with `"subject":"track"`. That's virtual multicam: jump at least two sizes per cut, and use a close-up on the key line (skill `camera-angles`). Set `"cut_fx": false`.
6. **B-roll:** every 3–5s, cut away to footage that matches the words (the voice keeps playing because audio comes from the track list, not the segment).
7. **Captions:** paste the phrases from `caps.json` and adjust the hero words. Keywords become `hp` or `a`. Punch-ins are on by default (`punch: 0.06`).
8. **Audio:** list the talk itself as the first track (`{"file":"talk.mp4","start":<offset>}`) and add a music bed at volume 0.12. Pre-clean the voice if it's noisy (`docs/03-audio.md`).

## Audio–video sync
- With a single continuous take, keep the audio track continuous and cut only the picture (jump cuts plus zoom cuts).
- If you removed pauses, render the cut audio first, then use that file as the track:
  ```bash
  ffmpeg -i talk.mp4 -af "aselect='between(t,1.2,4.8)+between(t,5.6,9.1)',asetpts=N/SR/TB" voice_cut.wav
  ```
  Then lay the picture segments out back to back with the same spans.

## Style notes
- Keep camera movement calm. Punch-ins only on keywords.
- Lower thirds or name cards only if names are allowed.
- About 140–170 spoken words a minute is about 2–3 caption phrases every 5 seconds.
