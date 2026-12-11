"""Motion captions. Styles: minimal (hierarchy blur-in), karaoke (hype), pov, stack, bigword, scripture, endcard."""
import functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from .config import W, H, font_path, hex2rgb
from .ease import clamp, ease_out

WHITE = (255, 255, 255)

@functools.lru_cache(maxsize=128)
def font(role, size, weight=None):
    f = ImageFont.truetype(font_path(role), int(size))
    try:
        if weight: f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f

ROLE = {"quote": ("quote", None), "s": ("small", 600), "h": ("hero", None), "hp": ("hero", None), "a": ("italic", 700),
        "imp": ("impact", None), "ui": ("ui", None), "thin": ("thin", 200)}
SIZE = {"s": 50, "h": 160, "hp": 160, "a": 175}

_D = ImageDraw.Draw(Image.new("L", (1, 1)))

def text_w(txt, f): return _D.textlength(txt, font=f)

@functools.lru_cache(maxsize=1024)
def sprite(txt, style, size, color=WHITE, shadow=True):
    """Text sprite with soft drop shadow and a baseline shared across words (measured on 'Hg')."""
    role, wt = ROLE.get(style, ("hero", None))
    f = font(role, size, wt)
    bt = _D.textbbox((0, 0), txt, font=f); rf = _D.textbbox((0, 0), "Hg", font=f)
    pad = 40
    w, h = bt[2] - bt[0] + 2 * pad, rf[3] - rf[1] + 2 * pad
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - bt[0], pad - rf[1] + 6), txt, font=f, fill=(0, 0, 0, 160))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(im).text((pad - bt[0], pad - rf[1]), txt, font=f, fill=tuple(color) + (255,))
    return im

def with_alpha(sp, a):
    if a >= 1: return sp
    s = sp.copy(); s.putalpha(s.getchannel("A").point(lambda v: int(v * a))); return s

def blur_in(sp, k, max_r=16):
    s = sp.filter(ImageFilter.GaussianBlur(max_r * (1 - k))) if k < 0.97 else sp
    return with_alpha(s, k)

def paste_center(img, sp, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if scale != 1.0: sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.BICUBIC)
    if rot: sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    sp = with_alpha(sp, alpha)
    img.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))

# ------------------------------------------------------------------ minimal (house) -----
def minimal(img, cap, t, accent):
    """cap: {start,end,lines:[[ [text, style, t_in], ...], ...], x?, y?}  styles: s,h,hp,a"""
    start, end = cap["start"], cap["end"]
    if not (start <= t < end): return
    out = clamp((end - t) / 0.18)
    x0 = cap.get("x", 80); ybase = H * cap.get("y", 0.72)
    if cap.get("center"): x0 = None
    rows = []
    for line in cap["lines"]:
        st = line[0][1]; size = SIZE.get(st, 160)
        role, wt = ROLE[st]; f = font(role, size, wt)
        full = " ".join(w[0] for w in line)
        size = int(size * min(1, (W - 170) / max(1, text_w(full, f))))
        rows.append((line, size))
    lh = lambda st, s: s * (0.62 if st == "s" else 1.0)
    total = sum(lh(l[0][1], s) for l, s in rows) + 10 * (len(rows) - 1)
    y = ybase - total / 2
    for line, size in rows:
        role, wt = ROLE[line[0][1]]; f = font(role, size, wt)
        lw = text_w(" ".join(w[0] for w in line), f)
        x = x0 if x0 is not None else (W - lw) / 2
        for txt, st, ti in line:
            col = accent if st in ("hp", "a") else WHITE
            sp = sprite(txt, st, size, col); pad = 40
            adv = text_w(txt + " ", font(ROLE[st][0], size, ROLE[st][1]))
            if t >= ti:
                k = ease_out((t - ti) / 0.25) * out
                s = blur_in(sp, k)
                if st != "s":
                    sc = 1.12 - 0.12 * ease_out((t - ti) / 0.3)
                    s = s.resize((int(s.width * sc), int(s.height * sc)), Image.BICUBIC)
                dy = 26 * (1 - ease_out((t - ti) / 0.25))
                img.alpha_composite(s, (int(x - pad * s.width / sp.width), int(y - pad + dy - (s.height - sp.height) / 2)))
            x += adv
        y += lh(line[0][1], size) + (24 if line[0][1] == "s" else 10)

