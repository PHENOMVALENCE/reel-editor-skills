"""Source media cache: extract graded frames at native fps, look them up by source time (enables speed ramps)."""
import os, glob, hashlib, functools
from PIL import Image
from .config import W, H, FPS, FILL, GRADES, run
from .fx import blur_region

PHOTO_EXT = (".jpg", ".jpeg", ".png", ".webp")

class Source:
    def __init__(self, path, cache_dir, grade="house", fps=None, t_in=0.0, t_out=None, kenburns="in", blur=None):
        self.path, self.grade, self.kenburns = path, grade, kenburns
        self.photo = path.lower().endswith(PHOTO_EXT)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Source not found: {path} (paths in a timeline are relative to the timeline file)")
        from .analyze import probe
        info = probe(path)
        self.native = info["fps"] if not self.photo else FPS
        self.fps = fps or (60 if self.native >= 50 else FPS)
        self.t_in = float(t_in); self.t_out = t_out
        self.blur = blur or []          # [[x0,y0,x1,y1,src_t0,src_t1], ...] in 1080x1920 pixels
        key = hashlib.md5(f"{path}|{grade}|{self.fps}|{t_in}|{t_out}|{kenburns}".encode()).hexdigest()[:10]
        self.dir = os.path.join(cache_dir, key)
        if not glob.glob(os.path.join(self.dir, "*.jpg")): self._extract()
        self.frames = sorted(glob.glob(os.path.join(self.dir, "*.jpg")))

    def _extract(self):
        os.makedirs(self.dir, exist_ok=True)
        g = GRADES.get(self.grade, self.grade)
        if self.photo:
            dur = float(self.t_out or 4.0)
            z = "1+0.004*on" if self.kenburns == "in" else "1.2-0.004*on" if self.kenburns == "out" else "1.05"
            vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
                  f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},{g}")
            run("ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(dur), "-i", self.path, "-vf", vf,
                "-q:v", "2", os.path.join(self.dir, "%05d.jpg"))
        else:
            args = ["ffmpeg", "-v", "error", "-y", "-ss", str(self.t_in)]
            if self.t_out: args += ["-t", str(float(self.t_out) - self.t_in)]
            args += ["-i", self.path, "-vf", f"fps={self.fps},{FILL},{g}", "-q:v", "2", os.path.join(self.dir, "%05d.jpg")]
            run(*args)

    def frame(self, src_t):
        """src_t in ORIGINAL clip seconds."""
        i = int((src_t - (0 if self.photo else self.t_in)) * (FPS if self.photo else self.fps))
        i = max(0, min(len(self.frames) - 1, i))
        im = _open(self.frames[i])
        for b in self.blur:
            if len(b) < 6 or b[4] <= src_t < b[5]: im = blur_region(im, tuple(int(v) for v in b[:4]))
        return im

@functools.lru_cache(maxsize=96)
def _open(p): return Image.open(p).convert("RGB")

class Library:
    def __init__(self, cache_dir, grade="house"):
        self.cache, self.grade, self.items = cache_dir, grade, {}
    def get(self, path, **kw):
        key = (path, tuple(sorted((k, str(v)) for k, v in kw.items())))
        if key not in self.items:
            self.items[key] = Source(path, self.cache, grade=kw.pop("grade", self.grade), **kw)
        return self.items[key]
