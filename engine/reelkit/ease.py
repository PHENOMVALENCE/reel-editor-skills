"""Easing and timing helpers. Everything animates relative to events (beats, words, cuts)."""
import math

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def ease_in_out(x): x = clamp(x); return 3 * x * x - 2 * x ** 3
def ease_out_back(x, s=1.70158): x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def decay(dt, rate): return math.exp(-rate * dt) if dt >= 0 else 0.0
def spring(dt, freq=40, damp=6): return math.exp(-damp * dt) * math.sin(freq * dt) if dt >= 0 else 0.0
def lerp(a, b, k): return a + (b - a) * k

def last_event(events, t):
    past = [e for e in events if e <= t + 1e-6]
    return past[-1] if past else None

def speed_curve(name, u):
    """Map 0..1 position in the cut to 0..1 position in the source range."""
    u = clamp(u)
    if name == "ramp":       # fast then slow-mo through the impact
        return 0.55 * u / 0.35 if u < 0.35 else 0.55 + 0.45 * (u - 0.35) / 0.65
    if name == "slowfast":   # slow then accelerate
        return u * u
    if name == "fastslow":
        return 1 - (1 - u) ** 2
    if name == "bullet":     # fast, very slow middle, fast
        return u - 0.2 * math.sin(2 * math.pi * u) / (2 * math.pi) * 3
    return u                 # "lin"


class Beats:
    """Beat grid. Time strings like 'b:12' or 'b:12.5' resolve to B0 + k*BP."""
    def __init__(self, b0=0.0, bp=0.5):
        self.b0, self.bp = float(b0), float(bp)
    def __call__(self, k): return self.b0 + k * self.bp
    def list(self, t_end, t_start=None):
        k0 = 0 if t_start is None else math.ceil((t_start - self.b0) / self.bp)
        out, k = [], k0
        while self(k) <= t_end:
            out.append(self(k)); k += 1
        return out
    def t(self, v):
        if isinstance(v, str) and v.startswith("b:"): return self(float(v[2:]))
        return float(v)
