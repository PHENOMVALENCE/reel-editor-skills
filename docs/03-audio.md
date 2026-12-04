# 03 · Audio

Audio is the spine of the reel. Cuts follow the beat and captions follow the voice.

## 1. Choosing the soundtrack

1. Audio the user supplied (voiceover, music, or a reference reel's sound if they ask for it).
2. Music already in a clip.
3. A synthesized beat (below).

**Borrowed or trending sounds:** platforms may mute a reel that uses a copyrighted sound uploaded inside the video. The fix is to post without sound and add the same sound in the app with "Use audio". Tell the user when this applies.

## 2. Extracting and inspecting audio

```bash
ffmpeg -i clip.mp4 -vn -ac 1 -ar 44100 audio.wav       # mono WAV for analysis
ffmpeg -i clip.mp4 -af volumedetect -f null -          # peak and mean level
```

A loudness map in 0.5s blocks shows where speech, music and silence are:

```python
import numpy as np, wave
w = wave.open("audio.wav"); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
for s in np.arange(0, len(x) / sr, 0.5):
    seg = x[int(s * sr):int((s + .5) * sr)]
    print(f"{s:5.1f}s {20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9):6.1f} dB")
```

## 3. Beat grid detection (spectral flux + autocorrelation)

This is the method that found 125 BPM (beat every 0.48s, first beat at 7.72s) in the reference track.

```python
import numpy as np

def beat_grid(x, sr, t_from=0.0, t_to=None, hop=512, frame=2048):
    """Return (first_beat_s, period_s) for music between t_from and t_to."""
    S = []
    for i in range(0, len(x) - frame, hop):
        S.append(np.abs(np.fft.rfft(x[i:i + frame] * np.hanning(frame)))[:200])
    S = np.log1p(np.array(S))
    flux = np.maximum(0, np.diff(S, axis=0)).sum(1)          # onset strength
    t = np.arange(len(flux)) * hop / sr
    m = (t >= t_from) & ((t < t_to) if t_to else True)
    f = flux[m] - flux[m].mean()
    ac = np.correlate(f, f, "full")[len(f) - 1:]
    lags = np.arange(len(ac)) * hop / sr
    ok = (lags > 0.3) & (lags < 1.2)                           # 50–200 BPM
    period = lags[ok][np.argmax(ac[ok])]
    best, phase = -1, 0
    for ph in np.arange(0, period, 0.01):                      # phase search
        beats = np.arange(t_from + ph, t[m][-1], period)
        idx = np.clip((beats / (hop / sr)).astype(int), 0, len(flux) - 1)
        sc = flux[idx].sum()
        if sc > best: best, phase = sc, ph
    return t_from + phase, period
```

- Run it **only over the music part**. Voiceover sections confuse it.
- Sanity check: 60/period should be a believable BPM (70–180). If it reads half or double, halve or double it.
- Strong onsets (above the 97th percentile of flux) are the **hits**. Put payoff lines, flashes and the end card on them.

### Using the grid

```python
def bt(k): return B0 + k * BP          # k may be fractional: bt(20.5)
```

| Cut type | Length |
|---|---|
| Action shot | 1–2 beats |
| Hero shot | 4 beats |
| Chapter | 2–6 beats |
| Strobe | ½ beat, then ¼ beat |
| Caption words (no voice) | every ½ beat |

## 4. Speech timing for captions

In order of preference:

1. **Whisper word timestamps** where Whisper can be installed (`faster-whisper`, `word_timestamps=True`). ghost-editor and claude-shorts both include it.
2. **Burned-in captions**: read the word timings off a contact sheet of the caption area with timestamps (`fps=10,crop=iw:ih*0.5:0:ih*0.45,...,tile`).
3. **Script from the user** plus manual alignment against the loudness map (syllable bursts).

Store the result as a word list: `[("you", 0.0), ("throw", 0.2), ...]`.

## 5. Synthesized beat (fallback, no copyright issues)

```python
sr = 44100; t = np.arange(int(sr * T)) / sr; rng = np.random.default_rng(1)
p = np.mod(t, BP); q = np.mod(t + BP / 2, BP)                      # beat phase and off-beat phase
kick = np.sin(2 * np.pi * 50 * p + 7 * (1 - np.exp(-28 * p))) * np.exp(-7 * p)   # pitch-drop kick
hat  = rng.uniform(-1, 1, t.size) * np.exp(-70 * q) * 0.16                       # off-beat hat
clap = rng.uniform(-1, 1, t.size) * np.exp(-25 * np.mod(t - BP, 2 * BP)) * 0.14 * (np.mod(t, 2 * BP) >= BP)
bass = np.sin(2 * np.pi * 55 * t) * 0.22 * np.exp(-3 * np.mod(t, 2 * BP))
pad  = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(110, 1), (164.81, .7), (220, .5), (261.63, .35)]) * 0.07
y = pad + drums_on * (0.9 * kick + hat + clap + bass)
y = np.tanh(1.4 * y) / np.tanh(1.4)                                  # soft clip (glue)
```

Sound design moments:

- **Riser into the drop:** noise multiplied by `((t - t0) / dur) ** 2`, about 0.35 amplitude.
- **Sub boom on an impact word:** `sin(2π·38·x) · e^(-2.2x)` at about 1.2 amplitude, plus a noise burst `e^(-9x)`.
- **Silence before the drop:** mute the drums for ½ beat before the hit. The contrast makes the drop land harder.
- **Hook pre-roll:** a rising tone (60 → 200Hz) plus noise riser plus ticks every beat. Delay the real audio with `adelay=2400|2400`.
- **Whoosh** on whip transitions: a band-passed noise burst of about 0.25s.
- **Hit** on a flash: a short kick with a noise transient.

## 6. Mixing and mastering

```bash
# Delay the main audio after a hook pre-roll and mix with the hook sound
-filter_complex "[2:a]adelay=2400|2400,aformat=channel_layouts=stereo[r];[1:a]aformat=channel_layouts=stereo[h];[h][r]amix=inputs=2:normalize=0,afade=t=out:st=23.7:d=1.2[a]"

# Duck music under a voiceover (sidechain)
-filter_complex "[music][vo]sidechaincompress=threshold=0.05:ratio=8:attack=5:release=250[ducked];[ducked][vo]amix=inputs=2[a]"

# Loudness to the social standard
-af loudnorm=I=-14:TP=-1:LRA=11

# Clean up a phone voice
-af "highpass=f=80,lowpass=f=12000,afftdn=nf=-25,acompressor=threshold=-18dB:ratio=3"
```

- **Targets:** -14 LUFS integrated, true peak -1 dBTP.
- **Voice over music:** music sits 12–18 dB under the voice.
- **Fades:** about 1.2s out at the end. Never cut audio dead unless it's a deliberate stop.
- **Natural sound** (ball kicks, crowd) at a low level under music adds realism. Raise it on impact moments.

## 7. Church audio specifics

- Worship songs are usually copyrighted. Use the church's own recording only if they own it or have a licence (CCLI streaming licence). Otherwise use instrumental beds.
- Sermon clips: clean the voice up (see above), duck the music by 18dB or more, and never cut mid-sentence (snap to silences).
- Captions for lyrics: only for songs the church wrote itself or public-domain hymns.
