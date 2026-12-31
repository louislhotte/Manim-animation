# 07 · From one shape to many

[Play the inheritance comparison](07-shapes.mp4) · 26 seconds · 1080p30 · Seed 17

**Montage cue** · Start on 48 identical Shoal. At 00:04 the clock restarts
and two reefs run for four simulated minutes. Dots overlap when fish share a
value. The small vertical offsets help separate them. Cut at 00:13 to the
family, then hold the three contrasting silhouettes from 00:20.

**Narration** · The founders all have the same body. Without mutation, every
descendant keeps it. In the second reef, the offspring inherit each trait
from one parent. This young fish got its deep body from one and its tail from
the other. Its fins changed at birth. Four minutes in, a narrow fish with
long fins and a deep fish with short fins still share the same water.

**Evidence** · Both trials start with zero variation, one species, ten food
particles per second and the original area. The mutation probability per trait
is zero on the left and 40% on the right, deliberately high for visibility.
The full living populations have matching spreads of zero at the start. At
240 s the three standard deviations on the right are 0.31, 0.22 and 0.18.
All three remain zero on the left. The family of #230 shows actual inheritance
at 199 s. Gold highlights mutation among the three displayed shape traits.

The final trio shows the two most different living shapes and a fish near
their midpoint. Portraits use equal lengths. The speed calculation also uses
inherited length, streamlining and muscle. This run illustrates how variation
arises. It cannot establish which shape is favoured.

**Recreate** · Run `.venv/bin/python -m films.forms`. To inspect the two
reefs in the viewer, launch `./render.sh --founders 48 0 0 0 0 --map-scale 1
--no-habitats --variation 0 --algae 10 --mutation 0.4`, then repeat with
`--mutation 0`.
