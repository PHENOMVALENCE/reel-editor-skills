"""Audio: loading, loudness map, beat grid, hits, transcription, comparing tracks, synth beat, hook riser."""
import json, wave, subprocess, numpy as np

SR = 22050

def load(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0

def loudness_map(x, sr=SR, step=0.5):
    out = []
    for s in np.arange(0, len(x) / sr, step):
        seg = x[int(s * sr):int((s + step) * sr)]
        out.append((round(float(s), 2), round(float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)), 1)))
    return out

def _flux(x, sr, hop=512, frame=2048):
    win = np.hanning(frame); S = []
    for i in range(0, len(x) - frame, hop):
        S.append(np.abs(np.fft.rfft(x[i:i + frame] * win))[:200])
    S = np.log1p(np.array(S)); fl = np.maximum(0, np.diff(S, axis=0)).sum(1)
    # time of each flux value = when the onset actually happens (window latency compensated)
    return fl, np.arange(len(fl)) * hop / sr + 0.8 * frame / sr

def beat_grid(x, sr=SR, t_from=0.0, t_to=None):
    """Return dict(b0, bp, bpm, hits). Run over the MUSIC part only (voice confuses it)."""
    fl, t = _flux(x, sr)
    m = (t >= t_from) & ((t < t_to) if t_to else np.ones_like(t, bool))
    if m.sum() < 20: return None
    t_from = max(t_from, float(t[m][0]))
    f = fl[m] - fl[m].mean()
    ac = np.correlate(f, f, "full")[len(f) - 1:]
    lags = np.arange(len(ac)) * (t[1] - t[0])
    dt = t[1] - t[0]; tt = t[m]
    # smooth onset envelope so beats a frame off still count
    sm = np.convolve(fl, np.ones(3) / 3, "same")
    def fit(bp):
        best, ph = -1, 0.0
        for p in np.arange(0, bp, 0.005):
            beats = np.arange(t_from + p, tt[-1], bp)
            idx = np.clip(np.round((beats - t[0]) / dt).astype(int), 0, len(sm) - 1)
            sc = sm[idx].mean()
            if sc > best: best, ph = sc, p
        return best, ph
    # candidate periods: top autocorrelation peaks in 0.33-1.0 s (60-180 BPM), refined on a fine grid
    ok = np.where((lags > 0.33) & (lags < 1.0))[0]
    peaks = [i for i in ok[1:-1] if ac[i] >= ac[i - 1] and ac[i] >= ac[i + 1]]
    peaks = sorted(peaks, key=lambda i: -ac[i])[:4] or [ok[np.argmax(ac[ok])]]
    cands = []
    for i in peaks:
        for bp in np.arange(lags[i] - dt, lags[i] + dt, 0.002):
            sc, ph = fit(bp); cands.append((sc, bp, ph))
    best = {}
    for sc_, bp_, ph_ in cands:                      # best fit per candidate period
        k = round(bp_, 3)
        if k not in best or sc_ > best[k][0]: best[k] = (sc_, bp_, ph_)
    ranked = sorted(best.values(), key=lambda c: -c[0])
    sc, bp, ph = ranked[0]
    # octave check: prefer the faster tempo if its fit is nearly as good (avoids half-tempo answers)
    sc2, bp2, ph2 = max(fit_c for fit_c in [(fit(bp / 2)[0], bp / 2, fit(bp / 2)[1])])
    if bp / 2 > 0.3 and sc2 >= 0.85 * sc: sc, bp, ph = sc2, bp2, ph2
    bp = float(bp)
    thr = np.percentile(fl[m], 97)
    hits = [round(float(t[i]), 2) for i in range(1, len(fl) - 1)
            if m[i] and fl[i] > fl[i - 1] and fl[i] >= fl[i + 1] and fl[i] > thr]
    return {"b0": round(t_from + ph, 3), "bp": round(bp, 4), "bpm": round(60 / bp, 1), "hits": hits}

def music_start(x, sr=SR):
    """Rough guess where steady music starts (first point where flux stays periodic/high)."""
    lm = loudness_map(x, sr, 0.5)
    return 0.0 if not lm else lm[0][0]

def describe(path):
    """Summary used to compare candidate soundtracks."""
    x = load(path); dur = len(x) / SR
    lm = loudness_map(x)
    g = beat_grid(x) or {}
    vals = [v for _, v in lm]
    energy = float(np.mean(vals)) if vals else -60
    dyn = float(np.percentile(vals, 90) - np.percentile(vals, 10)) if vals else 0
    silent_tail = next((s for s, v in reversed(lm) if v > -40), dur)
    return {"file": path, "duration": round(dur, 2), "audible_until": silent_tail, "bpm": g.get("bpm"),
            "b0": g.get("b0"), "bp": g.get("bp"), "hits": g.get("hits", [])[:30],
            "mean_db": round(energy, 1), "dynamics_db": round(dyn, 1)}