# ------------------------------------------------------------------ karaoke (hype) ------
def karaoke(img, cap, t, accent):
    """cap: {start,end,words:[[text,t],...], y?, size?, red?:[words]}"""
    if not (cap["start"] <= t < cap["end"]): return
    words, size = cap["words"], cap.get("size", 96)
    f = font("impact", size)
    widths = [text_w(w, f) for w, _ in words]; gap = size * 0.28; maxw = W * 0.88
    lines, cur, cw = [], [], 0
    for i, w in enumerate(widths):
        if cur and cw + gap + w > maxw: lines.append(cur); cur, cw = [], 0
        cw += (gap if cur else 0) + w; cur.append(i)
    lines.append(cur)
    lh = size * 1.25; y0 = H * cap.get("y", 0.79) - (len(lines) - 1) * lh / 2
    live = max([i for i, (_, ts) in enumerate(words) if ts <= t], default=-1)
    reds = set(cap.get("red", []))
    for li, line in enumerate(lines):
        tw = sum(widths[i] for i in line) + gap * (len(line) - 1); x = (W - tw) / 2
        for i in line:
            w, ts = words[i]
            if t >= ts:
                k = ease_out((t - ts) / 0.16); sc = 1 + 0.3 * (1 - k)
                yy = y0 + li * lh + 30 * (1 - k); cx = x + widths[i] / 2
                if i == live:
                    pad = size * 0.14; bw, bh = (widths[i] + pad * 2) * (0.6 + 0.4 * k), size * 1.12
                    box = Image.new("RGBA", (int(bw), int(bh)), (0, 0, 0, 0))
                    ImageDraw.Draw(box).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=14, fill=tuple(accent) + (235,))
                    paste_center(img, box, cx, yy + size * 0.05, rot=-2)
                col = accent if (w in reds and i != live) else WHITE
                paste_center(img, sprite(w, "imp", size, col), cx, yy, scale=sc, alpha=k)
            x += widths[i] + gap

# ------------------------------------------------------------------ pov hook -------------
def pov(img, cap, t, accent):
    if not (cap["start"] <= t < cap["end"]): return
    from .fx import top_gradient
    img2 = top_gradient(img); img.paste(img2)
    for i, line in enumerate(cap["text"]):
        sp = sprite(line, "s", cap.get("size", 50))
        img.alpha_composite(sp, (int((W - sp.width) / 2), int(H * cap.get("y", 0.11) + i * 72)))

# ------------------------------------------------------------------ big words ------------
def bigword(img, cap, t, accent):
    """cap: {words:[[TEXT,t_in,t_out?],...], color_last?:true, size?}  one huge word at a time."""
    for j, w in enumerate(cap["words"]):
        txt, ti = w[0], w[1]; to = w[2] if len(w) > 2 else (cap["words"][j + 1][1] if j + 1 < len(cap["words"]) else cap["end"])
        if ti <= t < to:
            size = cap.get("size", 300); f = font("impact", size)
            size = int(size * min(1, W * 0.86 / max(1, text_w(txt, f))))
            col = accent if (cap.get("color_last", True) and j == len(cap["words"]) - 1) else WHITE
            k = ease_out((t - ti) / 0.15)
            paste_center(img, sprite(txt, "imp", size, col), W / 2, H * cap.get("y", 0.47), scale=1 + 0.35 * (1 - k))

