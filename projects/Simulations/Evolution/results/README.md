# Evolution Lab · Experiment results

[Why the hunters disappear](predators.md) · [Watch The Last Hunter](../shots/Evolution-III.mp4)

These are outcomes of a simulated food web. They describe the specified
rules, seed ranges and time windows. They cannot establish an optimal
lifespan for real animals.

## Do extra years cost offspring?

**Yes at the reef level. The longer-lived trait still spread.** When all
fish could live to 150 seconds, reefs averaged 23.82 fewer births at low
food and 79.25 fewer at high food than reefs with a 75-second limit. Both
groups had at most four offspring per parent. Mixed reefs give a different
test of which age limit spreads.

### Mixed populations

Each cell gives the mean share of late births carrying the 150-second limit
and its 95% bootstrap interval. Each reef started at 50%. The final row
tracks the second marker when both groups have the same age limit.

| Breeding rule | 6 algae/s | 14 algae/s |
| --- | ---: | ---: |
| Unlimited | 91.8% (88.5–94.6) | 91.7% (89.8–93.6) |
| 4 per parent | 83.3% (79.4–87.0) | 80.0% (76.5–83.4) |
| 3 per parent | 71.6% (65.6–77.2) | 66.5% (62.2–70.6) |
| 2 per parent | 70.9% (63.9–77.6) | 58.4% (52.4–64.4) |
| 4 with external meals after the limit | 81.0% (76.2–85.2) | 80.7% (77.9–83.6) |
| 4 with both age limits at 110 s | 52.4% (46.8–57.8) | 52.0% (47.8–56.1) |

The cap of four reduced the longer-lived share relative to unlimited
breeding by 8.5 percentage points at low food and 11.7 points at high food.
The paired 95% intervals for the reductions were 4.4–12.5 and 7.7–15.8
points. The difference between those reductions was uncertain.

**Why a longer lifespan can help.** Among offspring born by 300 seconds,
all had a completed lifetime by 450 seconds. With scarce food, 10.7% of the
75-second group used all four breeding opportunities, compared with 28.5%
of the 150-second group. Including fish that never bred, their mean offspring
counts were 1.47 and 1.96 respectively. With more food the corresponding
shares were 13.2% and 28.9%, with 1.69 and 2.03 offspring. Each child
counts as one parental contribution for each parent.

**Resource cost.** With four breeding opportunities, meals after the
limit averaged 11.6% and 12.2% of all bites in mixed reefs. A control
supplied those meals externally whenever a capped animal reached food.
The shared particle remained available. Total births rose by 32.48 per
reef (95% interval 30.98–34.02) at low food and 72.27 (69.36–75.10) at
high food. The paired change in the long-lived share was −2.36 percentage
points (−7.24 to +2.42) and +0.69 points (−3.68 to +5.09). Those intervals
span zero. This intervention adds energy and can change later encounters.

| Age limits, four per parent | Mean births at 6/s | Mean births at 14/s |
| --- | ---: | ---: |
| All 75 s | 226.23 | 565.64 |
| All 150 s | 202.41 | 486.39 |
| Mixed | 206.42 | 508.00 |
| Mixed with external meals after the limit | 238.91 | 580.27 |

For all-long minus all-short reefs, the 95% intervals for the paired
birth differences were −25.37 to −22.27 and −81.09 to −77.49.

**Design.** Seeds 1001–1128 each ran eight conditions at two food rates.
Each reef started with 48 Shoal, no other species, identical bodies, no
mutation, shared algae and the original area. Two markers were assigned at
random with exactly 24 founders per marker. Initial age, reserves, positions
and food were matched across rules within a seed and rate. The age limit
sets the latest possible death. It has no direct metabolic or fertility
penalty. Different decisions and encounters after the start can change
later random draws.

**Counting.** Birth windows cover (300, 450] seconds and include young
that died. Counting only living fish would favour those with more time
alive. With two offspring per parent and six algae per second, 126 of 128
reefs had late births. The other two contribute to birth totals and
extinction counts, with no defined share. Three reefs in this condition were
empty at 450 seconds. An extinct reef can still have produced late births.
All other conditions had late births in every seed. The low-cap comparisons
are an exploratory extension.

## Which species remain?

Each row summarizes 48 reefs at 900 seconds. The five species columns
count reefs with at least one survivor. The last two columns give the
average species count and mean fraction held by the largest species.

| Area | Resource rules | Food/s | Digestion | Shoal | Lance | Baleen | Oracle | Ember | Species | Largest |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1× | Shared | 32 | 13 s | 0 | 0 | 48 | 0 | 0 | 1.00 | 100.0% |
| 1× | Varied | 32 | 13 s | 45 | 0 | 48 | 30 | 9 | 2.75 | 58.8% |
| 4× | Shared | 32 | 13 s | 2 | 0 | 48 | 32 | 3 | 1.77 | 83.6% |
| 4× | Varied | 32 | 13 s | 38 | 0 | 24 | 39 | 3 | 2.17 | 79.5% |
| 4× | Varied | 48 | 13 s | 35 | 0 | 47 | 47 | 3 | 2.75 | 64.1% |
| 4× | Varied | 48 | 9 s | 40 | 0 | 46 | 36 | 5 | 2.65 | 65.6% |

