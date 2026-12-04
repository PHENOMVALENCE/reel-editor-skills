# 08 · Transitions catalogue

A transition is punctuation. Most cuts should be **hard cuts on the beat**; save styled transitions for section changes and big moments. A reel where every cut is a special transition looks like a template.

Each entry below gives its parameters and when to use it. Code helpers are in `engine/reelkit/fx.py`.

## Everyday cuts

| Transition | Recipe | Use |
|---|---|---|
| **Hard cut on the beat** | Switch the source at `bt(k)` | 80% of cuts |
| **Zoom settle** | New shot starts at 1.06–1.08 and eases to 1.0 over 0.2–0.25s | Every montage cut. Adds energy for free |
| **Flash cut** | White overlay, alpha 0.35 (minimal), 0.55 (standard) or 0.9 (teaser), fading over 2–3 frames | Montage cuts, impacts |
| **Chroma glitch cut** | Red +18px, blue -18px, fading over 3 frames | Pairs with a flash. Modern, edgy |
| **Match cut** | Cut from a motion to a matching motion (kick → kick, turn → turn, circle → circle) | Shows craft. Plan it from the contact sheets |
| **J-cut / L-cut** | Audio from the next clip starts before (J) or continues after (L) the picture cut | Talking heads, sermons, docs. Smooths speech |
| **Cut on action** | Cut mid-movement so the motion carries across | Sport, dance |

## Section transitions

| Transition | Recipe | Use |
|---|---|---|
| **Whip out (zoom-blur-flash)** | Over 0.3s: zoom to +25% (ease-in), Gaussian blur to 14, tint flash (255,200,220) to full. The next section fades in from the tint over 0.25s | Hook → body |
| **Flash to white** | White alpha ramps to 1 over the last 0.12–0.2s, then the next section fades from white over 0.2s | Payoff line → drop |
| **Cut to black** | Hard cut to near-black (8,8,10) with a 2-frame white flash at the start | Payoff text cards ("not a Chance.") |
| **Dip to black** | Fade out 0.3s, hold 0.1s, fade in 0.3s | Church, emotional, time passing |
| **Cross-dissolve** | `Image.blend(a, b, k)` over 0.5–1s | Church, worship, slow pieces |
| **Light leak** | Blurred warm gradient blob (orange or gold) screened over the frame, moving across in about 0.6s | Church, nostalgia, warm moments |
| **Push / slide** | The outgoing frame moves off-screen as the incoming one moves in (ease-in-out, 0.25s), with motion blur | Lists, "next" moments |
| **Spin / rotate blur** | Rotate the outgoing frame 0 → 25° with blur, the incoming one -25° → 0 | Hype only. Use rarely |
| **Mask reveal** | The incoming shot is revealed through an expanding circle or rectangle (ease-out, 0.3s) | Graphics-heavy reels |
| **Luma fade** | `xfade=transition=fadeblack` or `fadewhite` | Quick ffmpeg-only builds |

ffmpeg `xfade` names you can use for fast ffmpeg-only edits: `fade, fadeblack, fadewhite, wipeleft, slideup, circleopen, radial, smoothleft, zoomin, pixelize, hblur, distance`.

```bash
ffmpeg -i a.mp4 -i b.mp4 -filter_complex "[0][1]xfade=transition=zoomin:duration=0.3:offset=2.7" out.mp4
```

## Build transitions (into the drop or end)

| Transition | Recipe |
|---|---|
| **Strobe build** | Cuts every ½ beat for 2–4 beats, then every ¼ beat until the hit. Every other cut is black-and-white. Zoom creeps in 1.5% per cut. Flash (0.6–0.9) plus chroma on each cut. Big words pop on beats ("ARE · YOU · READY?"). Ends on a white hit |
| **Darken before the build** | Over the last 0.7s of the hero shot, black overlay alpha 0 → 110 |
| **Accelerating glimpses** | Black screen with footage flashes whose gaps shrink: 0.6s → 0.4s → 0.2s → 0.1s |
| **Freeze then release** | Freeze frame plus punch-in for ½ beat, then release into motion on the beat |

## Pairing transitions with sound

| Visual | Sound |
|---|---|
| Whip | Whoosh (band-passed noise, 0.25s) |
| Flash | Hit (short kick with a noise transient) |
| Strobe | Riser plus ticks, ending on a sub boom |
| Dip to black | Reverb tail or silence |
| Cut to black (payoff) | Drop-out (½ beat of silence), then the downbeat |

## Rules

1. **Hard cuts are the default.** Styled transitions mark changes.
2. **One transition family per reel** (for example flash + chroma, or dissolve + light leak). Mixing families looks like an amateur edit.
3. Transitions sit **on the beat**. A whip starts 0.3s before the beat so the new shot lands on it.
4. Church and emotional pieces: dissolves, dips and light leaks. No glitches, no strobes.
5. Check after upload: motion blur, speed ramps and layered textures can lose detail in platform compression, so the subject, text and reveal must still be clear.
