# 11 · Selection on existing variation

[Play the tail comparison](11-selection.mp4) · 24 seconds · 1080p30 · Seed 3001 and 64 matched pairs

**Montage cue** · Start on founder #34. At 00:04, 00:08 and 00:12, each new
set of dots represents all births in the next 150 seconds. Gold identifies
the original tail value. At 00:16 hold the paired change chart. The final
row changes direction when schooling is turned off.

**Narration** · The founders already differ, and new mutations are off. One
tail value starts in just one fish. Three cohorts later, every newborn in
this reef has inherited it. Across many reefs, the young had slimmer bodies.
The direction of change in tail size depended on whether the fish travelled
in schools.

**Evidence** · The film tracks the most common tail value in the final birth
window back to a single founder. The choice was made after observing the
outcome. Its frequency went from 1 of 48 founders to 24 of 145, 87 of 131 and
123 of 123 newborns. The portrait shows the first carrier in each cohort.
It shows the actual combination of traits that carrier inherited.

Each pair of reefs started with the same 48 Shoal and no predators. The
three shape traits varied among founders. Each trait was inherited from
one parent with zero mutation. There was no kelp or diet split. Every reef
received ten food particles per second. The last chart compares each reef's
average newborn traits in (300, 450] seconds with its own founders.

On the 0–1 scale, mean tail size changed by +0.050 with schooling and
−0.047 without. The paired difference in change was +0.097, with a 95%
bootstrap interval of +0.064 to +0.133. The particular tail in the opening
example could have spread through drift or association with other traits.
The repeatable result is the change in the average under these rules.

**Recreate** · Run `.venv/bin/python -m films.selection`. For the example
reef, use `./render.sh --seed 3001 --founders 48 0 0 0 0 --map-scale 1
--no-habitats --variation 0.2 --mutation 0 --algae 10`. Add
`--no-schooling` for the matched comparison.
