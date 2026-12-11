"""Relighting in post: 24 lighting looks emulated on ordinary footage (OpenCV, uint8, cached masks).

Each look = colour grade (LUT) + light masks (multiply = shadow, screen = light) + optional pattern
(blinds, window, projector spot). Masks are built once per (look, size, centre) and cached, so a frame
costs a few cv2 ops.  Use from a timeline segment:  "light": {"look": "rembrandt", "strength": 1, "center": [0.5, 0.33]}
`center` = subject's face position (0..1). Pick it from a contact sheet.

Looks are approximations of the real setups (no 3D/depth): they sell the *mood* of each light.
For true rim light / silhouettes on complex scenes, shoot it practically (see docs/16-lighting.md).
"""
import functools
import numpy as np
import cv2
from PIL import Image

# ------------------------------------------------------------------ helpers -------------
def _lut(fn):
    x = np.arange(256, dtype=np.float32) / 255.0
    return np.clip(fn(x) * 255.0, 0, 255).astype(np.uint8)

def curve(contrast=1.0, lift=0.0, gamma=1.0, gain=1.0):
    """Tone curve as a 0..1 -> 0..1 function."""
    def f(x):
        y = np.power(np.clip(x, 0, 1), gamma)
        y = (y - 0.5) * contrast + 0.5
        return lift + (1 - lift) * np.clip(y, 0, 1) * gain
    return f

def channel_luts(r=curve(), g=curve(), b=curve()):
    return np.dstack([_lut(r), _lut(g), _lut(b)]).reshape(256, 1, 3)  # RGB order

@functools.lru_cache(maxsize=256)
def radial(w, h, cx, cy, rx, ry, soft=1.0, inner=0.0):
    """Float32 mask 0..1, 1 at centre, ellipse radii (px). soft: falloff exponent."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    m = np.clip((1 - d) / max(1e-3, 1 - inner), 0, 1) ** soft
    return m

@functools.lru_cache(maxsize=128)
def linear(w, h, angle_deg, lo=0.0, hi=1.0, mid=0.5, width=1.0):
    """Directional gradient: 0..1 along angle (0 = left->right, 90 = top->bottom)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(angle_deg)
    p = (xx / w - 0.5) * np.cos(a) + (yy / h - 0.5) * np.sin(a)
    m = np.clip((p / width) + mid, 0, 1)
    return lo + (hi - lo) * m

@functools.lru_cache(maxsize=32)
def blinds(w, h, angle=-25, period=70, duty=0.45, blur=9, x0=0.55, x1=1.0, y0=0.05, y1=0.9):
    """Window-blind / slat light pattern on part of the frame (hard light 'filtrada')."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(angle)
    u = xx * np.cos(a) + yy * np.sin(a)
    m = ((u % period) < period * duty).astype(np.float32)
    region = ((xx > w * x0) & (xx < w * x1) & (yy > h * y0) & (yy < h * y1)).astype(np.float32)
    region = cv2.GaussianBlur(region, (0, 0), w * 0.04)
    m = cv2.GaussianBlur(m, (0, 0), blur) * region
    return m

@functools.lru_cache(maxsize=32)
def window_patch(w, h, angle=-35, blur=6, panes=2):
    """Hard sunlight through a window: a skewed bright parallelogram with a mullion cross."""
    m = np.zeros((h, w), np.float32)
    pts = np.array([[w * 0.42, h * 0.20], [w * 0.95, h * 0.02], [w * 0.98, h * 0.55], [w * 0.47, h * 0.75]], np.int32)
    cv2.fillPoly(m, [pts], 1.0)
    # mullions (dark bars) through the patch
    for k in range(1, panes):
        f = k / panes
        p1 = (int(w * (0.42 + 0.53 * f)), int(h * (0.20 - 0.18 * f)))
        p2 = (int(w * (0.47 + 0.51 * f)), int(h * (0.75 - 0.20 * f)))
        cv2.line(m, p1, p2, 0.0, max(4, w // 90))
    cv2.line(m, (int(w * 0.44), int(h * 0.47)), (int(w * 0.97), int(h * 0.28)), 0.0, max(4, w // 90))
    return cv2.GaussianBlur(m, (0, 0), blur)

def _apply_lut(rgb, lut): return cv2.LUT(rgb, lut)

def _mul(rgb, mask, floor, gain=1.0):
    """Key light + shadow: rgb * (floor + (gain-floor)*mask). gain>1 brightens the lit area (max 2x)."""
    m = floor + (gain - floor) * mask
    m8 = np.clip(m * 127.5, 0, 255).astype(np.uint8)
    return cv2.multiply(rgb, cv2.merge([m8, m8, m8]), scale=2 / 255.0)

def _light(rgb, mask, color=(255, 255, 255), gain=1.0):
    """Physical light on surfaces: rgb + rgb*mask*color*gain (respects albedo: dark cloth stays darker).
    Gain is scaled down on bright frames so highlights don't blow out."""
    mean = float(cv2.resize(rgb, (32, 56), interpolation=cv2.INTER_AREA).mean())
    gain = gain * float(np.clip(1.35 - mean / 160.0, 0.35, 1.0))
    col = np.array(color, np.float32).reshape(1, 1, 3) / 255.0
    f = np.clip(mask[..., None] * col * gain * 127.5, 0, 255).astype(np.uint8)
    return cv2.add(rgb, cv2.multiply(rgb, f, scale=2 / 255.0))

