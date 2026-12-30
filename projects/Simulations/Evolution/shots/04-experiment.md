# 04 · How long between hunts?

[Play the comparison](04-experiment.mp4) · 24 seconds · 1080p30 · Seed 17

The two reefs start with identical animals and algae. The left hunter must
wait seven simulated seconds after a catch, the right hunter thirteen. Every
four seconds the replay cuts forward. The charts include the intervening
seconds. The wait is a minimum. A hunter still needs an opportunity to feed.

**Montage cue** · Start at 00:04, near the first minute of simulated time.
The short wait supports more hunters at first. Cut to 00:12, around three
minutes. On the left only blue filter feeders remain. On the right three
species still share the water. Stay to 00:24 for the reversal.

**Narration** · A shorter wait between catches gives the hunters an early lead.
Then their food runs out. The slower hunters leave more grazers behind. Even
that advantage disappears in this reef by the five-minute mark.

**Recreate** · Run `.venv/bin/python -m evolution.comparison`. The two tanks use
seed 17. The same command repeats the experiment for seeds 2 and 7, saving all
six time series and settings under `output/comparison`.

| Seed | 7-second wait at 300 s | 13-second wait at 300 s |
| --- | --- | --- |
| 17 | 48 Baleen | 72 Baleen |
| 2 | 88 Baleen | 6 Shoal, 36 Baleen, 4 Oracle |
| 7 | 70 Baleen | 11 Shoal, 32 Baleen, 12 Oracle |

The giant filter feeders start too large for the hunters, can feed over a
wider radius and use little energy while swimming. Their advantage is built
into this model. Three paired trials illustrate sensitivity to one rule.
They cannot establish a universal winner or stable coexistence.
