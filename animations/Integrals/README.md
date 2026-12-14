# Seeing Integrals

An integral is area, built one thin slice at a time. A no-voiceover, house-style Manim film built on `manimx`.

## What it teaches

1. **Problem**: ...
2. **Mechanism**: ...
3. **Payoff**: ...

## Storyboard

See the docstring at the top of `integrals.py` (question, hero visual, motion,
takeaway per scene; the persistent motif; the data source).

## Scenes

`Intro · Problem · Mechanism · Payoff · Outro`, each renderable alone;
`IntegralsFilm` is the whole film.

## Render

```bash
./render.sh problem --quick --check   # layout pass + edge scan + contact sheet
./render.sh                           # whole film, 480p
./render.sh full -q h                 # final 1080p60 (slow: run in background)
```

Pacing knobs: `IN_READ` (reading hold), `IN_DELAY` (rhythm),
`IN_QUICK=1` / `--quick` (collapse holds).

**Measured runtime:** TODO (`ffprobe` the final render).

## Sources

TODO: every number on screen, and where it comes from.

## Scenes, sources, runtime

1. Slices: y = x² on [0, 2], left sums with 4, 8, 16, 64 rectangles (1.750, 2.188, 2.427, 2.604) against 8/3.
2. The squeeze: lower and upper sums close on 8/3; log chart of left-edge error (÷2 per doubling) vs midpoint error (÷4).
3. Running area: A(x) = x³/3 traced live; its tangent slope equals the curve's height f(x).
4. Any curve: sin on [0, π] (2), sin on [0, 2π] (signed, 0), e^(-x²) on [-3, 3] (1.772, no closed form), 1/x on [1, e] (1).
5. Volume (3D): z = x² + y² over [0, 2]² as 2², 4², 8², 16² columns (4.00, 7.00, 8.75, 9.69) vs 32/3.
6. Solids of revolution (3D): y = x² spun round the x-axis as 4 to 32 discs (9.62 to 18.57) vs 32π/5.

All numbers are computed and asserted in `integrals.py`. `./render.sh full` stitches the scenes.
Voiced with Kokoro (`af_heart`, speed 0.95) through `tools/narration/`; script in `integrals.py` (`VO`),
rhythm in `narration/voice.json`. Measured runtime at 1080p60: 3:32 (211.7 s).
Result: `media/Integrals_1080p60-narrated.mp4` (+ `.srt`). Always render with caching off
(`manim.cfg`): a cached partial movie once made a scene 3 frames shorter than its cues.