All 288 reefs had Lance at 60 seconds. Only six had Lance at 300 seconds.
None did at 600 or 900. Faster digestion kept hunters present in more
rich reefs at 180 seconds (43 versus 32), with no lasting rescue.

At fixed input of 32 particles per second, increasing the varied reef's
area from 1× to 4× reduced richness by 0.58 species on average (95%
interval −0.85 to −0.33). Increasing input to 48 in the larger varied
reef recovered 0.58 species (0.31 to 0.85) and reduced the largest
species' share by 15.4 points (9.9 to 20.8). Those comparisons hold
digestion at 13 seconds. The richer setting is the interactive default.

Seeds 2001–2048 used the same 176 founders. Expanding the map at fixed
food and population changes density. Varied reefs combine dietary separation,
clearance for grazing and protection in kelp. This comparison cannot say
which one of those changes matters most. Higher supply also raises the
initial food stock. The richer settings were explored after pilot runs.

### What changed after another 15 minutes?

The same 48 default reefs continued to 1,800 seconds. Mean species count
fell from 2.75 to 2.08. The paired change was −0.67 species (95% interval
−0.81 to −0.52). The largest population grew from 64.1% to 72.8% of its
reef on average, a change of +8.7 percentage points (+6.4 to +11.2).

| Time | Shoal present | Lance | Baleen | Oracle | Ember | At least two species |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 15 min | 35 | 0 | 47 | 47 | 3 | 48 |
| 30 min | 5 | 0 | 47 | 47 | 1 | 47 |

At 30 minutes, 41 reefs had only Baleen and Oracle. In 44 reefs Oracle
led by population, with Shoal leading the other four. The most common
outcome was coexistence with a dominant species. This follow-up adds one
later observation per default seed. Those time points are paired, never
counted as additional independent reefs.

## Can shapes change with no new mutations?

Yes. The same 48 founders in each pair already differed in body depth, fin
span and tail size. Their other genes were fixed. There were no predators,
no kelp, no mutation and ten algae per second. New fish inherited each
shape trait independently from one parent.

| Mean change from founders to births in (300, 450] s | Schooling on | Schooling off | Difference in change, with 95% interval |
| --- | ---: | ---: | ---: |
| Body depth | −0.164 | −0.144 | −0.020 (−0.053 to +0.012) |
| Fin span | +0.062 | +0.157 | −0.095 (−0.127 to −0.066) |
| Tail size | +0.050 | −0.047 | +0.097 (+0.064 to +0.133) |

Across 64 paired seeds (3001–3064), the average shift in tail size changed
direction with schooling. All values use a 0–1 scale. Drift and associations
between traits can affect which particular founder's values spread. The
direction of a change in one reef cannot establish a direct effect on fitness.

## Files and uncertainty

| File | Unit of observation |
| --- | --- |
| [lifespan.csv](lifespan.csv) | One seed, rate and rule per row. The `neutral`, `short_only` and `long_only` arms retain two inert markers. |
| [limits.csv](limits.csv) | Additional limits of two and three offspring per parent. |
| [habitat.csv](habitat.csv) | Four area and habitat combinations sampled at 60, 180, 300, 600 and 900 seconds. |
| [supply.csv](supply.csv) | Two digestion times at higher food input. The default condition continues to 1,800 seconds. |
| [selection.csv](selection.csv) | Group means for founders at zero and all births in successive 150-second windows. |
| [estimates.csv](estimates.csv) | Seed averages, paired changes, contributing seeds, total seeds and bootstrap bounds. |

Each seed gets equal weight. For paired effects, the analysis subtracts
within each seed first. A 95% interval uses percentiles of 5,000 resampled
seed means with random seed 20261230. Intervals describe variation across
simulated starting conditions. They do not measure uncertainty about whether
the rules are realistic. These exploratory intervals have no adjustment
for the number of comparisons.

In the lifespan files, `a` and `b` index the two markers. The `closed` counts
exclude founders and include every birth through 300 seconds. The
`retired_bites` fields cover the full run, including founders and lives
still in progress. Actual shared food depletion is `bites - external_bites`.
In the reef files, `with_pair` counts species with two or more individuals
regardless of fertility. Effective species count is the reciprocal of the
sum of squared population shares. No recorded trial reached the
400-fish ceiling.

## Reproduce

From the Evolution directory, after running the launcher once, use

```bash
.venv/bin/python report.py
.venv/bin/python study.py all --out output/fresh-studies
.venv/bin/python report.py --data output/fresh-studies --out output/fresh-estimates.csv
```

The first command reads the recorded data and writes `output/estimates.csv`.
The next two simulate every reef again and analyse the new files. A full
rerun is CPU intensive. To try a small experiment use
`.venv/bin/python study.py lifespan --first 17 --seeds 3 --out output/small`.
The study runner saves one JSON block per seed and a combined CSV on
completion. The recorded runs used Python 3.12.12.