def compare(paths, target_len=None, want="energetic"):
    """Rank soundtracks. want: energetic | calm | voice. Returns list of (score, summary)."""
    out = []
    for p in paths:
        d = describe(p); s = 0.0
        if d["bpm"]:
            s += {"energetic": min(d["bpm"], 150) / 150, "calm": 1 - min(d["bpm"], 150) / 150, "voice": 0.5}[want]
        s += min(d["dynamics_db"], 25) / 25 * 0.5            # builds and drops are good
        s += 0.3 if len(d["hits"]) >= 3 else 0
        if target_len: s -= abs(d["audible_until"] - target_len) / max(target_len, 1) * 0.6
        out.append((round(s, 3), d))
    return sorted(out, key=lambda r: -r[0])

def transcribe(path, model="small", language=None):
    """Word timestamps via faster-whisper (pip install faster-whisper). Returns [{'w','start','end'}]."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise RuntimeError("Install faster-whisper (pip install faster-whisper) or provide the script / "
                           "read burned-in captions off a contact sheet.")
    m = WhisperModel(model, compute_type="int8")
    segs, _ = m.transcribe(path, word_timestamps=True, language=language, vad_filter=True)
    words = []
    for s in segs:
        for w in s.words:
            words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
    return words

def phrases_from_words(words, max_words=5, gap=0.35):
    """Group transcript words into caption phrases and pick a hero word (longest content word)."""
    stop = set("a an the and or but to of in on at for with is are was were be it you i we my your our that this".split())
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        brk = len(cur) >= max_words or w["w"].endswith((".", "?", "!", ",")) or \
              (i + 1 < len(words) and words[i + 1]["start"] - w["end"] > gap)
        if brk: out.append(cur); cur = []
    if cur: out.append(cur)
    caps = []
    for k, ph in enumerate(out):
        cands = [w for w in ph if w["w"].lower().strip(".,?!") not in stop] or ph
        hero = max(cands, key=lambda w: len(w["w"]))
        small = [[w["w"].lower(), "s", w["start"]] for w in ph if w is not hero]
        lines = ([small] if small else []) + [[[hero["w"].strip(",").capitalize(), "h", hero["start"]]]]
        end = out[k + 1][0]["start"] if k + 1 < len(out) else ph[-1]["end"] + 0.6
        caps.append({"style": "minimal", "start": ph[0]["start"], "end": end, "lines": lines})
    return caps

def _write_wav(path, y, sr=44100):
    y = y / max(1e-6, np.max(np.abs(y))) * 0.88
    w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()

def synth_beat(path, duration, bpm=125, drop=3.0, end=None, impacts=(), sr=44100):
    """Copyright-free beat: pad intro, riser, drop at `drop`, drums until `end`, sub booms at impacts."""
    T = duration; t = np.arange(int(sr * T)) / sr; BP = 60 / bpm; rng = np.random.default_rng(1)
    end = end or T - 2
    p = np.mod(t - drop, BP); q = np.mod(t - drop + BP / 2, BP)
    kick = np.sin(2 * np.pi * 50 * p + 7 * (1 - np.exp(-28 * p))) * np.exp(-7 * p)
    noise = rng.uniform(-1, 1, t.size)
    hat = noise * np.exp(-70 * q) * 0.16
    clap = noise * np.exp(-25 * np.mod(t - drop - BP, 2 * BP)) * 0.14 * (np.mod(t - drop, 2 * BP) >= BP)
    bass = np.sin(2 * np.pi * 55 * t) * 0.22 * np.exp(-3 * np.mod(t - drop, 2 * BP))
    pad = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(110, 1), (164.81, .7), (220, .5), (261.63, .35)]) * 0.07
    drums = (t >= drop) & (t < end)
    rise = np.where((t > drop - 1.5) & (t < drop), noise * ((t - drop + 1.5) / 1.5) ** 2 * 0.35, 0)
    y = pad + rise + drums * (0.9 * kick + hat + clap + bass)
    for ti in list(impacts) + [end]:
        x = np.clip(t - ti, 0, None)
        y += (t >= ti) * (1.1 * np.sin(2 * np.pi * 40 * x) * np.exp(-2.2 * x) + noise * np.exp(-9 * x) * 0.4)
    y *= np.clip(t / 1.0, 0, 1) * np.clip((T - t) / 2.0, 0, 1)
    _write_wav(path, np.tanh(1.4 * y) / np.tanh(1.4), sr)
    return {"b0": drop, "bp": BP, "bpm": bpm}

def hook_riser(path, dur=2.4, bp=0.48, sr=44100):
    tt = np.arange(int(sr * dur)) / sr; r = np.random.default_rng(3).uniform(-1, 1, tt.size)
    y = r * (tt / dur) ** 3 * 0.35 + np.sin(2 * np.pi * (60 + 140 * (tt / dur) ** 2) * tt) * 0.25 * (tt / dur)
    for k in np.arange(0, dur, bp): y += r * np.exp(-60 * np.clip(tt - k, 0, None)) * (tt >= k) * 0.2
    _write_wav(path, np.tanh(y), sr)