# ------------------------------------------------------------------ stacked statement ----
def stack(img, cap, t, accent):
    """cap: {start,end,lines:[ {words:[[w,t],...], accent?:bool}, ...], size?, x?, y?}"""
    if not (cap["start"] <= t < cap["end"]): return
    size = cap.get("size", 190); y0 = H * cap.get("y", 0.33)
    z = 1 + 0.04 * (t - cap["start"]) / max(0.1, cap["end"] - cap["start"])
    for li, ln in enumerate(cap["lines"]):
        shown = [w for w, ts in ln["words"] if ts <= t]
        if not shown: continue
        last = max(ts for w, ts in ln["words"] if ts <= t); k = ease_out((t - last) / 0.15)
        sp = sprite(" ".join(shown), "imp", size, accent if ln.get("accent") else WHITE)
        paste_center(img, sp, cap.get("x", 110) + sp.width / 2, y0 + li * size * 1.13, scale=z * (1 + 0.06 * (1 - k)))

# ------------------------------------------------------------------ scripture ------------
def scripture(img, cap, t, accent):
    """cap: {start,end,text:[lines], ref:'John 3:16', y?}  gentle fade-up, serif italic, centred."""
    if not (cap["start"] <= t < cap["end"]): return
    out = clamp((cap["end"] - t) / 0.4); y = H * cap.get("y", 0.45)
    for i, line in enumerate(cap["text"]):
        k = ease_out((t - cap["start"] - i * 0.35) / 0.5) * out
        if k <= 0: continue
        size = cap.get("size", 100); f = font("italic", size, 700)
        size = int(size * min(1, (W - 160) / max(1, text_w(line, f))))
        paste_center(img, blur_in(sprite(line, "a", size, WHITE), k, 10), W / 2, y + i * size * 1.15 - 20 * (1 - k))
    if cap.get("ref"):
        k = ease_out((t - cap["start"] - 0.35 * len(cap["text"]) - 0.2) / 0.5) * out
        if k > 0:
            ref = " ".join(cap["ref"].upper())
            paste_center(img, with_alpha(sprite(ref, "s", 38, accent), k), W / 2, y + len(cap["text"]) * cap.get("size", 100) * 1.15 + 30)

# ------------------------------------------------------------------ end cards ------------
def endcard(img, cap, t, accent):
    """cap: {start,end,mode:'flicker'|'letters'|'pair', text, sub?}"""
    if not (cap["start"] <= t < cap["end"]): return
    tl = t - cap["start"]; mode = cap.get("mode", "pair"); d = ImageDraw.Draw(img)
    cy = H * cap.get("y", 0.47)
    if mode == "flicker":
        on = tl > 0.35 and not (0.45 < tl < 0.52 or 0.6 < tl < 0.64 or 0.8 < tl < 0.83)
        if on:
            k = ease_out((tl - 0.35) / 0.5)
            paste_center(img, sprite(cap["text"], "imp", cap.get("size", 330)), W / 2, cy, scale=1.06 - 0.06 * k)
            uk = ease_out((tl - 0.9) / 0.4)
            d.rectangle((W / 2 - 260 * uk, cy + 200, W / 2 + 260 * uk, cy + 212), fill=tuple(accent))
    elif mode == "letters":
        size = cap.get("size", 150); f = font("impact", size); txt = cap["text"]
        x = (W - text_w(txt, f)) / 2
        for i, ch in enumerate(txt):
            k = ease_out((tl - i * 0.03) / 0.3); cw = text_w(ch, f)
            if k > 0 and ch != " ": paste_center(img, sprite(ch, "imp", size), x + cw / 2, cy + 60 * (1 - k), alpha=k)
            x += cw
        uk = ease_out((tl - 0.5) / 0.4)
        d.rectangle((W / 2 - 300 * uk, cy + 115, W / 2 + 300 * uk, cy + 125), fill=tuple(accent))
        if cap.get("sub"):
            a = ease_out((tl - 0.8) / 0.5)
            if a > 0: paste_center(img, sprite(" ".join(cap["sub"].upper()), "thin", 46), W / 2, cy + 200, alpha=a)
    else:  # pair: small line + accent serif word, blur-in
        minimal(img, {"start": cap["start"], "end": cap["end"] + 99, "center": True, "y": cap.get("y", 0.47),
                      "lines": [[[cap.get("sub", "see you"), "s", cap["start"] + 0.3]],
                                [[cap["text"], "a", cap["start"] + 0.7]]]}, t, accent)

