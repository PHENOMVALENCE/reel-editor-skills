"""reelkit CLI.

  python -m reelkit analyze  clip1.mp4 clip2.mov ... [--sheets sheets/] [--json report.json]
  python -m reelkit sheet    clip.mp4 out.jpg [--fps 2]
  python -m reelkit beats    song.mp3 [--from 7.5] [--to 21]
  python -m reelkit audio    a.mp3 b.mp3 ... [--len 24] [--want energetic|calm|voice]
  python -m reelkit transcribe clip.mp4 [--json words.json] [--captions caps.json]
  python -m reelkit synth    out.wav --dur 24 [--bpm 125] [--drop 3]
  python -m reelkit draft    clip1 clip2 ... --out timeline.json [--audio song.mp3] [--style minimal]
                             [--hook "POV: line one" "line two"] [--chapters "early|Mornings." "late|nights~"]
                             [--duration 24] [--end "soon."]
  python -m reelkit preview  timeline.json 1.0 3.2 8.4 ...      (stills sheet, check before rendering)
  python -m reelkit lookbook clip.mp4 sheet.jpg [--at 2.0] [--center 0.5 0.33]   (all 24 lighting looks on one frame)
  python -m reelkit series   clip.mp4 --out timeline.json [--looks spotlight rim noir ...] [--per 0.86]
                             [--audio song.mp3] [--center 0.5 0.33] [--start 0] [--outro 6] [--no-end]
  python -m reelkit track    clip.mp4 [--out track.json]                 (face track for auto-reframing)
  python -m reelkit angles   clip.mp4 --out timeline.json [--per 1.2] [--audio song.mp3] [--pick "CLOSE UP" "DUTCH ANGLE" ...]
                             [--cta-keyword ANGLES] [--no-hud] [--no-checklist]   ('N camera angles' from ONE clip)
  python -m reelkit render   timeline.json [--out reel.mp4]
"""
import argparse, json, sys

