"""Virtual camera: get many angles / shot sizes / camera moves out of ONE clip.

A single high-res take can be 're-shot' in post:
  shot sizes  : wide, full, medium, medium_close, closeup, ecu          (crop around the subject)
  angles      : eye, low, high, dutch, (mirror)                        (keystone / roll / flip)
  moves       : static, dolly_in, dolly_out, push_slow, pull_slow, track_left, track_right,
                tilt_up, tilt_down, crane_up, crane_down, orbit_left, orbit_right, handheld, whip
All of it is one perspective warp per frame (cv2.warpPerspective, uint8) from a source quad.

Subject position comes from face tracking (`track()`, Haar cascade, smoothed) or a fixed [x, y].
Quality budget: a crop of zoom z needs ~z x the output resolution to stay sharp. 4K -> 1080 gives ~2x
clean; 1080p sources get soft past ~1.5x (fine for fast cuts, avoid long ECU holds).
"""
import json, math, os, subprocess, functools
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CASCADE = os.path.join(HERE, "data", "haarcascade_frontalface_default.xml")

# ------------------------------------------------------------------ shot sizes ------------------
# zoom relative to the full frame, and where the face should sit vertically in the output (0..1)
SHOTS = {
    "wide":         {"zoom": 1.00, "face_y": None},   # whole frame (no reframe)
    "full":         {"zoom": 1.15, "face_y": 0.22},   # head to toe, a little air
    "medium":       {"zoom": 1.70, "face_y": 0.30},   # waist up
    "medium_close": {"zoom": 2.20, "face_y": 0.34},   # chest up
    "closeup":      {"zoom": 3.00, "face_y": 0.40},   # head and shoulders
    "ecu":          {"zoom": 5.50, "face_y": 0.45},   # eyes / detail
}
SHOT_LABELS = {"wide": "WIDE SHOT", "full": "FULL BODY", "medium": "MEDIUM SHOT", "medium_close": "MEDIUM CLOSE UP",
               "closeup": "CLOSE UP", "ecu": "EXTREME CLOSE UP"}

# ------------------------------------------------------------------ face tracking ---------------
def track(path, out_json=None, fps=6, smooth=0.6):
    """Detect the main face over time. Returns {fps, w, h, points:[[t, x, y, size], ...]} in 0..1 units.
    Gaps are filled by interpolation; positions smoothed (EMA) so reframes don't jitter."""
    from .analyze import probe
    info = probe(path)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale=360:-2,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    # frame size after scale (keep aspect; rotation handled by ffmpeg autorotate)
    probe_out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=360:-2", "-frames:v", "1",
                                "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    w = 360; h = len(probe_out) // w
    n = len(raw) // (w * h)
    frames = np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w)
    det = cv2.CascadeClassifier(CASCADE)
    hog = cv2.HOGDescriptor(); hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    pts = []
    for i, f in enumerate(frames):
        eq = cv2.equalizeHist(f)
        faces = det.detectMultiScale(eq, scaleFactor=1.1, minNeighbors=6, minSize=(int(w * 0.07), int(w * 0.07)))
        if len(faces):
            x, y, fw, fh = max(faces, key=lambda r: r[2] * r[3])
            pts.append([i / fps, (x + fw / 2) / w, (y + fh / 2) / h, fh / h]); continue
        # fallback: full-body person detector -> head is ~ the top 12% of the body box
        bodies, weights = hog.detectMultiScale(eq, winStride=(8, 8), padding=(8, 8), scale=1.05)
        if len(bodies):
            j = int(np.argmax([b[2] * b[3] * (float(wt) if np.ndim(wt) == 0 else float(wt[0])) for b, wt in zip(bodies, weights)]))
            x, y, bw, bh = bodies[j]
            pts.append([i / fps, (x + bw / 2) / w, (y + bh * 0.14) / h, bh * 0.13 / h]); continue
        pts.append([i / fps, None, None, None])
    good = [p for p in pts if p[1] is not None]
    if len(good) >= 3:   # reject outliers (false hits like logos): far from the median track
        mx = float(np.median([p[1] for p in good])); my = float(np.median([p[2] for p in good]))
        keep = [p for p in good if abs(p[1] - mx) < 0.25 and abs(p[2] - my) < 0.2]
        for p in pts:
            if p[1] is not None and p not in keep: p[1] = p[2] = p[3] = None
        good = keep
    if not good:
        res = {"fps": fps, "w": info["width"], "h": info["height"], "points": [], "found": False}
    else:
        ts = np.array([p[0] for p in pts]); gt = np.array([p[0] for p in good])
        cols = [np.interp(ts, gt, np.array([p[k] for p in good])) for k in (1, 2, 3)]
        sm = []
        prev = None
        for i in range(len(ts)):
            cur = np.array([cols[0][i], cols[1][i], cols[2][i]])
            prev = cur if prev is None else prev * smooth + cur * (1 - smooth)
            sm.append([round(float(ts[i]), 3)] + [round(float(v), 4) for v in prev])
        res = {"fps": fps, "w": info["width"], "h": info["height"], "points": sm, "found": True,
               "coverage": round(len(good) / len(pts), 2)}
    if out_json:
        with open(out_json, "w") as fh: json.dump(res, fh)
    return res

