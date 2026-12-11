"""Auto-draft a timeline from raw clips (+ optional audio). The draft is a starting point: review, then edit the JSON."""
import json, os
from .analyze import analyze
from . import audio as au

def _caps_from_chapters(chapters, spans, accent_style="h"):
    """chapters: ["early|Mornings.", "late|nights~"]  '~' suffix = serif italic accent, '!' = accent-colour hero."""
    caps = []
    for (s, e, b0, bp), ch in zip(spans, chapters):
        small, hero = (ch.split("|") + [""])[:2] if "|" in ch else ("", ch)
        st = "h"
        if hero.endswith("~"): st, hero = "a", hero[:-1]
        elif hero.endswith("!"): st, hero = "hp", hero[:-1]
        lines = []
        if small: lines.append([[w, "s", round(s + 0.1 + i * bp / 2, 3)] for i, w in enumerate(small.split())])
        lines.append([[hero, st, round(s + bp, 3)]])
        caps.append({"style": "minimal", "start": round(s, 3), "end": round(e, 3), "lines": lines})
    return caps

def draft(clips, out_json, audio=None, style="minimal", duration=24.0, hook=None, chapters=None,
          end_text="soon.", end_sub="see you", build=True, bpm=125, workdir=None):
    workdir = workdir or os.path.dirname(os.path.abspath(out_json))
    rel = lambda p: os.path.relpath(os.path.abspath(p), workdir)
    rep = analyze(clips, n=6)
    pool = []   # (score, clip, t_in, t_out, tags, slowmo)
    for r in rep:
        for m in r["top_moments"]:
            pool.append((m["score"], r["info"]["file"], m["t_in"], m["t_out"], m["tags"], r["info"]["slowmo_ok"], r["info"]["photo"]))
    pool.sort(key=lambda p: -p[0])
    if not pool: raise SystemExit("No usable moments found.")

    hook_len = 2.4 if hook else 0.0
    tracks = []
    if audio:
        d = au.describe(audio)
        b0, bp = d["b0"] or 0.0, d["bp"] or 60 / bpm
        drop = hook_len + b0
        tracks.append({"file": rel(audio), "delay": hook_len})
        duration = min(duration, hook_len + d["audible_until"] + 1.5)
        beats = {"b0": round(drop, 3), "bp": bp}
    else:
        bp = 60 / bpm; drop = max(hook_len, 0.0)
        synth = os.path.join(workdir, "synth_beat.wav")
        au.synth_beat(synth, duration, bpm=bpm, drop=drop + 0.001, end=duration - 3.0)
        tracks.append({"file": rel(synth)})
        beats = {"b0": round(drop, 3), "bp": bp}
    if hook:
        hr = os.path.join(workdir, "hook_riser.wav"); au.hook_riser(hr, hook_len, bp); tracks.append({"file": rel(hr)})

    segs, caps, fxs = [], [], []
    T = lambda k: beats["b0"] + k * bp
    end_start = duration - 3.0
    # ---- hook
    hook_pick = None
    if hook:
        best = next((p for p in pool if "impact" in p[4] and not p[6]), pool[0]); hook_pick = best
        segs.append({"type": "clip", "start": 0, "end": hook_len, "src": rel(best[1]), "in": best[2],
                     "out": round(best[2] + hook_len * 0.9, 3), "zoom": [1.05, 1.09], "cut_fx": False})
        caps.append({"style": "pov", "start": 0, "end": hook_len, "text": hook if isinstance(hook, list) else [hook]})
        fxs.append({"type": "whip", "start": round(hook_len - 0.3, 3), "end": hook_len})
        fxs.append({"type": "flash", "at": hook_len, "dur": 0.25, "alpha": 1.0, "color": [255, 200, 220]})
    # ---- montage on beats
    pattern = [2, 1, 1, 2, 2, 1, 1, 2]
    build_beats = 8 if build else 0
    k, i, used = 0.0, 0, {}
    mont_end_k = int((end_start - beats["b0"]) / bp) - build_beats
    hero = next((p for p in pool if p[5] and not p[6]), None)
    hero_k = mont_end_k - 4 if hero else None
    order = []
    clips_seen = set()
    for p in pool:                      # every clip at least once, best first
        if p[1] not in clips_seen: order.append(p); clips_seen.add(p[1])
    order += [p for p in pool if p not in order]
    if hook_pick in order:            # don't open the montage on the same moment as the hook
        order.remove(hook_pick); order.append(hook_pick)
    spans = []
    while k < (hero_k if hero_k else mont_end_k):
        n = pattern[i % len(pattern)]
        n = min(n, (hero_k if hero_k else mont_end_k) - k)
        if n <= 0: break
        p = order[i % len(order)]; i += 1
        dur = n * bp
        curve = "ramp" if "impact" in p[4] and n >= 2 else "lin"
        src_len = dur * (1.6 if curve == "ramp" else 1.0)
        seg = {"type": "photo" if p[6] else "clip", "start": round(T(k), 3), "end": round(T(k + n), 3),
               "src": rel(p[1]), "in": p[2], "out": round(p[2] + src_len, 3), "curve": curve}
        if p[6]: seg["kenburns"] = "in" if i % 2 else "out"
        segs.append(seg); k += n
    if hero:
        segs.append({"type": "clip", "start": round(T(hero_k), 3), "end": round(T(hero_k + 4), 3), "src": rel(hero[1]),
                     "in": hero[2], "out": round(hero[2] + 4 * bp * 0.5, 3), "brightness": 0.95})
        fxs.append({"type": "darken_ramp", "start": round(T(hero_k + 2.5), 3), "end": round(T(hero_k + 4), 3)})
        k = hero_k + 4
    # chapter caption spans: split montage into len(chapters) parts
    if chapters:
        mstart, mend = T(0), T(k)
        n = len(chapters); step = (mend - mstart) / n
        spans = [(mstart + j * step, mstart + (j + 1) * step, beats["b0"], bp) for j in range(n)]
        caps += _caps_from_chapters(chapters, spans)
    # ---- build (strobe)
    if build:
        srcs = [[rel(p[1]), p[2] + 0.3] for p in order[:12] if not p[6]] or [[rel(order[0][1]), order[0][2]]]
        segs.append({"type": "strobe", "start": round(T(k), 3), "end": round(end_start, 3), "sources": srcs,
                     "steps": [[round(T(k + 4), 3), bp / 2], [round(end_start, 3), bp / 4]]})
        caps.append({"style": "minimal", "start": round(T(k), 3), "end": round(end_start, 3), "center": True, "y": 0.5,
                     "lines": [[["are", "s", round(T(k) + 0.05, 3)], ["you", "s", round(T(k + 1), 3)]],
                               [["Ready?", "hp", round(T(k + 2), 3)]]]})
    # ---- end card
    segs.append({"type": "card", "start": round(end_start, 3), "end": duration, "color": "black"})
    caps.append({"style": "endcard", "mode": "pair", "start": round(end_start, 3), "end": duration,
                 "text": end_text, "sub": end_sub})
    fxs.append({"type": "flash", "at": round(end_start, 3), "dur": 0.12, "alpha": 1.0})
    fxs.append({"type": "fade", "start": round(duration - 0.6, 3), "end": duration, "direction": "out"})

    spec = {"output": "reel.mp4", "style": style, "duration": round(duration, 3), "beats": beats,
            "audio": {"tracks": tracks, "fade_out": 1.2}, "segments": segs, "captions": caps, "fx": fxs,
            "_analysis": [{"file": rel(r["info"]["file"]), "overall": r["overall"],
                           "top": [(m["t_in"], m["score"], m["tags"]) for m in r["top_moments"]]} for r in rep]}
    with open(out_json, "w") as f: json.dump(spec, f, indent=2)
    return spec