def main(argv=None):
    ap = argparse.ArgumentParser(prog="reelkit", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("analyze"); a.add_argument("clips", nargs="+"); a.add_argument("--sheets"); a.add_argument("--json")
    a.add_argument("--n", type=int, default=5)
    s = sp.add_parser("sheet"); s.add_argument("clip"); s.add_argument("out"); s.add_argument("--fps", type=float, default=2)
    b = sp.add_parser("beats"); b.add_argument("file"); b.add_argument("--from", dest="t_from", type=float, default=0)
    b.add_argument("--to", dest="t_to", type=float)
    c = sp.add_parser("audio"); c.add_argument("files", nargs="+"); c.add_argument("--len", type=float)
    c.add_argument("--want", default="energetic")
    t = sp.add_parser("transcribe"); t.add_argument("file"); t.add_argument("--json"); t.add_argument("--captions")
    t.add_argument("--model", default="small")
    y = sp.add_parser("synth"); y.add_argument("out"); y.add_argument("--dur", type=float, default=24)
    y.add_argument("--bpm", type=float, default=125); y.add_argument("--drop", type=float, default=3)
    d = sp.add_parser("draft"); d.add_argument("clips", nargs="+"); d.add_argument("--out", required=True)
    d.add_argument("--audio"); d.add_argument("--style", default="minimal"); d.add_argument("--hook", nargs="*")
    d.add_argument("--chapters", nargs="*"); d.add_argument("--duration", type=float, default=24)
    d.add_argument("--end", default="soon."); d.add_argument("--end-sub", default="see you")
    d.add_argument("--no-build", action="store_true")
    p = sp.add_parser("preview"); p.add_argument("timeline"); p.add_argument("times", nargs="+")
    lb = sp.add_parser("lookbook"); lb.add_argument("clip"); lb.add_argument("out"); lb.add_argument("--at", type=float, default=1.0)
    lb.add_argument("--center", type=float, nargs=2, default=[0.5, 0.33]); lb.add_argument("--looks", nargs="*")
    se = sp.add_parser("series"); se.add_argument("clip"); se.add_argument("--out", required=True)
    se.add_argument("--looks", nargs="*"); se.add_argument("--per", type=float); se.add_argument("--audio")
    se.add_argument("--center", type=float, nargs=2, default=[0.5, 0.33]); se.add_argument("--start", type=float, default=0)
    se.add_argument("--outro", type=float, default=0); se.add_argument("--no-end", action="store_true")
    tr = sp.add_parser("track"); tr.add_argument("clip"); tr.add_argument("--out")
    an = sp.add_parser("angles"); an.add_argument("clip"); an.add_argument("--out", required=True)
    an.add_argument("--per", type=float); an.add_argument("--audio"); an.add_argument("--start", type=float, default=0)
    an.add_argument("--pick", nargs="*"); an.add_argument("--cta-keyword"); an.add_argument("--no-hud", action="store_true")
    an.add_argument("--no-checklist", action="store_true")
    an.add_argument("--subject", type=float, nargs=2, help="fixed face position x y (0..1) instead of auto-tracking")
    r = sp.add_parser("render"); r.add_argument("timeline"); r.add_argument("--out")
    args = ap.parse_args(argv)

    if args.cmd == "analyze":
        from .analyze import analyze
        rep = analyze(args.clips, args.json, args.sheets, args.n)
        for rr in rep:
            i = rr["info"]
            print(f"\n{i['file']}  overall={rr['overall']}  {i['width']}x{i['height']} {i['fps']}fps "
                  f"{i['duration']:.1f}s audio={i['audio']} slowmo={i['slowmo_ok']} usable={rr['usable']}")
            for m in rr["top_moments"]:
                print(f"   {m['t_in']:6.2f}-{m['t_out']:6.2f}s  score {m['score']:5.1f}  {','.join(m['tags'])}")
    elif args.cmd == "sheet":
        from .analyze import contact_sheet
        print(contact_sheet(args.clip, args.out, args.fps))
    elif args.cmd == "beats":
        from .audio import load, beat_grid
        print(json.dumps(beat_grid(load(args.file), t_from=args.t_from, t_to=args.t_to), indent=2))
    elif args.cmd == "audio":
        from .audio import compare
        for sc, dsc in compare(args.files, args.len, args.want):
            print(f"{sc:6.3f}  {dsc['file']}  {dsc['duration']}s bpm={dsc['bpm']} dyn={dsc['dynamics_db']}dB hits={len(dsc['hits'])}")
    elif args.cmd == "transcribe":
        from .audio import transcribe, phrases_from_words
        w = transcribe(args.file, args.model)
        if args.json: json.dump(w, open(args.json, "w"), indent=2)
        if args.captions: json.dump(phrases_from_words(w), open(args.captions, "w"), indent=2)
        print(" ".join(f"{x['w']}@{x['start']}" for x in w))
    elif args.cmd == "synth":
        from .audio import synth_beat
        print(synth_beat(args.out, args.dur, args.bpm, args.drop))
    elif args.cmd == "draft":
        from .plan import draft
        hook = args.hook if args.hook else None
        spec = draft(args.clips, args.out, audio=args.audio, style=args.style, duration=args.duration, hook=hook,
                     chapters=args.chapters, end_text=args.end, end_sub=args.end_sub, build=not args.no_build)
        print(f"Draft timeline written: {args.out}  ({len(spec['segments'])} segments, {spec['duration']}s)")
    elif args.cmd == "preview":
        from .render import load
        print(load(args.timeline).render(preview=args.times))
    elif args.cmd == "lookbook":
        import subprocess, tempfile
        from PIL import Image
        from .light import lookbook
        from .config import FILL
        tmp = tempfile.mktemp(suffix=".png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(args.at), "-i", args.clip, "-frames:v", "1", "-vf", FILL, tmp], check=True)
        lookbook(Image.open(tmp), tuple(args.center), args.looks).save(args.out, quality=88); print(args.out)
    elif args.cmd == "series":
        from .plan import series
        spec = series(args.clip, args.out, looks=args.looks, per=args.per, src_start=args.start, center=tuple(args.center),
                      audio=args.audio, outro=args.outro, end_card=not args.no_end)
        print(f"Series timeline written: {args.out}  ({len(args.looks or [])} looks or all 24, {spec['duration']}s)")
    elif args.cmd == "track":
        from .reframe import track
        res = track(args.clip, args.out)
        print(f"face found in {res.get('coverage', 0) * 100:.0f}% of samples" if res["found"] else "no face found (use a fixed subject [x,y])")
    elif args.cmd == "angles":
        from .plan import angles
        cta = None
        if args.cta_keyword:
            cta = {"number": None, "keyword": args.cta_keyword, "promise": ["and I'll send you", "the full guide"]}
        spec = angles(args.clip, args.out, per=args.per, audio=args.audio, src_start=args.start, pick=args.pick, cta=cta,
                      subject=(list(args.subject) if args.subject else "track"),
                      checklist=not args.no_checklist, hud=not args.no_hud)
        print(f"Angles timeline written: {args.out}  ({spec['duration']}s)")
    elif args.cmd == "render":
        from .render import load
        print(load(args.timeline).render(out=args.out))

if __name__ == "__main__":
    main()
