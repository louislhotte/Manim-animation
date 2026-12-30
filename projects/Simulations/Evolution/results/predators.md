# Why do the hunters disappear?

[Watch The Last Hunter](../shots/Evolution-III.mp4) · [Find a shot](../shots/chapter-three.md)

**A hunter can starve while digesting a successful catch.** In 32 runs of
the default reef, hunters saw edible fish on 97.7% of the decisions when
they could hunt. Their meals supplied just **91.75%** of their combined
energy use for swimming and basic metabolism. All 32 populations died out
within four minutes.

A smaller reef with abundant, medium-sized prey sustained both species for
longer. In one lagoon they were still reproducing after half an hour. On
32 fresh seeds, eight passed the same test at 15 minutes and none at 30.
There is evidence of prolonged coexistence here. Its duration is uncertain
and no setting tested established a lasting equilibrium.

**Four different species can win in the same environment.** In the delta,
Shoal, Baleen, Oracle and Ember each held a majority in at least one
one-hour run. The predators, Lance, never achieved a late majority in the
five-species experiments.

## The cost of the chase

The [life histories](predators.csv) cover 384 founders and 238 new hunters
on the default 2,560 × 1,440 reef, seeds 5001–5032. Each starts with 72
Shoal, 12 Lance, 18 Baleen, 30 Oracle and 44 Ember. There are 48 new food
items per second, split between algae and plankton. Digestion takes 13
seconds. Founder shape variation is 0.20 and mutation probability is 22%
per trait.

| Measurement | Result |
| --- | ---: |
| Last hunter to die, earliest / median / latest reef | 127.5 / 197.4 / 224.7 s |
| Starved / reached lifespan / eaten | 400 / 222 / 0 |
| Captures | 3,027 |
| Edible fish in view when hungry and able to hunt | 40,826 / 41,778 decisions |
| Food stored per second of hunter life | 3.865 energy units |
| Metabolism and movement per second of hunter life | 4.213 energy units |
| Additional energy paid to produce offspring per second of hunter life | 0.460 energy units |

These are pooled rates. Each individual reef also had a feeding deficit.
The comparison excludes starting reserves and counts only energy the
hunter could store. The breeding payment is a cost to the parents. Some
of it becomes the newborn's starting reserve.

Swimming cost rises with the square of speed. Hunters can catch other
species shorter than 84% of their own length. A meal supplies up to 70%
of the victim's energy capacity, limited by space in the hunter's reserve.
A small catch triggers the same digestive delay as a large one.

The [encounter log](encounters.csv) shows why that matters. In seed 5001,
Lance 74 catches its sixth fish at 71.8 seconds. Its reserve rises from
1.85% to 36.13%. The next hunt can only begin at 84.8 seconds. The
hunter starves at 81.5. Across all default runs, 89 previously fed
hunters starved while unable to strike. A failed strike can also cause
a short delay, so this counter alone cannot identify the cause of each death.

**Survival still leaves the problem of finding a mate.** A pair must meet,
both mature, recovered and carrying at least 73% reserves. Both pay 34%
of capacity. Among decisions after the age and recovery checks, 25.9%
met the energy requirement. Of those, 8.0% led to courtship. On 73.5%,
another eligible hunter existed outside sight. These percentages count
decisions, so a long-lived fish contributes more than a short-lived one.

## How long can both species reproduce?

The cove starts with 12 Lance and 140 Ember, a 1,280 × 720 map, 36 algae
per second, one shared food source, 0.04 founder shape variation and 2%
mutation per trait. Only the interval after a kill changes across these
[paired trials](coexistence.csv). Each column counts successful reefs out
of 24, seeds 7101–7124. The median measures time to the last hunter's death.

| Digestion | 5 min | 10 min | 15 min | 30 min | Median | Outcome at 30 min |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [13 s](feeding-fast.csv) | 0 | 0 | 0 | 0 | 176.15 s | 24 empty |
| [14.7 s](feeding-cove.csv) | 22 | 10 | 2 | 0 | 581.40 s | 13 empty, 11 Ember only |
| [16 s](feeding-slow.csv) | 15 | 0 | 0 | 0 | 342.15 s | 24 Ember only |