def series(clip, out_json, looks=None, per=None, src_start=0.0, center=(0.5, 0.33), audio=None,
           outro=0.0, outro_captions=None, end_card=True, labels=None, workdir=None):
    """'N looks' series reel (e.g. 24 lighting setups): one continuous clip, a new look every `per` seconds
    (or every beat of `audio`), numbered series label on each, optional plain outro with captions, dark end card.
    looks: list of light-look names (see reelkit.light.ORDER). labels: optional custom titles (same length)."""
    from .light import ORDER, LOOKS
    from .analyze import probe
    workdir = workdir or os.path.dirname(os.path.abspath(out_json))
    rel = lambda p: os.path.relpath(os.path.abspath(p), workdir)
    looks = looks or ORDER
    tracks, beats = [], None
    if audio:
        d = au.describe(audio)
        per = per or (d["bp"] if d["bp"] and d["bp"] > 0.5 else (d["bp"] or 0.5) * 2)
        beats = {"b0": 0.0, "bp": per}
        tracks.append({"file": rel(audio), "start": d["b0"] or 0.0})
    per = per or 0.86
    info = probe(clip)
    segs, caps = [], []
    t = 0.0
    for i, name in enumerate(looks):
        segs.append({"type": "clip", "start": round(t, 3), "end": round(t + per, 3), "src": rel(clip),
                     "in": round(src_start + t, 3), "out": round(src_start + t + per, 3), "cut_fx": False,
                     "light": {"look": name, "center": list(center)}})
        caps.append({"style": "series_label", "start": round(t, 3), "end": round(t + per, 3), "index": i + 1,
                     "total": len(looks), "title": (labels[i] if labels else LOOKS[name]["label"])})
        t += per
    if outro:
        segs.append({"type": "clip", "start": round(t, 3), "end": round(t + outro, 3), "src": rel(clip),
                     "in": round(src_start + t, 3), "out": round(src_start + t + outro, 3), "cut_fx": False})
        for c in (outro_captions or []):        # [[text, start_offset, end_offset], ...]
            caps.append({"style": "quote", "start": round(t + c[1], 3), "end": round(t + c[2], 3), "text": [c[0]],
                         "size": 92, "y": 0.56, "fade_in": 0.15, "stagger": 0})
        t += outro
    fxs = []
    if end_card:
        segs.append({"type": "clip", "start": round(t, 3), "end": round(t + 2.5, 3), "src": rel(clip),
                     "in": round(src_start + t, 3), "out": round(src_start + t + 2.5, 3), "cut_fx": False})
        fxs.append({"type": "overlay", "start": round(t, 3), "end": round(t + 2.5, 3), "alpha": 0.72})
        caps.append({"style": "endcard", "mode": "pair", "start": round(t, 3), "end": round(t + 2.5, 3),
                     "text": "soon.", "sub": "see you"})
        t += 2.5
    t = min(t, info["duration"] - src_start) if info["duration"] else t
    spec = {"output": "series.mp4", "style": "minimal", "grade": "none", "duration": round(t, 3),
            "subject": list(center), "options": {"pulse": 0, "punch": 0},
            "audio": {"tracks": tracks} if tracks else {}, "segments": segs, "captions": caps, "fx": fxs}
    if beats: spec["beats"] = beats
    with open(out_json, "w") as f: json.dump(spec, f, indent=2)
    return spec


