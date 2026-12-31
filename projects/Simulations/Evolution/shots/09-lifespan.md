# 09 · Does a shorter life help?

[Play the lifespan experiment](09-lifespan.mp4) · 47 seconds · 1080p30 · 128 paired seeds

**Montage cue** · Start with 24 fish in each group. At 00:06 compare
reefs with just one age limit. At 00:14 switch to mixed reefs and replace
food consumed after the fourth birth. At 00:22 watch the share of late births
as the breeding limit falls. At 00:32 compare completed lives. At 00:39
check the neutral marker against the inherited age limit.

**Narration** · The idea makes sense at the scale of a reef. A fish that
has finished breeding still consumes food. When all the fish could live
longer, fewer young were born. Supplying extra food after the fourth birth
also gave the next generation a boost. But life in a mixed population
follows a different pattern. Many fish never get four chances to breed.
The ones that can live longer have more time to find a partner, recover
their energy and try again. Even with a limit of four, about four out of
five late births inherited the longer lifespan.

**Evidence** · The 48 founders are identical in all genes except the age
marker. Ages are ceilings, so either group can starve sooner. All runs last
450 simulated seconds. Late births include every offspring born after
300 seconds through 450 seconds, including offspring that died before the
end. The charts give each seed equal weight.

The 150-second limit started at 50% and averaged 83.3% and 80.0% among late
births with four breeding opportunities, at six and fourteen algae per
second respectively. In the equal-age control, the second marker averaged
52.4% and 52.0%. Both control intervals include 50%. Under the tightest
limit and scarce food, two reefs had no late births. Their shares are
undefined. Three reefs in that condition were empty at the end.

The cost to total births and the advantage to an inherited trait can coexist.
Reducing the breeding limit weakened the advantage. None of the tested
mixed conditions put the average share of the longer-lived group below 50%.

**Recreate** · Run `.venv/bin/python -m films.limits` with the recorded
measurements. The [experiment guide](../results/README.md) includes the
controls, paired intervals and commands for fresh runs.
