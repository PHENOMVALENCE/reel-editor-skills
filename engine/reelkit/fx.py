"""Frame effects and transitions (PIL/numpy). All take and return RGBA or RGB PIL images at W x H."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageOps
from .config import W, H
from .ease import clamp, ease_in

_rng = np.random.default_rng(7)

def rgba(img): return img if img.mode == "RGBA" else img.convert("RGBA")

def zoom(im, z, cx=W / 2, cy=H / 2, dx=0, dy=0):
    """Virtual camera: crop around (cx,cy) by factor z, offset by (dx,dy), resize back."""
    if abs(z - 1) < 1e-3 and not dx and not dy: return im
    z = max(z, 1.0)
    cw, ch = W / z, H / z
    x0 = clamp(cx - cw / 2 - dx, 0, W - cw); y0 = clamp(cy - ch / 2 - dy, 0, H - ch)
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BICUBIC)

def flash(img, a, color=(255, 255, 255)):
    img = rgba(img)
    if a > 0: img.alpha_composite(Image.new("RGBA", (W, H), tuple(color) + (int(255 * clamp(a)),)))
    return img

def darken(img, a): return flash(img, a, (0, 0, 0))

def brightness(img, k): return ImageEnhance.Brightness(img).enhance(k)
def saturation(img, k): return ImageEnhance.Color(img).enhance(k)
def bw(img): return ImageOps.grayscale(img.convert("RGB")).convert("RGB")

def chroma(img, px):
    if abs(px) < 1: return img
    arr = np.array(img.convert("RGB"))
    arr[..., 0] = np.roll(arr[..., 0], int(px), axis=1)
    arr[..., 2] = np.roll(arr[..., 2], -int(px), axis=1)
    return Image.fromarray(arr)

def glitch_slices(img, strength=1.0, bands=8):
    arr = np.array(img.convert("RGB"))
    for _ in range(bands):
        y0 = _rng.integers(0, H - 40); h = _rng.integers(10, 80)
        arr[y0:y0 + h, :, 0] = np.roll(arr[y0:y0 + h, :, 0], int(_rng.integers(-40, 40) * strength), axis=1)
    return Image.fromarray(arr)

def shake_offset(t, t0, dur=0.3, amp=24):
    if t0 <= t < t0 + dur:
        f = 1 - (t - t0) / dur
        return float(_rng.uniform(-amp, amp) * f), float(_rng.uniform(-amp, amp) * f)
    return 0.0, 0.0

def grain(img, amt=12):
    n = _rng.integers(-amt, amt, (H // 4, W // 4), dtype=np.int16)
    n = np.kron(n, np.ones((4, 4), dtype=np.int16))[..., None]
    a = np.array(img.convert("RGB")).astype(np.int16) + n
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def bloom(img, strength=0.35, radius=25):
    base = img.convert("RGB"); glow = base.filter(ImageFilter.GaussianBlur(radius))
    return Image.blend(base, ImageChops.screen(base, glow), strength)

def light_leak(img, k, color=(255, 170, 60), strength=0.45):
    """k: 0..1 progress of the leak sweeping across the frame."""
    leak = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(leak)
    x = -500 + 2100 * k; d.ellipse((x - 520, 150, x + 520, 1500), fill=tuple(color))
    leak = leak.filter(ImageFilter.GaussianBlur(220))
    a = strength * np.sin(np.pi * clamp(k))
    base = img.convert("RGB")
    return Image.blend(base, ImageChops.screen(base, leak), float(a))

def dissolve(a, b, k): return Image.blend(a.convert("RGB"), b.convert("RGB"), clamp(k))

def vignette_ramp(img, k, max_alpha=110): return darken(img, k * max_alpha / 255)

def blur(img, r): return img.filter(ImageFilter.GaussianBlur(r)) if r > 0.3 else img

def blur_region(img, box, radius=40):
    """Hide burned-in handles/names. box = (x0,y0,x1,y1) in pixels."""
    img = img.copy(); img.paste(img.crop(box).filter(ImageFilter.GaussianBlur(radius)), box); return img

def top_gradient(img, height=400, max_alpha=150):
    g = Image.linear_gradient("L").resize((W, height)).transpose(Image.FLIP_TOP_BOTTOM)
    g = g.point(lambda v: int(v * max_alpha / 255))
    layer = Image.new("RGBA", (W, height), (0, 0, 0, 0)); layer.putalpha(g)
    img = rgba(img); img.alpha_composite(layer, (0, 0)); return img

def whip(img, k, tint=(255, 200, 220)):
    """Exit transition: zoom +25%, blur to 14 and tinted flash. k: 0..1 over ~0.3 s."""
    e = ease_in(k)
    img = zoom(img.convert("RGB"), 1 + 0.25 * e).filter(ImageFilter.GaussianBlur(14 * k))
    return flash(img, e, tint)