# ---- virtual angles from one clip ----------------------------------------------------------------
ANGLE_SET = [  # (label, camera, hud readout, hud cam_angle, hud dist)
    ("EYE LEVEL",        {"shot": "medium", "angle": "eye"},                       "HEIGHT 1.6 M",   0,   1.0),
    ("LOW ANGLE",        {"shot": "medium", "angle": "low"},                       "TILT +25° UP",  -30,  1.0),
    ("HIGH ANGLE",       {"shot": "medium", "angle": "high"},                      "TILT -25° DOWN", 35,  1.0),
    ("CLOSE UP",         {"shot": "closeup"},                                      "DIST 0.8 M",     0,   0.55),
    ("EXTREME CLOSE UP", {"shot": "ecu"},                                          "DIST 0.3 M",     0,   0.35),
    ("MEDIUM SHOT",      {"shot": "medium"},                                       "DIST 1.5 M",     0,   0.9),
    ("FULL BODY",        {"shot": "full"},                                         "DIST 2.5 M",     0,   1.2),
    ("WIDE SHOT",        {"shot": "wide"},                                         "DIST 4 M",       0,   1.45),
    ("DUTCH ANGLE",      {"shot": "medium_close", "angle": "dutch"},               "ROLL 18°",       0,   0.8),
    ("DOLLY IN",         {"shot": "medium", "move": "dolly_in"},                   "DOLLY IN 1 M",   0,   0.7),
    ("DOLLY OUT",        {"shot": "medium", "move": "dolly_out"},                  "DOLLY OUT 1 M",  0,   1.2),
    ("TRACKING",         {"shot": "medium", "move": "track_right"},                "TRACK →",        0,   1.0),
    ("ORBIT",            {"shot": "medium_close", "move": "orbit_left"},           "ORBIT 30°",      15,  0.9),
    ("CRANE",            {"shot": "full", "move": "crane_up"},                     "CRANE ↑ 1 M",    50,  1.2),
    ("HANDHELD",         {"shot": "medium_close", "move": "handheld", "amount": 1.4}, "HANDHELD",    0,   0.8),
    ("WORM'S EYE",       {"shot": "full", "angle": "worm"},                        "TILT +60° UP",  -60,  0.9),
    ("BIRD'S EYE",       {"shot": "full", "angle": "bird"},                        "TILT -70° DOWN", 75,  1.1),
]

