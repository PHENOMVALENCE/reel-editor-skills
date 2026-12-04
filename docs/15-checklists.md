# 15 · Checklists

## Intake (before editing)
- [ ] What is it? Solo, church, talking head, teaser or highlights. What's the message?
- [ ] Where will it post? (Reels, TikTok, Shorts, Stories)
- [ ] Length target (default 20–30s).
- [ ] Any **names, handles, faces or places that must not appear?**
- [ ] Audio: supplied, in the clips, or synthesized? Any reference reel to copy the style of?
- [ ] Hook idea or POV line? Captions or voiceover script?

## Selection
- [ ] Contact sheets reviewed for every clip.
- [ ] `reelkit analyze` run, with the top moments checked by eye (scores can't see story).
- [ ] Dead footage excluded (black heads, shaky phone-on-the-ground tails, blur).
- [ ] Hero shot chosen (60fps or the best-looking shot).
- [ ] Every clip used at least once, and the best 10% used twice.

## Audio
- [ ] Beat grid computed over the music part. BPM believable (70–180).
- [ ] Payoff line and end card on the strongest hits.
- [ ] Voice clean, music ducked under the voice.
- [ ] -14 LUFS, no clipping, fade out.

## Captions
- [ ] One hero word per phrase. Accent on the word with the feeling.
- [ ] Timed to speech (or to half-beats).
- [ ] Inside the safe zone. Not covering faces or the ball at key moments.
- [ ] No text running off the edge. Baselines line up.
- [ ] Readable at playback speed with the sound off.

## Look and motion
- [ ] Every clip graded the same way. Accent colour used consistently.
- [ ] One transition family. Hard cuts are the default.
- [ ] Effects mark moments (punch-ins, flashes, shake), not run constantly.
- [ ] Burned-in handles or names blurred.

## Final
- [ ] Preview stills sheet checked.
- [ ] ffprobe: 1080×1920, 30fps, video and audio streams, expected duration.
- [ ] Final contact sheet checked.
- [ ] First 3 seconds: does it hook with the sound off?
- [ ] Delivered with one line on what it is, one trade-off and one next step.

## Common mistakes → fixes

| Mistake | Fix |
|---|---|
| Slow intro or logo first | Open on motion or the payoff; put the POV text over action |
| Captions everywhere, all the same size | Hierarchy: small connectors plus one hero word |
| Every cut is a fancy transition | Hard cuts on beats. Transitions only at section changes |
| Cuts off the beat | Snap to `b0 + k·bp` |
| Text under the platform UI | Safe zone: about 0.11–0.80H, at least 120px from the right edge |
| Phone footage looks soft | Lanczos upscale, unsharp, use it in fast cuts, denoise night footage |
| Shaky ending included | Trim tails; the analyzer tags `shaky` and `dead` |
| Too many effects | One signature effect per reel, plus the basics |
| Copyrighted song gets muted | Post without sound, then add it in the app with "Use audio" |
| A name or handle visible | `blur` regions on the segment, or avoid that range |