@functools.lru_cache(maxsize=16)
def load_track(path):
    with open(path) as f: return json.load(f)

def subject_from_keys(keys, t):
    """Manual subject keyframes [[t, x, y], ...] (source seconds) -> (x, y, size), linear in between."""
    keys = sorted(keys); ts = [k[0] for k in keys]
    if t <= ts[0]: k = keys[0]
    elif t >= ts[-1]: k = keys[-1]
    else:
        i = int(np.searchsorted(ts, t)); a, b = keys[i - 1], keys[i]; u = (t - a[0]) / max(1e-6, b[0] - a[0])
        return (a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, 0.12)
    return (k[1], k[2], 0.12)

def subject_at(trk, t, default=(0.5, 0.33, 0.12)):
    pts = trk.get("points") if trk else None
    if not pts: return default
    ts = [p[0] for p in pts]
    i = int(np.clip(np.searchsorted(ts, t), 1, len(pts) - 1))
    a, b = pts[i - 1], pts[i]; k = 0 if b[0] == a[0] else np.clip((t - a[0]) / (b[0] - a[0]), 0, 1)
    return tuple(a[j] + (b[j] - a[j]) * k for j in (1, 2, 3))

# ------------------------------------------------------------------ moves ------------------------
def _ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def move_params(move, u, amount=1.0, t=0.0):
    """Return (dzoom_mult, dx, dy, roll_deg, keystone, yaw) offsets for a move at progress u (0..1).
    dx/dy in output-frame fractions; keystone >0 = low angle look, <0 = high angle; yaw = orbit skew."""
    e = _ease(u); a = amount
    z, dx, dy, roll, ks, yaw = 1.0, 0.0, 0.0, 0.0, 0.0, 0.0
    if move == "dolly_in":     z = 1 + 0.45 * a * e
    elif move == "dolly_out":  z = 1 + 0.45 * a * (1 - e)
    elif move == "push_slow":  z = 1 + 0.08 * a * u
    elif move == "pull_slow":  z = 1 + 0.08 * a * (1 - u)
    elif move == "track_left":  dx = 0.12 * a * (e - 0.5)
    elif move == "track_right": dx = -0.12 * a * (e - 0.5)
    elif move == "tilt_up":    dy = 0.12 * a * (0.5 - e)
    elif move == "tilt_down":  dy = -0.12 * a * (0.5 - e)
    elif move == "crane_up":   dy = 0.14 * a * (0.5 - e); z = 1 + 0.12 * a * e; ks = -0.06 * a * e
    elif move == "crane_down": dy = -0.14 * a * (0.5 - e); z = 1 + 0.12 * a * (1 - e); ks = 0.06 * a * e
    elif move in ("orbit_left", "orbit_right"):
        s = 1 if move == "orbit_left" else -1
        dx = s * 0.10 * a * (e - 0.5); yaw = s * 0.10 * a * (e - 0.5); roll = s * 2.0 * a * (e - 0.5); z = 1.08
    elif move == "handheld":
        dx = 0.006 * a * (math.sin(t * 2.1) + 0.5 * math.sin(t * 5.3)); dy = 0.006 * a * (math.sin(t * 1.7 + 1) + 0.5 * math.sin(t * 4.1))
        roll = 0.6 * a * math.sin(t * 1.3); z = 1.04
    elif move == "whip":       dx = 0.6 * a * (e ** 3)
    return z, dx, dy, roll, ks, yaw