def _screen(rgb, mask, color, amount=1.0):
    """Light: screen-blend a coloured light shaped by mask."""
    col = np.array(color, np.float32).reshape(1, 1, 3)
    layer = np.clip(mask[..., None] * col * amount, 0, 255).astype(np.uint8)
    inv = cv2.multiply(255 - rgb, 255 - layer, scale=1 / 255.0)
    return 255 - inv

def _add(rgb, mask, color, amount=1.0):
    col = np.array(color, np.float32).reshape(1, 1, 3)
    layer = np.clip(mask[..., None] * col * amount, 0, 255).astype(np.uint8)
    return cv2.add(rgb, layer)

def _mix(a, b, k): return b if k >= 0.999 else cv2.addWeighted(b, k, a, 1 - k, 0)

def _bloom(rgb, amount=0.35):
    small = cv2.resize(rgb, (rgb.shape[1] // 4, rgb.shape[0] // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 8)
    glow = cv2.resize(small, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)
    inv = cv2.multiply(255 - rgb, 255 - glow, scale=1 / 255.0)
    return cv2.addWeighted(rgb, 1 - amount, 255 - inv, amount, 0)

def _gray(rgb):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY); return cv2.merge([g, g, g])

def _sat(rgb, k):
    g = _gray(rgb); return cv2.addWeighted(rgb, k, g, 1 - k, 0)

# ------------------------------------------------------------------ the 24 looks -----------
# Each entry: description (how it is lit for real), how it's emulated, and the function.
LOOKS = {}
def look(name, label, practical):
    def deco(fn):
        LOOKS[name] = {"fn": fn, "label": label, "practical": practical}; return fn
    return deco

@look("spotlight", "SPOTLIGHT", "One hard light from above-front, narrow beam on the subject; room falls to black.")
def _(rgb, c, w, h):
    m = radial(w, h, c[0] * w, c[1] * h + h * 0.12, w * 0.55, h * 0.42, soft=1.3)
    out = _apply_lut(rgb, channel_luts(curve(1.15, gain=1.05), curve(1.15), curve(1.15, gain=0.92)))
    return _mul(out, m, 0.12, 1.5)

@look("backlight", "BACKLIGHT", "Strong light behind the subject facing camera; glowing haze, subject slightly under.")
def _(rgb, c, w, h):
    m = radial(w, h, c[0] * w - w * 0.25, c[1] * h - h * 0.02, w * 0.75, h * 0.45, soft=1.6)
    out = _apply_lut(rgb, channel_luts(curve(0.9, gain=0.85), curve(0.9, gain=0.8), curve(0.9, gain=0.7)))
    out = _screen(out, m, (255, 190, 120), 0.8)
    return _bloom(out, 0.35)

@look("rim", "RIM LIGHT", "Light behind/side of the subject skimming the edges; face in shadow, outline glows.")
def _(rgb, c, w, h):
    dark = _apply_lut(rgb, channel_luts(curve(1.2, gain=0.45), curve(1.2, gain=0.42), curve(1.2, gain=0.48)))
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    gb = cv2.GaussianBlur(g, (0, 0), 2.5)
    mag = cv2.magnitude(cv2.Sobel(gb, cv2.CV_32F, 1, 0), cv2.Sobel(gb, cv2.CV_32F, 0, 1))
    edges = cv2.GaussianBlur(np.clip(mag / (np.percentile(mag, 99) + 1e-3), 0, 1), (0, 0), 3)
    area = radial(w, h, c[0] * w, c[1] * h + h * 0.15, w * 0.6, h * 0.5, soft=1.0)
    out = _screen(dark, np.clip(edges * area * 1.4, 0, 1), (255, 215, 170), 0.9)
    return _screen(out, linear(w, h, 180, 0, 0.35, mid=0.15), (255, 190, 140), 0.5)

@look("rembrandt", "REMBRANDT", "Key light 45° to one side and above; triangle of light on the shadow-side cheek, dramatic.")
def _(rgb, c, w, h):
    side = linear(w, h, -15, 0.0, 1.0, mid=0.5, width=0.45)          # light from the left-top
    face = radial(w, h, c[0] * w - w * 0.05, c[1] * h, w * 0.4, h * 0.3, soft=1.2)
    m = np.clip(0.75 * (1 - side) + 0.35 * face, 0, 1)
    out = _apply_lut(rgb, channel_luts(curve(1.2, gain=1.03), curve(1.2), curve(1.2, gain=0.9)))
    return _mul(out, m, 0.18, 1.45)

@look("butterfly", "BUTTERFLY", "Key light high and straight in front ('mariposa'); butterfly shadow under the nose, glamour.")
def _(rgb, c, w, h):
    m = radial(w, h, c[0] * w, c[1] * h - h * 0.02, w * 0.5, h * 0.38, soft=1.0)
    top = linear(w, h, 90, 1.0, 0.45, mid=0.35, width=0.9)
    out = _apply_lut(rgb, channel_luts(curve(1.1, lift=0.02, gain=1.05), curve(1.1, lift=0.02), curve(1.1, lift=0.02, gain=0.95)))
    return _mul(out, np.clip(m * 0.7 + top * 0.5, 0, 1), 0.3, 1.35)

@look("moonlight", "MOONLIGHT", "Cool, dim, soft light from a window at night (blue gel, low power).")
def _(rgb, c, w, h):
    out = _sat(rgb, 0.45)
    out = _apply_lut(out, channel_luts(curve(1.1, gain=0.45, gamma=1.15), curve(1.1, gain=0.55, gamma=1.1), curve(1.05, lift=0.06, gain=0.8)))
    m = radial(w, h, c[0] * w + w * 0.15, c[1] * h, w * 0.8, h * 0.6, soft=1.0)
    return _mul(out, m, 0.55)

@look("flashlight", "FLASHLIGHT", "A torch / phone light pointed at the face: small hard circle, everything else dark.")
def _(rgb, c, w, h):
    m = radial(w, h, c[0] * w, c[1] * h, w * 0.26, w * 0.26, soft=0.6, inner=0.7)
    halo = radial(w, h, c[0] * w, c[1] * h, w * 0.42, w * 0.42, soft=2.0)
    out = _apply_lut(rgb, channel_luts(curve(1.1, gain=1.05), curve(1.1, gain=1.05), curve(1.1, gain=1.1)))
    lit = float(cv2.resize(rgb, (32, 56), interpolation=cv2.INTER_AREA).mean())
    return _mul(out, np.clip(m + halo * 0.25, 0, 1), 0.08, float(np.clip(2.2 - lit / 90.0, 1.0, 1.8)))

@look("screen", "SCREEN LIGHT", "Lit only by a phone/laptop screen: cool blue on the face from low-front, dark room.")
def _(rgb, c, w, h):
    out = _sat(rgb, 0.6)
    out = _apply_lut(out, channel_luts(curve(1.1, gain=0.35), curve(1.1, gain=0.42), curve(1.1, gain=0.55)))
    m = radial(w, h, c[0] * w, c[1] * h + h * 0.06, w * 0.45, h * 0.28, soft=1.4)
    return _screen(out, m, (120, 170, 255), 0.75)

@look("hard", "HARD LIGHT", "Direct sun / bare bulb: crisp shadows, a sharp window patch on the wall, high contrast.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(1.25, gain=0.72), curve(1.25, gain=0.7), curve(1.25, gain=0.68)))
    return _light(out, window_patch(w, h), (255, 236, 200), 1.6)

@look("soft", "SOFT LIGHT", "Big diffused source (softbox, cloudy window): gentle shadows, flattering, low contrast.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(0.85, lift=0.06, gain=1.02), curve(0.85, lift=0.06), curve(0.85, lift=0.07, gain=1.0)))
    return _bloom(out, 0.15)

@look("golden", "GOLDEN HOUR", "Low warm sun from the side/behind (or a warm lamp + orange gel): glow, long shadows.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(1.05, gain=1.08), curve(1.0, gain=0.92), curve(1.0, gain=0.7)))
    m = linear(w, h, 200, 0.0, 1.0, mid=0.35, width=0.7)
    out = _screen(out, m, (255, 150, 60), 0.6)
    return _bloom(out, 0.25)

@look("bluehour", "BLUE HOUR", "Just after sunset: ambient cyan/teal light, soft, cool, slight warm practicals.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(0.95, gain=0.68), curve(0.95, lift=0.03, gain=0.9), curve(0.95, lift=0.06, gain=0.98)))
    return _screen(out, linear(w, h, 160, 0, 0.6, mid=0.2), (255, 140, 110), 0.25)

@look("neon", "NEON", "Two coloured RGB lights: magenta from one side, cyan/blue from the other.")
def _(rgb, c, w, h):
    base = _apply_lut(_sat(rgb, 0.4), channel_luts(curve(1.1, gain=0.6), curve(1.1, gain=0.6), curve(1.1, gain=0.65)))
    l = linear(w, h, 0, 1.0, 0.0, mid=0.5, width=0.7)
    out = _light(base, l, (255, 40, 220), 1.8)
    out = _light(out, 1 - l, (40, 210, 255), 1.5)
    return _screen(out, l * radial(w, h, 0, h * 0.45, w * 0.7, h * 0.5), (220, 30, 190), 0.45)

@look("projector", "PROJECTOR", "A projector/gobo beam: bright coloured disc on the wall behind, light spilling on the subject.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(1.1, gain=0.45), curve(1.1, gain=0.6), curve(1.1, gain=0.65)))
    spot = radial(w, h, c[0] * w + w * 0.18, c[1] * h - h * 0.08, w * 0.18, w * 0.18, soft=0.8, inner=0.5)
    out = _light(out, spot, (200, 255, 255), 2.0)
    out = _screen(out, spot, (190, 250, 255), 0.35)
    spill = radial(w, h, c[0] * w, c[1] * h + h * 0.05, w * 0.5, h * 0.35, soft=1.5)
    return _light(out, spill, (90, 210, 220), 1.2)

@look("top", "TOP LIGHT", "Light straight overhead ('cenital'): bright head and shoulders, eyes in shadow, moody.")
def _(rgb, c, w, h):
    m = linear(w, h, 90, 1.0, 0.0, mid=0.55 - (c[1] - 0.33), width=0.55)
    pool = radial(w, h, c[0] * w, c[1] * h - h * 0.05, w * 0.5, h * 0.35, soft=1.2)
    out = _apply_lut(rgb, channel_luts(curve(1.15, gain=1.0), curve(1.15, gain=0.95), curve(1.15, gain=0.95)))
    return _mul(out, np.clip(m * 0.7 + pool * 0.5, 0, 1), 0.12, 1.5)

@look("side", "SIDE LIGHT", "Light at 90° ('lateral'): split face, one half lit, one half in shadow.")
def _(rgb, c, w, h):
    m = linear(w, h, 0, 1.0, 0.0, mid=0.5 + (c[0] - 0.5), width=0.18)
    out = _apply_lut(rgb, channel_luts(curve(1.2, gain=1.0), curve(1.2, gain=0.95), curve(1.2, gain=0.85)))
    return _mul(out, m, 0.15, 1.5)

@look("fluorescent", "FLUORESCENT", "Office tubes: flat, slightly green-cyan, low contrast, a bit clinical.")
def _(rgb, c, w, h):
    out = _sat(rgb, 0.8)
    return _apply_lut(out, channel_luts(curve(0.9, lift=0.04, gain=0.92), curve(0.9, lift=0.05, gain=1.0), curve(0.9, lift=0.05, gain=0.95)))

@look("incandescent", "INCANDESCENT", "Household tungsten bulbs (camera on daylight): amber-yellow, warm, cosy.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(1.05, gain=1.05), curve(1.0, gain=0.88), curve(1.0, gain=0.55)))
    return _mul(out, radial(w, h, c[0] * w, c[1] * h + h * 0.1, w * 0.9, h * 0.7, soft=1.0), 0.5)

@look("uplight", "UPLIGHT", "Light from below ('ascendente'): shadows go upward, eerie/dramatic.")
def _(rgb, c, w, h):
    m = linear(w, h, 90, 0.0, 1.0, mid=0.4 + (c[1] - 0.33), width=0.7)
    out = _apply_lut(rgb, channel_luts(curve(1.15, gain=1.0), curve(1.15, gain=0.92), curve(1.15, gain=0.85)))
    out = _mul(out, m, 0.2, 1.4)
    return _light(out, linear(w, h, 90, 0.0, 1.0, mid=0.1, width=0.6), (255, 200, 150), 0.6)

@look("lowkey", "LOW KEY", "Mostly shadow, one controlled light; deep blacks, high ratio.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(1.35, gamma=1.35, gain=0.95), curve(1.35, gamma=1.35, gain=0.95), curve(1.35, gamma=1.35, gain=1.0)))
    return _mul(out, radial(w, h, c[0] * w, c[1] * h + h * 0.1, w * 0.6, h * 0.5, soft=1.1), 0.15, 1.4)

@look("highkey", "HIGH KEY", "Lots of soft light everywhere, bright background, few shadows.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(0.8, lift=0.18, gamma=0.75, gain=1.05), curve(0.8, lift=0.18, gamma=0.75, gain=1.04), curve(0.8, lift=0.18, gamma=0.75, gain=1.03)))
    return _bloom(_sat(out, 0.8), 0.2)

@look("filtered", "FILTERED", "Light through blinds / slats ('filtrada'): stripes of light across wall and subject.")
def _(rgb, c, w, h):
    out = _apply_lut(rgb, channel_luts(curve(1.15, gain=0.62), curve(1.15, gain=0.62), curve(1.15, gain=0.6)))
    return _light(out, blinds(w, h, angle=-28, period=120, duty=0.5, blur=14, x0=0.35, x1=1.0, y0=0.0, y1=0.95), (255, 240, 210), 1.5)

@look("noir", "NOIR", "Film-noir: hard key, deep shadows, often blinds; black & white (or warm-tinted mono).")
def _(rgb, c, w, h):
    g = _gray(rgb)
    out = _apply_lut(g, channel_luts(curve(1.45, gamma=1.2, gain=1.0), curve(1.45, gamma=1.2, gain=0.92), curve(1.45, gamma=1.2, gain=0.85)))
    out = _mul(out, radial(w, h, c[0] * w, c[1] * h, w * 0.6, h * 0.45, soft=1.0), 0.25)
    return _light(out, blinds(w, h, angle=-30, period=110, duty=0.45, blur=10, x0=0.4), (255, 245, 230), 1.3)

@look("silhouette", "SILHOUETTE", "Bright background, no light on the subject: subject reads as a dark shape.")
def _(rgb, c, w, h):
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    small = cv2.resize(g, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
    thr = float(np.percentile(small, 55))
    lut = _lut(lambda x: np.clip((x * 255 - thr) / 40.0 + 0.5, 0, 1))      # brighter than median -> background
    bgmask = cv2.GaussianBlur(cv2.LUT(g, lut), (0, 0), 3).astype(np.float32) / 255.0
    haze = radial(w, h, c[0] * w - w * 0.1, c[1] * h - h * 0.02, w * 1.0, h * 0.65, soft=1.0)
    level = np.clip(0.04 + 0.96 * bgmask, 0, 1) * (0.3 + 0.7 * haze)      # subject (dark) stays black
    warm = np.array([255, 228, 208], np.float32)
    out = np.clip(level[..., None] * warm, 0, 255).astype(np.uint8)
    return _bloom(out, 0.35)

ORDER = ["spotlight", "backlight", "rim", "rembrandt", "butterfly", "moonlight", "flashlight", "screen", "hard", "soft",
         "golden", "bluehour", "neon", "projector", "top", "side", "fluorescent", "incandescent", "uplight", "lowkey",
         "highkey", "filtered", "noir", "silhouette"]

def auto_exposure(rgb, target=92):
    """Lift dark footage (night clips) so looks have something to sculpt. Gamma only; no clipping."""
    small = cv2.resize(rgb, (64, 112), interpolation=cv2.INTER_AREA)
    mean = float(cv2.cvtColor(small, cv2.COLOR_RGB2GRAY).mean())
    if mean >= target * 0.85: return rgb
    gamma = np.clip(np.log(target / 255.0) / np.log(max(mean, 8) / 255.0), 0.6, 1.0)
    lut = _lut(lambda x: np.power(x, gamma))
    return cv2.LUT(rgb, np.dstack([lut, lut, lut]).reshape(256, 1, 3))

def relight(img, name, strength=1.0, center=(0.5, 0.33), auto=True):
    """PIL image in -> PIL image out. strength 0..1 blends with the original. auto: lift dark footage first."""
    rgb = np.asarray(img.convert("RGB"))
    if auto: rgb = auto_exposure(rgb)
    h, w = rgb.shape[:2]
    out = LOOKS[name]["fn"](rgb, (float(center[0]), float(center[1])), w, h)
    return Image.fromarray(_mix(rgb, out, strength))

def lookbook(img, center=(0.5, 0.33), names=None, thumb=270):
    """Contact sheet of every look on one frame (for choosing)."""
    from PIL import ImageDraw
    names = names or ORDER
    cols = 6; rows = (len(names) + cols - 1) // cols
    th = int(thumb * img.height / img.width)
    sheet = Image.new("RGB", (cols * thumb, rows * th), (0, 0, 0))
    for i, n in enumerate(names):
        t = relight(img, n, 1.0, center).resize((thumb, th))
        ImageDraw.Draw(t).text((8, 8), f"{i + 1:02d} {LOOKS[n]['label']}", fill=(255, 255, 0))
        sheet.paste(t, ((i % cols) * thumb, (i // cols) * th))
    return sheet
