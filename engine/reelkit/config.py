"""Global settings: canvas, fonts, colours, grades."""
import os, glob, subprocess, functools

W, H, FPS = 1080, 1920, 30

COLORS = {
    "white": (255, 255, 255),
    "black": (8, 8, 10),
    "pink": (255, 46, 110),     # Minimal Pro accent  #FF2E6E
    "red": (232, 44, 56),       # Hype / sport accent #E82C38
    "gold": (233, 180, 76),     # Church accent       #E9B44C
}

def hex2rgb(h):
    if isinstance(h, (list, tuple)): return tuple(h)
    if h in COLORS: return COLORS[h]
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

GRADES = {
    "house":   "eq=contrast=1.1:saturation=1.15:gamma=0.97,colorbalance=rs=0.03:bs=-0.02,vignette=PI/5",
    "teaser":  "eq=contrast=1.1:saturation=0.8:gamma=0.95:brightness=-0.03,colorbalance=rs=0.02:bs=0.01,vignette=PI/4",
    "hype":    "eq=contrast=1.18:saturation=1.3,vignette=PI/5",
    "worship": "eq=contrast=1.05:saturation=1.08,colorbalance=rs=0.05:gs=0.01:bs=-0.04:rh=0.04:bh=-0.03,vignette=PI/6",
    "cinematic": "colorbalance=rs=-0.05:bs=0.08:rh=0.08:bh=-0.06,eq=contrast=1.12:saturation=1.05,vignette=PI/5",
    "none":    "null",
}

FILL = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.6"

# ---- fonts: repo fonts/ first, then system ----
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT_DIRS = [os.path.join(REPO, "fonts"), "/usr/share/fonts", "/usr/local/share/fonts",
             os.path.expanduser("~/.fonts"), os.path.expanduser("~/Library/Fonts"), "/Library/Fonts",
             "C:/Windows/Fonts"]
FONT_FILES = {
    "hero": ["ArchivoBlack-Regular.ttf"],
    "small": ["Montserrat[wght].ttf", "Montserrat-SemiBold.ttf", "Montserrat-VariableFont_wght.ttf"],
    "italic": ["Lora-Italic-Variable.ttf", "Lora-Italic[wght].ttf", "Lora-BoldItalic.ttf"],
    "impact": ["Anton-Regular.ttf"],
    "condensed": ["BebasNeue-Regular.ttf", "Oswald[wght].ttf", "Anton-Regular.ttf"],
    "quote": ["Inter-Bold.otf", "Inter[opsz,wght].ttf", "Inter-Bold.ttf"],
    "ui": ["Inter-Bold.otf", "Inter-Bold.ttf", "Inter[opsz,wght].ttf", "DejaVuSans-Bold.ttf"],
    "thin": ["Inter-ExtraLight.otf", "Inter-ExtraLight.ttf", "Inter[opsz,wght].ttf", "Montserrat[wght].ttf", "DejaVuSans.ttf"],
}
FALLBACK = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"]

@functools.lru_cache(maxsize=None)
def font_path(role):
    for name in FONT_FILES.get(role, []) + FALLBACK:
        for d in FONT_DIRS:
            if not os.path.isdir(d): continue
            hits = glob.glob(os.path.join(d, "**", name), recursive=True)
            if hits: return hits[0]
    raise FileNotFoundError(f"No font for role '{role}'. Run scripts/setup.sh to download fonts.")

def run(*args, quiet=True):
    return subprocess.run(list(args), check=True, capture_output=quiet)
