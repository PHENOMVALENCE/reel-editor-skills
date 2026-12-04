---
name: audio-director
description: Choose and prepare reel audio. Compare candidate tracks, detect the beat grid and hits, transcribe speech into word-timed caption phrases, clean voice, duck music, synthesize copyright-free beats and risers, and master to -14 LUFS.
---

# Audio director

## Choose a track
Order of preference: the user's supplied audio or voiceover → music in the clips → a synthesized beat.
```bash
python -m reelkit audio a.mp3 b.mp3 c.mp3 --len 24 --want energetic   # or calm | voice
```
It ranks by tempo fit, dynamics (builds and drops), hit count and how well the length fits. **Listen-test your choice against the content.** Church content should sound calm and warm; sport should be energetic.

**Copyright:** trending or commercial songs may get muted. Tell the user to post the reel without sound and add the same song in the app with "Use audio". For church, use church-owned recordings, licensed music or instrumentals.

## Beat grid
```bash
python -m reelkit beats song.mp3 --from 7.5 --to 21     # run on the MUSIC part only
# → {"b0": 7.72, "bp": 0.48, "bpm": 125.0, "hits": [...]}
```
Put `beats: {b0, bp}` into the timeline and use `"b:k"` times for every cut. Put the payoff line, white flashes and the end card on `hits` (the strongest onsets).
- It has been checked against known tempos (95–170 BPM) to within about 10ms.
- Ambient music with no drums has an ambiguous tempo. Then cut to its hits instead, or choose by ear.

## Speech → captions
```bash
pip install faster-whisper            # once
python -m reelkit transcribe talk.mp4 --json words.json --captions caps.json
```
`caps.json` holds `minimal` caption phrases (at most 5 words, split at punctuation and pauses, with the longest content word as the hero). Edit the hero and accent choices by hand, then paste them into the timeline's `captions`.
Without Whisper, you have two options:
- read burned-in captions off a 10fps contact sheet of the caption band
- ask for the script and align it to the loudness map (`reelkit.audio.loudness_map`)

## Synthesized audio
```bash
python -m reelkit synth beat.wav --dur 24 --bpm 125 --drop 3
```
- `synth_beat()` has a pitch-drop kick, off-beat hats, a clap on beat 2, a 55Hz bass, a pad and a noise riser into the drop, plus sub booms at `impacts=[...]`.
- `hook_riser()` makes the pre-roll under a POV hook. Delay the main track by the hook length (`"delay": 2.4`).

## Mix and master (timeline `audio`)
```jsonc
"audio": {"tracks": [{"file": "hook_riser.wav"}, {"file": "song.mp3", "delay": 2.4},
                     {"file": "clip.mp4", "start": 600, "volume": 1.0}], "fade_out": 1.2, "loudnorm": true}
```
- **Voice over music:** music `volume` about 0.12–0.2 (−15 to −18 dB).
- **Voice clean-up** (pre-process): `highpass=f=80,lowpass=f=12000,afftdn=nf=-25,acompressor=threshold=-18dB:ratio=3`.
- **Sidechain ducking:** see `docs/03-audio.md`.
- **Sound design:** a whoosh on whips, a hit on flashes, ½ beat of silence before the drop, a sub boom on the payoff word.

Deep dive: `docs/03-audio.md`.
