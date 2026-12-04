# 10 · Motion graphics

Motion graphics are designed, animated elements made for a specific reel, such as a target that gets hit or a title that builds letter by letter. They are what makes an edit look **designed** rather than templated.

## When to use them

- **Literal metaphors** in a voiceover ("you throw an axe at a wooden target" → animate exactly that).
- **Openers and titles**: series names, event names, dates (when names are allowed).
- **Data and lists**: stats, steps, countdowns, timelines.
- **Scripture and quotes**: designed cards.
- **Brand system**: consistent end cards and lower thirds across a series.

## Building blocks (drawn in PIL, animated per frame)

### 1. Shapes that build in

- **Concentric rings / target:** radii [330, 270, 210, 150, 90, 38] alternating cream (245,240,232) and accent. They scale in with ease-out over 0.45s, plus a drop shadow ring.
- **Lines and underlines:** grow from the centre (`x0 = cx - L*k`, `x1 = cx + L*k`, ease-out over 0.4s).
- **Bars:** grow in width (0 → 14–16px) as an accent tag. Rectangles reveal by wiping.
- **Circles:** stroke draws on (arc 0 → 360° with ease-out). Fills pop in at 1.2 → 1.0.

### 2. Objects in motion

- **Flight on an arc:** linear-plus-ease-in progress `k`, position `lerp(start, end, k)` with `y -= 500·sin(πk)` for the arc, rotation `720·(1-k) - 35°` (2 spins), scale 1.6 → 1.0 (from close to the lens to far away).
- **Impact:** at the hit time, add a shockwave ring (radius 340 → 860, width 10, alpha fading over 0.6s), a second ring 0.12s later, a white flash at 0.5, and a camera shake of 26px.
- **Settle wobble:** rotation `-35 + 9·e^(-6dt)·sin(40dt)`.
- Simple vector **sprites** drawn with polygons (an axe is a handle rectangle, a blade polygon, an edge highlight and a head block). Cache them and rotate and scale per frame.

### 3. Backgrounds

- **Moving grid:** lines every 90px in (28,40,66) on a deep navy (10,14,24), scrolling 60px/s, with a radial colour glow behind the subject (Gaussian 180).
- **Gradient fields:** two-colour radial gradients that drift slowly.
- **Paper / cutout (editorial):** an off-white textured background, cutout photos with white borders and drop shadows, hand-drawn arrows, labels on tape. This is the "editorial motion graphics" look (Higgsfield's skill generates it).

### 4. Kinetic type (see `06-captions-and-typography.md`)

- Letter-by-letter rise, word pops, stacked statements, flicker-on, blur-in pairs, wipe reveals.

### 5. Camera on graphics

The virtual camera works on graphics too: push into the target (1.0 → 1.25 around its centre) while the narration builds, and shake on impact.

## Example: "axe into target" scene (0–3.6s)

```
0.00  grid background scrolling, target rings scale in (0.45 s)
0.20  axe launches from bottom-left, spinning, on an arc          ("throw")
1.50  impact on bullseye: shockwave ×2, flash 0.5, shake 26 px     ("target")
1.50+ axe wobbles and settles at -35°
2.40  camera pushes into target 1.0→1.25 (ease-out 1.2 s)          ("it might get")
3.10  "STUCK." red, RGB glitch slice + shake 34 px                 ("stuck")
3.60  hard cut to footage
```

Caption words sit below the graphic at about 0.76H, so the graphic owns the upper two thirds.

## Generated motion graphics (AI)

When a scene can't be drawn simply (realistic objects, a historical montage, complex illustration), generate it:

- **Higgsfield Editorial Motion Graphics** (MCP): faceless explainer scenes with cutouts, labels, diagrams and timelines, with voiceover and subtitles.
- **OpenMontage**: scene plans, generated assets and Remotion/HyperFrames composition.

Then treat the generated clip like footage: grade it to the house look, cut it on the beat and put house captions over it. Never generate real people's faces or the creator's name.

## Design rules

- **Two or three colours:** background, white and one accent.
- **Flat and bold** shapes with soft shadows. No bevels or gradients on text.
- **Motion has a purpose:** every element enters in a way that relates to the narration.
- **Graphics land on words or beats**, never just at random times.
- **Hold a finished frame** for at least 0.5s so it registers before it moves on.
