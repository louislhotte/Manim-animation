# 12 · Try a different hypothesis

[Play the lab walkthrough](12-laboratory.mp4) · 26 seconds · 1080p30 · Seed 17

**Montage cue** · Start at 20 simulated seconds. At 00:02 the clock pauses.
At 00:03 the cursor picks young Shoal #231. At 00:05 the camera follows it
and a small map shows where it swims. At 00:09 the family view puts its two
parents alongside it. At 00:15 the experiment editor opens. At 00:17 the
lifespan preset sets equal groups. At 00:20 the experiment begins, then the
viewer accelerates to 25×.

**Narration** · The young fish inherited traits from both parents. Gold
marks the traits that mutated. Another experiment starts with two groups
that differ only in their inherited age limit. The blue and gold dots follow
those lineages. The panel counts founders, survivors and recent births
separately. Changing the breeding limit gives the question another test.

**Evidence** · The walkthrough uses the same event handlers as the live
Python viewer. The family view pauses time. The second experiment resets
the population and retains seed 17. Its recent birth count includes young
that died. One seed can drift far from a multi-reef average.

**Recreate** · Run `.venv/bin/python -m films.lab`. To try it live, run
`./render.sh`, select a swimmer born in the reef and choose **Compare parents**.
Then choose **New experiment** and **Lifespan preset**. Use **C** to alternate
between the species and age panels in this preset.
