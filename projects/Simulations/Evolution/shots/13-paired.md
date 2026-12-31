# 13 · Film a paired experiment

[Play both reefs](13-paired.mp4) · 30 seconds · 1080p30 · Seed 17

**Montage cue** · Start on the identical groups. The left reef limits each
parent to four births. On the right the limit is removed. At 00:10 each
chart has its first complete 150-second birth window. At 00:20 the final
birth window begins. Hold the totals at 00:30.

**Narration** · The same 48 swimmers enter each reef. Only the number of
times they can breed changes. The counters above measure all births.
The bars below track the inherited age limit in the most recent births.
Both bars can end up entirely gold even when the reefs produce different
numbers of young.

**Evidence** · This seed produced 193 births with the cap and 229 without.
The last 150 seconds contained 64 and 75 births respectively. All of them
inherited the 150-second age limit. The result illustrates how much a
single seed can differ from an average.

**Recreate** · Run `.venv/bin/python -m films.paired` for the recorded example.
To film a different hypothesis, save two runs and replace the paths below.

```bash
./render.sh --headless --lifespan-trial --seconds 450 --out output/capped
./render.sh --headless --replay output/capped --brood-limit 0 --out output/unlimited
.venv/bin/python -m films.paired output/capped output/unlimited --out output/comparison.mp4
```

With fixed lifespan markers, the panels count young of each group. Other
experiments show the five living populations. The renderer rejects different
seeds, unequal durations and comparisons that change more than one setting.