At 13 seconds, the hunters depleted the grazers and then starved or aged
out. Edible fish were visible in only 38.9% of eligible hunting decisions.
At 16 seconds that fraction reached 100%, yet predators still declined.
The middle setting sustained feeding and births longest of these three.
Visibility there was 78.5%. The most effective feeding rate for a single
hunter can leave too few fish for the next generation.

### A long run and a replication

The lagoon starts with 120 Ember and 12 Lance, 32 algae per second,
14.9 seconds between meals, lifespan bounds of 115–163 seconds, 0.02
founder shape variation and 0.5% mutation per inherited trait. Several
parameters changed together, so the comparison with the cove cannot
isolate the effect of any one of them.

[Seed 17](lagoon-17.csv) was selected because it lasted unusually long.
After 30 minutes there were **four Lance and 205 Ember**, with six hunter
births and 52 kills in the last 150 seconds. The deepest living hunter
line had reached generation 61. The second-to-last hunter died at 1,913
seconds. The last one caught another fish at 2,024.8 and aged out at
2,027.1. From the moment it lost its last potential mate, recovery was
impossible in this closed population.

In [32 fresh runs](lagoon.csv), seeds 7301–7332, 26 qualified at five
minutes, 17 at ten and eight at fifteen. By 30 minutes, 16 reefs were
empty and the other 16 contained only Ember. The 95% Wilson intervals
for the probability of passing the test were 13.3–42.1% at 15 minutes
and 0–10.7% at 30. A zero count still allows rare successes.

### Can extra algae prevent collapse?

The [food comparison](lagoon-food.csv) reuses the 32 fresh seeds above,
changing only the algae input. The counts give lagoons that still met
the feeding and reproduction test out of 32 at each time.

| Algae per second | 5 min | 10 min | 15 min | 20 min | 25 min | 30 min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 26 | 24 | 14 | 5 | 0 | 0 | 0 |
| 32 | 26 | 17 | 8 | 0 | 0 | 0 |
| 38 | 32 | 23 | 8 | 2 | 1 | 0 |

An early advantage disappeared. At five minutes every high-food lagoon
qualified. At 15 minutes both higher rates passed in eight runs, yet only
two seeds, 7304 and 7322, passed at both rates. Six gained a qualifying
population and six lost one when food increased from 32 to 38. More food
changed which populations survived without improving that total. The
last qualifying high-food run reached 25 minutes. All 96 lagoons had
lost their predators by 30 minutes.

### Other checks

- [Mutation](mutation.csv) used the same 24 cove seeds. With founder
  differences still present, disabling new mutations produced five
  qualifying reefs at 15 minutes. A 22% rate produced one. Neither
  setting produced a qualifying reef at 30 minutes. One lone hunter
  remained in a run without mutation.
- [Other food webs](alternatives.csv) included a third species in the bank,
  wider variation in the cove and a lower food supply. The bank retained
  feeding and breeding in one run at ten minutes and none at 15.
  In the sparse cove, seed 7103 still had 20 hunters and 40 Ember at 15
  minutes. The last Ember was eaten at 966.4 seconds. The last hunter
  starved 34.8 seconds later.
- [Lifespan and variation](longevity.csv) compared 24 more matched seeds,
  7201–7224. Reducing the initial Ember count to 120 and food to 32 per
  second gave three qualifying runs at 15 minutes. Narrowing lifespan
  bounds to 115–163 gave three again. Also lowering mutation to 0.5%
  gave one. None qualified at 30 minutes.

## Can any species win?

All five species start with the default counts. The compact environments
below have the same total supply of 26 food items per second. The shared
reef has one food source. The inlet adds kelp shelter and partitions food
into algae and plankton. The delta changes only the inlet's digestion
delay, from 10 to 12 seconds.

| Reef and observation | Seeds | Shoal | Baleen | Oracle | Ember | Lance | No majority |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Shared, 15 min](dominance.csv) | 32 | 0 | 32 | 0 | 0 | 0 | 0 |
| [Inlet, 15 min](dominance.csv) | 32 | 17 | 14 | 1 | 0 | 0 | 0 |
| [Inlet, 60 min](inlet-hour.csv) | 32 | 17 | 14 | 1 | 0 | 0 | 0 |
| [Delta, 15 min](intermediate.csv) | 32 | 17 | 3 | 3 | 1 | 0 | 8 |
| [Delta, 60 min](delta-hour.csv) | 32 | 21 | 3 | 5 | 3 | 0 | 0 |
| [Delta, 15 min](intermediate.csv) | 64 | 31 | 5 | 9 | 4 | 0 | 15 |
| [Delta, 60 min](delta-hour.csv) | 64 | 36 | 5 | 15 | 8 | 0 | 0 |

