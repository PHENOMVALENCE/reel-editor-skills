"""Clip analysis: probe, contact sheets, per-moment scoring (motion, sharpness, exposure, audio), best moments."""
import json, os, subprocess, numpy as np
from .config import run

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,width,height,r_frame_rate:stream_tags=rotate",
                        "-of", "json", path], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout); v = next((s for s in j["streams"] if s["codec_type"] == "video"), {})
    num, den = (v.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    fps = float(num) / max(1.0, float(den))
    ext = os.path.splitext(path)[1].lower()
    is_photo = ext in (".jpg", ".jpeg", ".png", ".webp", ".heic")
    return {"file": path, "photo": is_photo, "duration": float(j.get("format", {}).get("duration", 0) or 0),
            "width": v.get("width"), "height": v.get("height"), "fps": round(fps, 2),
            "audio": any(s["codec_type"] == "audio" for s in j["streams"]),
            "slowmo_ok": fps >= 50}

def contact_sheet(path, out, fps=2, cols=11, rows=4, width=130):
    font = ""
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]:
        if os.path.exists(f): font = f"fontfile={f}:"; break
    vf = (f"fps={fps},scale={width}:-1,drawtext={font}text='%{{pts\\:flt}}':fontsize=15:fontcolor=yellow:x=3:y=3,"
          f"tile={cols}x{rows}")
    run("ffmpeg", "-v", "error", "-y", "-i", path, "-vf", vf, "-frames:v", "1", out)
    return out

def _frames(path, fps=4, w=96, h=170):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    n = len(raw) // (w * h)
    return np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w).astype(np.float32)

def _audio_energy(path, fps):
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768; step = int(8000 / fps)
        return np.array([np.sqrt(np.mean(x[i:i + step] ** 2)) for i in range(0, len(x) - step, step)])
    except Exception:
        return np.zeros(1)

def score_clip(path, fps=4):
    """Per-sample metrics -> list of moments with a 0..100 score.
    motion: mean abs frame difference (action)  | sharpness: Laplacian variance (focus, not blurred)
    exposure: penalise too dark/blown           | audio: loudness peaks (crowd, kick, shout)"""
    info = probe(path)
    if info["photo"]:
        return info, [{"t": 0.0, "score": 60, "motion": 0, "sharp": 1, "exposure": 1, "tags": ["photo"]}]
    F = _frames(path, fps)
    if len(F) < 2: return info, []
    diff = np.r_[0, np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))]
    lap = np.array([np.var(f[1:-1, 1:-1] * 4 - f[:-2, 1:-1] - f[2:, 1:-1] - f[1:-1, :-2] - f[1:-1, 2:]) for f in F])
    mean = F.mean(axis=(1, 2))
    aud = _audio_energy(path, fps); aud = np.resize(aud, len(F)) if aud.size > 1 else np.zeros(len(F))
    def norm(v): v = np.asarray(v, float); r = np.ptp(v); return (v - v.min()) / r if r > 1e-6 else np.zeros_like(v)
    motion, sharp, loud = norm(diff), norm(np.log1p(lap)), norm(aud)
    expo = 1 - np.clip(np.abs(mean - 115) / 115, 0, 1)
    dead = (mean < 18) | (np.log1p(lap) < np.log1p(lap).max() * 0.35)
    score = 100 * (0.40 * motion + 0.30 * sharp + 0.15 * expo + 0.15 * loud) * (~dead)
    # camera shake / whip-pan: whole-frame change (border moves as much as centre) + soft focus
    h, w = F.shape[1:]
    border = np.r_[0, np.abs(np.diff(F[:, :, : w // 6], axis=0)).mean(axis=(1, 2))]
    centre = np.r_[0, np.abs(np.diff(F[:, h // 4: 3 * h // 4, w // 4: 3 * w // 4], axis=0)).mean(axis=(1, 2))]
    shaky = (motion > 0.55) & ((border > centre * 0.9) | (sharp < 0.35))
    score = score * np.where(shaky, 0.45, 1.0)
    n = len(F); dur = n / fps
    tail = np.array([(i / fps > dur - 1.5) or (i / fps < 0.4) for i in range(n)])   # messy heads/tails
    score = score * np.where(tail, 0.7, 1.0)
    moments = []
    for i in range(len(F)):
        tags = ["shaky"] if shaky[i] else []
        if motion[i] > 0.7: tags.append("impact")
        if sharp[i] > 0.75 and motion[i] < 0.4: tags.append("hero")
        if expo[i] < 0.35: tags.append("bad_exposure")
        if dead[i]: tags.append("dead")
        moments.append({"t": round(i / fps, 2), "score": round(float(score[i]), 1), "motion": round(float(motion[i]), 2),
                        "sharp": round(float(sharp[i]), 2), "exposure": round(float(expo[i]), 2), "tags": tags})
    return info, moments

def best_moments(moments, n=5, min_gap=1.0, length=1.5):
    """Peak-pick the top-n windows, at least min_gap apart. Returns [{'t_in','t_out','score','tags'}]."""
    picked = []
    for m in sorted(moments, key=lambda m: -m["score"]):
        if "dead" in m["tags"]: continue
        if all(abs(m["t"] - p["t"]) >= min_gap for p in picked): picked.append(m)
        if len(picked) >= n: break
    return [{"t_in": round(max(0, p["t"] - length * 0.4), 2), "t_out": round(p["t"] + length * 0.6, 2),
             "peak": p["t"], "score": p["score"], "tags": p["tags"]} for p in sorted(picked, key=lambda p: p["t"])]

def usable_range(moments):
    """Trim dead heads/tails (black openings, phone-on-the-ground endings)."""
    good = [m["t"] for m in moments if "dead" not in m["tags"]]
    return (good[0], good[-1]) if good else (0, 0)

def analyze(paths, out_json=None, sheets_dir=None, n=5):
    """Full report across clips: info, usable range, top moments, overall rank (compare/size up)."""
    report = []
    for p in paths:
        info, ms = score_clip(p)
        if sheets_dir and not info["photo"]:
            os.makedirs(sheets_dir, exist_ok=True)
            contact_sheet(p, os.path.join(sheets_dir, os.path.splitext(os.path.basename(p))[0] + "_sheet.jpg"))
        top = best_moments(ms, n=n)
        overall = round(float(np.mean([t["score"] for t in top])) if top else 0, 1)
        if info.get("slowmo_ok"): overall += 5
        if (info.get("height") or 0) >= 1080: overall += 5
        report.append({"info": info, "usable": usable_range(ms) if ms else None, "top_moments": top,
                       "overall": overall})
    report.sort(key=lambda r: -r["overall"])
    if out_json:
        with open(out_json, "w") as f: json.dump(report, f, indent=2)
    return report
