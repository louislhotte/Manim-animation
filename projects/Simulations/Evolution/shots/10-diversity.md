# 10 · Who remains?

[Play the reef comparison](10-diversity.mp4) · 41 seconds · 1080p30 · 48 matched seeds

**Montage cue** · Start with two reefs seeded identically. Four real-time
windows end at simulation times 4, 60, 300 and 900 seconds. At 00:16 the
table replaces the single seed with counts across 48 reefs per setting.
At 00:25 compare the number of surviving species with the share held by
the largest population. At 00:34 the default reefs continue to 30 minutes.

**Narration** · The same animals enter two reefs with the same food budget.
On the left, grazers share one food source. On the right, kelp offers cover
and filter feeders have their own diet. In this example, a different species
takes the lead. Across many reefs, giving the fish more room also puts the
food farther apart. A larger food supply helps several species persist.
The fast hunters disappear. And even when two species survive together, one
of them usually dominates.

**Evidence** · In seed 2001 at 900 seconds, shared food left 137 Baleen
and 33 Oracle. The varied reef held 79 Oracle and 19 Ember. This comparison
combines changes to diet and shelter. In both cases the larger map received
32 particles per second.

Across the six conditions and 48 seeds, all 288 reefs still had hunters
after one minute. None had any after ten minutes. The default varied reef
with 48 food particles per second had 2.75 species on average at 15 minutes.
At 30 minutes, 47 of 48 reefs had at least two species, with Oracle the
largest population in 44. Shoal remained in only five. Survival at a fixed
time cannot establish permanent coexistence.

**Recreate** · Run `.venv/bin/python -m films.diversity`. To inspect the two
starting worlds use `./render.sh --seed 2001 --algae 32 --no-habitats` and
`./render.sh --seed 2001 --algae 32 --habitats`. The
[experiment guide](../results/README.md) includes the full set of conditions.