ANGLES = {   # (keystone, roll)  keystone>0 => camera low looking up (subject looms); <0 => high looking down
    "eye": (0.0, 0.0), "low": (0.16, 0.0), "high": (-0.16, 0.0), "dutch": (0.0, 18.0), "dutch_left": (0.0, -18.0),
    "worm": (0.28, 0.0), "bird": (-0.28, 0.0),
}

# ------------------------------------------------------------------ the warp ---------------------
def camera(img, cam, t_local, dur, subject, out_w=1080, out_h=1920):
    """img: PIL (already W x H, graded). cam: {shot, angle, move, amount, roll, mirror, offset:[dx,dy]}.
    subject: (x, y, size) 0..1 of the face. Returns PIL."""
    src = np.asarray(img.convert("RGB")); h, w = src.shape[:2]
    shot = SHOTS.get(cam.get("shot", "wide"), SHOTS["wide"])
    zoom = cam.get("zoom", shot["zoom"])
    u = 0 if dur <= 0 else t_local / dur
    mz, mdx, mdy, mroll, mks, myaw = move_params(cam.get("move", "static"), u, cam.get("amount", 1.0), t_local)
    ks, roll = ANGLES.get(cam.get("angle", "eye"), (0, 0))
    roll += cam.get("roll", 0.0) + mroll; ks += cam.get("keystone", 0.0) + mks
    z = max(1.0, zoom * mz * (1 + abs(ks) * 0.6) * (1 + abs(math.sin(math.radians(roll))) * 0.9))
    sx, sy = subject[0] * w, subject[1] * h
    cw, ch = w / z, h / z
    if shot["face_y"] is None and "zoom" not in cam:
        cx, cy = w / 2, h / 2
        cx = cx + (sx - cx) * min(1, (z - 1) * 1.5)           # drift toward subject as we zoom
        cy = cy + (sy - cy) * min(1, (z - 1) * 1.5)
    else:
        cx = sx; cy = sy + ch * (0.5 - (shot["face_y"] or 0.35))
    off = cam.get("offset", [0, 0])
    cx += (mdx + off[0]) * cw; cy += (mdy + off[1]) * ch
    # source quad (tl, tr, br, bl) around (cx, cy), then keystone + yaw + roll
    hw, hh = cw / 2, ch / 2
    # keystone: low angle (ks>0) -> verticals converge toward the top: sample a WIDER strip at the top
    top_s, bot_s = 1 + ks * 0.5, 1 - ks * 0.5
    if max(top_s, bot_s) > 1:                       # keep inside the frame: shrink the whole quad
        top_s, bot_s = top_s / max(top_s, bot_s), bot_s / max(top_s, bot_s)
        hw, hh = hw * 1.0, hh * 1.0
    quad = np.array([[-hw * top_s - myaw * cw, -hh], [hw * top_s - myaw * cw, -hh],
                     [hw * bot_s + myaw * cw, hh], [-hw * bot_s + myaw * cw, hh]], np.float32)
    r = math.radians(roll); R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]], np.float32)
    quad = quad @ R.T + np.array([cx, cy], np.float32)
    # keep the quad inside the source (shift if it pokes out)
    for k in range(2):
        lo, hi = quad[:, k].min(), quad[:, k].max(); lim = w if k == 0 else h
        if lo < 0: quad[:, k] -= lo
        if hi > lim: quad[:, k] -= (hi - lim)
    dst = np.array([[0, 0], [out_w, 0], [out_w, out_h], [0, out_h]], np.float32)
    M = cv2.getPerspectiveTransform(dst, quad)
    out = cv2.warpPerspective(src, M, (out_w, out_h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                              borderMode=cv2.BORDER_REFLECT)
    if z > 1.4:   # light sharpen on punched-in crops
        blur = cv2.GaussianBlur(out, (0, 0), 1.2); out = cv2.addWeighted(out, 1.35, blur, -0.35, 0)
    if cam.get("mirror"): out = cv2.flip(out, 1)
    return Image.fromarray(out)

def coverage_plan(duration, beat=None, pattern=("medium", "closeup", "wide", "medium_close", "closeup", "medium")):
    """A/B/C 'virtual multicam' plan for a talking clip: alternate shot sizes every phrase/beat-group."""
    step = (beat * 4) if beat else 2.5
    out, t, i = [], 0.0, 0
    while t < duration - 0.3:
        e = min(duration, t + step); out.append({"start": round(t, 3), "end": round(e, 3), "shot": pattern[i % len(pattern)]})
        t = e; i += 1
    return out
