"""Timeline (JSON) -> finished reel. See docs/14-pipeline-architecture.md for the full schema."""
import json, os, math, subprocess, sys
import numpy as np
from PIL import Image, ImageEnhance
from .config import W, H, FPS, hex2rgb
from .ease import Beats, clamp, ease_out, decay, speed_curve, last_event
from . import fx, text
from .sources import Library

STYLE_DEFAULTS = {
    "minimal": {"accent": "pink", "grade": "house", "cut_fx": {"settle": 1.06, "flash": 0.35, "chroma": 18, "frames": 3},
                "pulse": 0.02, "punch": 0.07, "grain": 0},
    "teaser":  {"accent": "red", "grade": "teaser", "cut_fx": {"settle": 1.08, "flash": 0.75, "chroma": 0, "frames": 3},
                "pulse": 0.04, "punch": 0.0, "grain": 10},
    "hype":    {"accent": "red", "grade": "hype", "cut_fx": {"settle": 1.06, "flash": 0.55, "chroma": 0, "frames": 2},
                "pulse": 0.035, "punch": 0.0, "grain": 0},
    "worship": {"accent": "gold", "grade": "worship", "cut_fx": {"settle": 1.03, "flash": 0.0, "chroma": 0, "frames": 0},
                "pulse": 0.0, "punch": 0.04, "grain": 0},
    "talking": {"accent": "pink", "grade": "house", "cut_fx": {"settle": 1.0, "flash": 0.0, "chroma": 0, "frames": 0},
                "pulse": 0.0, "punch": 0.06, "grain": 0},
}