# ------------------------------------------------------------------ quote (centre) -------
def quote(img, cap, t, accent):
    """Centred quote block (TikTok/IG 'Classic' look: Inter Bold, white, soft shadow).
    cap: {start,end,text: str | [lines], size?:78, y?:0.5, max_w?:0.8, line_h?:1.18, stagger?:0.12, fade_in?:0.6, fade_out?:0}"""
    if not (cap["start"] <= t < cap["end"]): return
    size = cap.get("size", 78); f = font("quote", size)
    lines = cap["text"]
    if isinstance(lines, str):          # auto-wrap to max width
        words, lines, cur = lines.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if cur and text_w(trial, f) > W * cap.get("max_w", 0.8): lines.append(cur); cur = w
            else: cur = trial
        if cur: lines.append(cur)
    lh = size * cap.get("line_h", 1.18)
    y0 = H * cap.get("y", 0.5) - (len(lines) - 1) * lh / 2
    fo = cap.get("fade_out", 0)
    out = clamp((cap["end"] - t) / fo) if fo else 1.0
    for i, ln in enumerate(lines):
        ti = cap["start"] + cap.get("delay", 0.0) + i * cap.get("stagger", 0.12)
        k = ease_out((t - ti) / cap.get("fade_in", 0.6)) * out if t >= ti else 0
        if k <= 0: continue
        sp = sprite(ln, "quote", size)
        paste_center(img, blur_in(sp, k, 12), W / 2, y0 + i * lh + 18 * (1 - k))

# ------------------------------------------------------------------ series label ----------
def _tracked(txt, f, tracking):
    """Sprite of letter-spaced text (tracking in px) with soft shadow."""
    widths = [text_w(ch, f) for ch in txt]; total = sum(widths) + tracking * (len(txt) - 1)
    rf = _D.textbbox((0, 0), "Hg", font=f); pad = 30
    im = Image.new("RGBA", (int(total + 2 * pad), int(rf[3] - rf[1] + 2 * pad)), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); x = pad
    for ch, wd in zip(txt, widths):
        ImageDraw.Draw(sh).text((x, pad - rf[1] + 3), ch, font=f, fill=(0, 0, 0, 120))
        ImageDraw.Draw(im).text((x, pad - rf[1]), ch, font=f, fill=(255, 255, 255, 255)); x += wd + tracking
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6))); out.alpha_composite(im)
    return out

@functools.lru_cache(maxsize=256)
def _label_sprites(num, title, size):
    return (_tracked(num, font("quote", size * 0.5), size * 0.02),
            _tracked(title.upper(), font("quote", size), size * 0.16))

def series_label(img, cap, t, accent):
    """Numbered series label, top-left: small '01 / 24' over a letter-spaced uppercase title.
    cap: {start,end,index,total,title, x?:0.055, y?:0.12, size?:54, anim?:'cut'|'fade'}"""
    if not (cap["start"] <= t < cap["end"]): return
    num = f"{int(cap['index']):02d} / {int(cap['total']):02d}"
    a, b = _label_sprites(num, cap["title"], cap.get("size", 54))
    k = 1.0 if cap.get("anim", "cut") == "cut" else ease_out((t - cap["start"]) / 0.2)
    x = int(W * cap.get("x", 0.055)) - 30; y = int(H * cap.get("y", 0.12)) - 30
    img.alpha_composite(with_alpha(a, k), (x, y))
    img.alpha_composite(with_alpha(b, k), (x, y + int(a.height * 0.62)))

STYLES = {"minimal": minimal, "karaoke": karaoke, "pov": pov, "bigword": bigword,
          "stack": stack, "scripture": scripture, "endcard": endcard, "quote": quote, "series_label": series_label}

def draw_caption(img, cap, t, accent):
    STYLES[cap.get("style", "minimal")](img, cap, t, accent)

def hero_times(caps):
    """Times at which hero/accent words land (drive punch-ins)."""
    out = []
    for c in caps:
        if c.get("style", "minimal") == "minimal":
            out += [w[2] for ln in c["lines"] for w in ln if w[1] != "s"]
        elif c.get("style") == "bigword":
            out += [w[1] for w in c["words"]]
    return sorted(out)