def angles(clip, out_json, per=None, audio=None, src_start=0.0, subject="track", pick=None, cta=None,
           checklist=True, hud=True, workdir=None):
    """'N camera angles' series from ONE clip: virtual angles/shot sizes/moves via reframe.camera,
    numbered angle_label + progress checklist + cam HUD, optional comment-keyword CTA end card."""
    from .analyze import probe
    workdir = workdir or os.path.dirname(os.path.abspath(out_json))
    rel = lambda p: os.path.relpath(os.path.abspath(p), workdir)
    sel = [a for a in ANGLE_SET if (not pick or a[0] in [p.upper() for p in pick])]
    tracks = []
    if audio:
        d = au.describe(audio); per = per or ((d["bp"] or 0.5) * 2); tracks.append({"file": rel(audio), "start": d["b0"] or 0.0})
    per = per or 1.2
    info = probe(clip); usable = max(0.5, info["duration"] - src_start)
    segs, caps = [], []; t = 0.0
    for i, (label, cam, ro, ca, cd) in enumerate(sel):
        cam = dict(cam); cam["subject"] = subject
        s_in = src_start + (t % max(0.5, usable - per))               # loop through the take if it's short
        segs.append({"type": "clip", "start": round(t, 3), "end": round(t + per, 3), "src": rel(clip),
                     "in": round(s_in, 3), "out": round(s_in + per, 3), "cut_fx": True, "camera": cam})
        caps.append({"style": "angle_label", "start": round(t, 3), "end": round(t + per, 3), "index": i + 1, "title": label})
        if hud: caps.append({"style": "cam_hud", "start": round(t, 3), "end": round(t + per, 3), "index": i + 1, "total": len(sel),
                             "readout": ro, "cam_angle": ca, "cam_dist": cd})
        t += per
    if checklist:
        caps.append({"style": "checklist", "start": 0, "end": round(t, 3), "items": [a[0] for a in sel],
                     "times": [round(i * per, 3) for i in range(len(sel))]})
    fxs = []
    if cta:
        segs.append({"type": "card", "start": round(t, 3), "end": round(t + 4.0, 3), "color": "black"})
        caps.append({"style": "cta", "start": round(t, 3), "end": round(t + 4.0, 3), **cta})
        fxs.append({"type": "flash", "at": round(t, 3), "dur": 0.1, "alpha": 0.8})
        t += 4.0
    fxs.append({"type": "fade", "start": round(t - 0.5, 3), "end": round(t, 3)})
    spec = {"output": "angles.mp4", "style": "minimal", "grade": "house", "duration": round(t, 3),
            "options": {"pulse": 0, "punch": 0, "cut_fx": {"settle": 1.0, "flash": 0.25, "chroma": 0, "frames": 2}},
            "audio": {"tracks": tracks} if tracks else {}, "segments": segs, "captions": caps, "fx": fxs}
    with open(out_json, "w") as f: json.dump(spec, f, indent=2)
    return spec