class Timeline:
    def __init__(self, spec, base_dir="."):
        self.s = spec; self.base = base_dir
        st = STYLE_DEFAULTS.get(spec.get("style", "minimal"), STYLE_DEFAULTS["minimal"])
        self.opt = {**st, **spec.get("options", {})}
        self.accent = hex2rgb(spec.get("accent", self.opt["accent"]))
        b = spec.get("beats") or {}
        self.beats = Beats(b.get("b0", 0), b.get("bp", 0.5))
        T = self.beats.t
        self.duration = T(spec["duration"])
        self.lib = Library(os.path.join(base_dir, spec.get("cache", ".reelkit_cache")), spec.get("grade", self.opt["grade"]))
        self.segments = []
        for seg in spec["segments"]:
            seg = dict(seg); seg["start"], seg["end"] = T(seg["start"]), T(seg["end"])
            self.segments.append(seg)
        self.segments.sort(key=lambda s: s["start"])
        self.captions = []
        for c in spec.get("captions", []):
            c = json.loads(json.dumps(c).replace('"b:', '"b:'))   # copy
            self._resolve_caption_times(c); self.captions.append(c)
        self.fx = [self._resolve(f) for f in spec.get("fx", [])]
        self.hero = text.hero_times(self.captions)
        self.beat_list = self.beats.list(self.duration) if spec.get("beats") else []
        self.cut_times = [s["start"] for s in self.segments if s.get("type") in ("clip", "photo") and s["start"] > 0
                          and s.get("cut_fx", True)]

    def _p(self, p): return p if os.path.isabs(p) else os.path.join(self.base, p)

    def _resolve(self, f):
        f = dict(f)
        for k in ("at", "start", "end"):
            if k in f: f[k] = self.beats.t(f[k])
        return f

    def _resolve_caption_times(self, c):
        T = self.beats.t
        for k in ("start", "end"):
            if k in c: c[k] = T(c[k])
        if "lines" in c and c.get("style", "minimal") == "minimal":
            for ln in c["lines"]:
                for w in ln: w[2] = T(w[2])
        if "words" in c:
            for w in c["words"]:
                w[1] = T(w[1])
                if len(w) > 2: w[2] = T(w[2])
        if c.get("style") == "stack":
            for ln in c["lines"]:
                for w in ln["words"]: w[1] = T(w[1])
        if "start" not in c:   # infer from words
            ts = [w[1] for w in c.get("words", [])] or [w[2] for ln in c.get("lines", []) for w in ln]
            c["start"] = min(ts); c["end"] = c.get("end", self.duration)

    # ------------------------------------------------------------------ frame -------
    def seg_at(self, t):
        cur = None
        for s in self.segments:
            if s["start"] <= t + 1e-6 < s["end"]: cur = s
        return cur

    def src(self, seg, path=None):
        p = self._p(path or seg["src"])
        kw = {}
        if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            kw["t_out"] = max(4.0, seg["end"] - seg["start"] + 1); kw["kenburns"] = seg.get("kenburns", "in")
        if seg.get("blur"): kw["blur"] = seg["blur"]
        if seg.get("grade"): kw["grade"] = seg["grade"]
        return self.lib.get(p, **kw)

    def base_frame(self, seg, t):
        if seg is None or seg["type"] == "card":
            col = hex2rgb(seg.get("color", "black")) if seg else (8, 8, 10)
            return Image.new("RGB", (W, H), col)
        tl = t - seg["start"]; dur = seg["end"] - seg["start"]
        if seg["type"] in ("clip", "photo"):
            a, b = seg.get("in", 0.0), seg.get("out", seg.get("in", 0.0) + dur)
            st = a + (b - a) * speed_curve(seg.get("curve", "lin"), tl / dur)
            im = self.src(seg).frame(st)
        elif seg["type"] == "strobe":
            steps = seg.get("steps", [[seg["end"], self.beats.bp / 2]])
            cuts, tt = [], seg["start"]
            for until, step in steps:
                until = self.beats.t(until)
                while tt < until - 1e-6 and tt < seg["end"] - 0.05: cuts.append(tt); tt += step
            i = max(j for j, c in enumerate(cuts) if c <= t + 1e-6)
            p, st = seg["sources"][i % len(seg["sources"])]
            im = self.src(seg, p).frame(st + (t - cuts[i]))
            if i % 2 and seg.get("alt_bw", True): im = fx.bw(im)
            im = fx.zoom(im, 1.1 + 0.015 * i)
            k = 1 - clamp((t - cuts[i]) * FPS / 2)
            im = fx.chroma(im, seg.get("chroma", 14) * k)
            im = fx.flash(im, seg.get("flash", 0.6) * k).convert("RGB")
            return im
        elif seg["type"] == "glimpses":
            for g in seg["items"]:
                gs, ln, p, st = self.beats.t(g[0]), g[1], g[2], g[3]
                if gs <= t < gs + ln:
                    gl = t - gs
                    im = self.src(seg, p).frame(st + gl * 0.6)
                    im = fx.brightness(fx.saturation(im, seg.get("saturation", 0.55)), seg.get("brightness", 0.75))
                    im = fx.zoom(im, 1.14 - 0.1 * ease_out(gl / ln))
                    if gl < 2 / FPS: im = fx.flash(im, 0.85 * (1 - gl * FPS / 2)).convert("RGB")
                    return im
            return Image.new("RGB", (W, H), (6, 6, 8))
        else:
            raise ValueError(f"unknown segment type {seg['type']}")
        if seg.get("camera"):
            from .reframe import camera, subject_at, load_track, track, SHOTS, subject_from_keys
            cam = seg["camera"]; subj = cam.get("subject", self.s.get("subject_track") or self.s.get("subject", [0.5, 0.33]))
            if subj == "track" or isinstance(subj, str):
                tp = subj if (isinstance(subj, str) and subj.endswith(".json")) else os.path.join(
                    self.lib.cache, "track_" + os.path.basename(seg["src"]) + ".json")
                tp = self._p(tp) if not os.path.isabs(tp) else tp
                if not os.path.exists(tp): track(self._p(seg["src"]), tp)
                subj3 = subject_at(load_track(tp), st)
            elif isinstance(subj[0], (list, tuple)):          # keyframes [[t, x, y], ...] in source seconds
                subj3 = subject_from_keys(subj, st)
            else:
                subj3 = (subj[0], subj[1], 0.12)
            im = camera(im, cam, tl, dur, subj3)
            fy = SHOTS.get(cam.get("shot", "wide"), {}).get("face_y")
            seg_light_center = [0.5, fy] if fy else [subj3[0], subj3[1]]
        else:
            seg_light_center = None
        if seg.get("light"):
            from .light import relight
            L = seg["light"]; L = {"look": L} if isinstance(L, str) else L
            im = relight(im, L["look"], L.get("strength", 1.0), L.get("center", seg_light_center or self.s.get("subject", [0.5, 0.33])),
                         L.get("auto", True))
        if seg.get("brightness", 1) != 1: im = fx.brightness(im, seg["brightness"])
        if seg.get("saturation", 1) != 1: im = fx.saturation(im, seg["saturation"])
        if seg.get("bw"): im = fx.bw(im)
        return im

    def frame(self, n):
        t = n / FPS; o = self.opt
        seg = self.seg_at(t)
        im = self.base_frame(seg, t)
        # ---- virtual camera
        z = 1.0
        if seg and seg["type"] in ("clip", "photo"):
            tl = t - seg["start"]; dur = seg["end"] - seg["start"]
            if "zoom" in seg: z *= seg["zoom"][0] + (seg["zoom"][1] - seg["zoom"][0]) * tl / dur
            cf = o["cut_fx"]
            if seg.get("cut_fx", True) and seg["start"] > 0: z *= cf["settle"] - (cf["settle"] - 1) * ease_out(tl / 0.22)
            if o["pulse"] and self.beat_list and seg.get("pulse", True):
                lb = last_event(self.beat_list, t)
                if lb is not None: z *= 1 + o["pulse"] * decay(t - lb, 10)
        if o["punch"] and seg and seg["type"] in ("clip", "photo"):
            lh = last_event(self.hero, t)
            if lh is not None: z *= 1 + o["punch"] * decay(t - lh, 5)
        dx = dy = 0.0
        for f in self.fx:
            if f["type"] == "shake":
                a, b = fx.shake_offset(t, f["at"], f.get("dur", 0.3), f.get("amp", 24)); dx += a; dy += b
        im = fx.zoom(im, z, dx=dx, dy=dy)
        # ---- under-text effects
        for f in self.fx:
            ty = f["type"]
            if ty == "chroma" and f["at"] <= t < f["at"] + f.get("dur", 0.2):
                im = fx.chroma(im, f.get("px", 20) * (1 - (t - f["at"]) / f.get("dur", 0.2)))
            elif ty == "overlay" and f["start"] <= t < f["end"]:
                a = f.get("alpha", 0.65)
                if "alpha_to" in f: a += (f["alpha_to"] - a) * (t - f["start"]) / (f["end"] - f["start"])
                im = fx.flash(im, a, hex2rgb(f.get("color", "black"))).convert("RGB")
            elif ty == "glitch" and f["at"] <= t < f["at"] + f.get("dur", 0.15):
                im = fx.glitch_slices(im)
            elif ty == "light_leak" and f["start"] <= t < f["end"]:
                im = fx.light_leak(im, (t - f["start"]) / (f["end"] - f["start"]), hex2rgb(f.get("color", "gold")), f.get("strength", 0.45))
            elif ty == "bloom" and f["start"] <= t < f["end"]:
                im = fx.bloom(im, f.get("strength", 0.35))
            elif ty == "darken_ramp" and f["start"] <= t < f["end"]:
                im = fx.vignette_ramp(im, (t - f["start"]) / (f["end"] - f["start"]), f.get("max", 110)).convert("RGB")
            elif ty == "dissolve" and f["start"] <= t < f["end"]:
                prev = self.seg_at(f["start"] - 1e-3)
                if prev: im = fx.dissolve(self.base_frame(prev, t), im, (t - f["start"]) / (f["end"] - f["start"]))
        # cut flash + chroma
        cf = o["cut_fx"]
        lc = last_event(self.cut_times, t)
        if lc is not None and cf["frames"] and t - lc < cf["frames"] / FPS:
            k = 1 - (t - lc) * FPS / cf["frames"]
            im = fx.chroma(im, cf["chroma"] * k); im = fx.flash(im, cf["flash"] * k).convert("RGB")
        img = im.convert("RGBA")
        # ---- captions
        for c in self.captions: text.draw_caption(img, c, t, self.accent)
        # ---- over-text effects
        for f in self.fx:
            ty = f["type"]
            if ty == "flash" and f["at"] <= t < f["at"] + f.get("dur", 0.1):
                img = fx.flash(img, f.get("alpha", 0.8) * (1 - (t - f["at"]) / f.get("dur", 0.1)), hex2rgb(f.get("color", "white")))
            elif ty == "fade" and f["start"] <= t < f["end"]:
                k = (t - f["start"]) / (f["end"] - f["start"])
                k = k if f.get("direction", "out") == "out" else 1 - k
                img = fx.flash(img, k, hex2rgb(f.get("color", "black")))
            elif ty == "whip" and f["start"] <= t < f["end"]:
                img = fx.whip(img, (t - f["start"]) / (f["end"] - f["start"]), hex2rgb(f.get("color", [255, 200, 220]))).convert("RGBA")
        g = o.get("grain", 0)
        for f in self.fx:
            if f["type"] == "grain" and f["start"] <= t < f["end"]: g = f.get("amt", 12)
        out = img.convert("RGB")
        if g: out = fx.grain(out, g)
        return out

    # ------------------------------------------------------------------ audio -------
    def audio_args(self, first_input_index=1):
        a = self.s.get("audio") or {}
        tracks = a.get("tracks", [])
        if not tracks: return [], [], None
        ins, chains = [], []
        for i, tr in enumerate(tracks):
            if tr.get("start"): ins += ["-ss", str(tr["start"])]
            ins += ["-i", self._p(tr["file"])]
            d = int(float(tr.get("delay", 0)) * 1000)
            chains.append(f"[{first_input_index + i}:a]aformat=channel_layouts=stereo,adelay={d}|{d},volume={tr.get('volume', 1)}[a{i}]")
        mix = "".join(f"[a{i}]" for i in range(len(tracks)))
        post = f"amix=inputs={len(tracks)}:normalize=0"
        if a.get("loudnorm", True): post += ",loudnorm=I=-14:TP=-1:LRA=11"
        fo = a.get("fade_out", 1.2)
        post += f",afade=t=out:st={max(0, self.duration - fo)}:d={fo}"
        fc = ";".join(chains) + f";{mix}{post}[aout]"
        return ins, ["-filter_complex", fc, "-map", "0:v", "-map", "[aout]"], fc

    def render(self, out=None, preview=None):
        out = self._p(out or self.s.get("output", "reel.mp4"))
        if preview:   # list of seconds -> stills tiled into one contact image
            ims = [self.frame(int(float(ts) * FPS)).resize((270, 480)) for ts in preview]
            cols = min(6, len(ims)); rows = math.ceil(len(ims) / cols)
            sheet = Image.new("RGB", (270 * cols, 480 * rows))
            for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
            p = os.path.splitext(out)[0] + "_preview.jpg"; sheet.save(p, quality=88); return p
        N = int(round(self.duration * FPS))
        ain, amap, _ = self.audio_args()
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
               "-i", "-", *ain, *(amap or ["-map", "0:v"]), "-t", str(self.duration),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p"]
        if ain: cmd += ["-c:a", "aac", "-b:a", "192k"]
        cmd += ["-movflags", "+faststart", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for n in range(N):
            p.stdin.write(self.frame(n).tobytes())
            if n % 60 == 0: print(f"\r  rendering {n}/{N}", end="", file=sys.stderr)
        p.stdin.close(); p.wait(); print(f"\r  rendered {out}        ", file=sys.stderr)
        return out

def load(path):
    with open(path) as f: spec = json.load(f)
    return Timeline(spec, os.path.dirname(os.path.abspath(path)))