The film compares the same 32 seeds, 7001–7032. The 64-seed sample
includes those 32 and another 32 through 7064. Each inlet seed kept
its 15-minute winner through every later window.

**Did the delta winners last?** All 49 reefs with a majority at 15
minutes retained it through every subsequent window. Of the 15 still
undecided, six went to Oracle, five to Shoal and four to Ember. At
30 minutes three reefs still lacked a majority. During the final
15 minutes, every one of the 64 reefs had the same winner at all 19
censuses. That checks persistence beyond the final snapshot. Changes
between 50-second counts could still go undetected.

One case shows why the time horizon matters. In delta seed 7001, Shoal
led at five minutes. By ten minutes there was no consistent majority.
Oracle led at fifteen and stayed ahead through the hour. The same seed
in the inlet kept its Shoal majority.

The four shots at one hour show 7004, 7003, 7001 and 7028. Starting
body shapes, positions, food placement, encounters and inheritance all
depend on the seed. Several outcomes are possible under identical
rules. These trials cannot separate the effects of chance from selection
or establish that each winner is equally likely.

## What counts as evidence?

A checkpoint covers the preceding 150 seconds. The engine counts fish
at the start, then every 50 seconds through the end.

- **Coexistence** requires at least two hunters and at least two fish of
  one prey species at all four counts. Both species must have reproduced
  in that window. Hunters must have eaten a member of that prey species,
  and at least two edible members must remain at the end.
- **Dominance** requires one species to hold more than half of all
  living fish at all four counts. A tie, an empty reef or a changing
  majority gets no winner. This measures numbers of animals, irrespective
  of their biomass or energy use.
- **No rescue** means no replacement fish, feeding subsidy, minimum
  population or bonus for a declining species. The same simulation
  controls the viewer, the measurements and the film. The 400-fish limit
  invalidates a trial if reached. None of the recorded trials hit it.

The study covers 840 combinations of settings and seed across the measured
batches, plus the selected lagoon example. Longer follow-ups and detailed
feeding logs for the same runs are counted once. Some seeds recur across
settings to control the initial conditions. The 840 runs cannot be pooled
as independent estimates of the same probability. Settings were explored
in stages, so the best observed result is a candidate for replication.

## Reproduce the experiments

From the Evolution directory, use the launcher for one reef and the
Python modules for batches. Each CSV command requires a fresh destination.
The full runs can take several minutes. Shorten a batch with `--seeds 1`.
The engine runs ten fixed steps per simulated second.

```bash
./render.sh --reef lagoon --seed 17 --headless --seconds 1800 --out output/lagoon-17
.venv/bin/python -m evolution.predator_audit --out output/default-feeding.csv
.venv/bin/python -m evolution.ecology --out output/dominance.csv
.venv/bin/python -m evolution.ecology --reefs inlet --seconds 3600 --out output/inlet.csv
.venv/bin/python -m evolution.ecology --reefs delta --seeds 64 --seconds 3600 --out output/delta.csv
.venv/bin/python -m evolution.ecology --reefs fast cove slow --first 7101 --seeds 24 --seconds 1800 --out output/cove.csv
.venv/bin/python -m evolution.ecology --reefs lean lagoon rich --first 7301 --seeds 32 --seconds 1800 --out output/lagoon-food.csv
.venv/bin/python -m films.predators.encounters --out output/encounters.csv
```

For the cove feeding logs, use `evolution.predator_audit` with
`--reef cove --first 7101 --seeds 24 --seconds 1800`, then repeat with
`fast` and `slow`. The two one-hour CSVs store only the observations
after 900 seconds. Earlier rows are in the linked 15-minute files.

The [additional five-species trials](foraging.csv) use `shallows harbour`
on 7001–7064. The [intermediate settings](intermediate.csv) use
`delta sound` on those same seeds. Run `bank variable sparse` for 900
seconds and `inherited mutating` for 1,800 on 7101–7124. Run
`nursery narrow gradual` for 1,800 on 7201–7224. The selected lagoon
uses `--reefs lagoon --first 17 --seeds 1 --seconds 3600`.
