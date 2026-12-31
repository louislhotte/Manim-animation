# Evolution Lab

A Python aquarium for testing how body shape, behaviour, food and breeding
limits affect which fish leave descendants.

[Watch Evolution Lab · 10:25](shots/feature/Evolution-Lab.mp4) · [Smaller copy](shots/feature/Evolution-Lab-30fps.mp4) · [All 28 shots and three replays](shots/feature/README.md) · [Spoken script](shots/feature/voiceover.md) · [Editing kit](output/Evolution-Lab-feature.zip)

Five illustrated species give way to a school of 176 fish. The camera follows them into the reef, then zooms into each of four rules and three experiments. The complete 25× replays start at **03:25**, **07:02** and **09:10**. The first keeps all 64 reefs in view. Both exports are subtitle-free.

## Earlier cuts

[Revised four-minute cut](shots/recut/Evolution-Lab-readthrough.mp4) · [Voiceover table](shots/recut/voiceover.md) · [Shot-by-shot direction and eight clips](shots/recut/direction.md) · [Revised editing kit](output/Evolution-Lab-recut.zip)

The earlier readthrough shows the narration as captions below the picture. The audio contains underwater ambience and effects. The original narrated film remains available below.

[Watch Evolution Lab](shots/Evolution-Lab.mp4) · [Montage guide](shots/tech-demo.md) · [English captions](shots/Evolution-Lab.srt) · [Editing kit](output/Evolution-Lab.zip)

The four-minute tech demo follows one fast hunter and pulls back to 64
independent reefs. It compares survival, breeding and inheritance across
three experiments. The montage guide includes each clip and the commands
for regenerating the film.

[Watch The Last Hunter](shots/Evolution-III.mp4) · [Predator experiments](results/predators.md) · [Chapter three montage guide](shots/chapter-three.md) · [Chapters one and two](shots/Evolution-Full.mp4)

## Replay the predator experiments

From this directory, open the lagoon that sustained hunters for 30 minutes
or compare the four different winners in the same delta environment.
The launcher accepts overrides such as `--digestion 14.7` or `--mutation 0`.

```bash
./render.sh --reef lagoon --seed 17
./render.sh --reef delta --seed 7028
```

For the other delta majorities, use seeds 7004, 7003 and 7001. The
[results](results/predators.md) give the time horizons and commands for
repeating the experiments in batches.

## Play

From the Manim-animation checkout, run

```bash
cd projects/Simulations/Evolution
./render.sh
```

The launcher prepares a dedicated Python environment here. Use Python 3.11
or later. Pygame CE draws the viewer, NumPy and Pillow support the visual
effects, and FFmpeg and FFprobe are used for video production. The simulation
itself only uses the Python standard library.

The default reef covers **2,560 × 1,440 units**, four times the original
area. **New experiment → World & lifespan** also offers the original tank
and a 3,840 × 2,160 map. Changing dimensions keeps swimming speeds and food
input in the same units. At equal input a larger reef is less dense.

| Control | Action |
| --- | --- |
| Wheel or + / − | Zoom up to 12×. The wheel anchors the water under the pointer. |
| Drag on the zoomed reef or click its minimap | Move around. Press 0 or click the magnification to fit the whole reef. |
| Click a fish, then Follow or F | Track a swimmer and inspect its age, energy, breeding history and genes. |
| Compare parents | See a descendant and both parents, including parents that have since died. Gold marks traits mutated at that birth. |
| Click a species, then Compare shapes | Compare contrasting living members at equal display lengths. The individual measurements retain real lengths. |
| New experiment or N | Edit populations, world, food, behaviour and inheritance. Use the lifespan preset for a controlled comparison. |
| Space or Right arrow | Pause or resume, or advance one tenth of a second. |
| 0.5× to 25× | Change playback speed. Physics still advances in fixed steps. |
| E | Toggle energy bars. |
| C | Switch between the age and species panels when founders have two lifespan markers and mutation is off. |
| R | Restart the same seed. |
| S | Save settings and per-species CSV observations through the last whole second under `output/`. |
| Escape | Close the current overlay or clear the selection. |

## Run the lifespan experiment

```bash
./render.sh --lifespan-trial
```

The 48 founding Shoal start in two groups. Each group has the same body
and behaviour. Blue fish can live up to 75 seconds and gold fish up to 150.
Seeded positions, starting ages and energy are matched between runs.
Inheritance chooses the age limit of one parent. There is no mutation in
this preset. Both parents spend one breeding opportunity on each child.

Start with **four births per parent**. At the limit the fish keeps swimming
and eating. Increase the food supply, remove the limit with zero, or enable
external meals for capped grazers. In that last control, a fish gains the
same energy at a food particle and leaves the particle available to others.

Check **Born in last 150 s**. Living counts favour long lives simply because
they last longer. Recent births count every new fish in the window, including
those that died. Equal maximum lifespans turn the two coloured markers into a
neutral control.

```bash
./render.sh --headless --lifespan-trial --seconds 450 --out output/capped
./render.sh --headless --replay output/capped --brood-limit 0 --out output/unlimited
./render.sh --headless --replay output/capped --subsidy --out output/external
./render.sh --replay output/capped
.venv/bin/python -m films.paired output/capped output/unlimited --out output/cap-test.mp4
```

The last command records both reefs side by side. Give it two saved runs
with the same seed and duration and exactly one changed parameter. Use
`--length 45` to fit their complete trajectories into 45 seconds. The
default is 30 seconds.

Use a new directory per run. A headless replay of a viewer save also produces
the full pedigree. Replays use the saved seed and settings. Preserve the engine
revision and runtime for exact comparisons. Version 1 saves use the original
feeding and inheritance rules at revision `fd0cba2`.

| File | Contents |
| --- | --- |
| `settings.json` | Simulation parameters, duration, tick rate, sample interval and format version. |
| `population.csv` | Living counts, births, deaths by cause, highest living generation number, mean genes, mean age ceiling in seconds and fish at their breeding limit, by species. Empty populations have blank trait fields. |
| `lineage.csv` | One row per fish in a headless run, with parent IDs, birth and death ticks, final age, age ceiling, offspring, meals, genes and mutations. Founders enter at tick zero with nonzero ages. A blank death tick means the fish was still alive. |

## Isolate changes in body shape

Start with genetically identical fish. Compare with mutation switched off.

```bash
./render.sh --founders 48 0 0 0 0 --map-scale 1 --no-habitats --variation 0 --algae 10 --mutation 0.4
./render.sh --founders 48 0 0 0 0 --map-scale 1 --no-habitats --variation 0 --algae 10 --mutation 0
```

To test selection on existing variation, set `--variation 0.2 --mutation 0`.
The viewer uses percentages. The command line takes probabilities and
standard deviations as fractions. Use `./render.sh --help` for all options.

## What evolves

| Species | Founders | Starting strategy |
| --- | ---: | --- |
| Shoal | 72 | Small grazers that align with neighbours and recover quickly between births. |
| Lance | 12 | Fast hunters that spend heavily during a chase. |
| Baleen | 18 | Slow filter feeders with large reserves and a wide feeding radius. |
| Oracle | 30 | Rays with strong prediction and memory, both costly. |
| Ember | 44 | Mid-sized reef grazers with moderate social behaviour. |

Each offspring inherits length, streamlining, muscle, sociability, cognition,
body depth, fin span, tail size and longevity independently from either
parent. Each trait can then mutate. The default mutation probability is 22%
per trait. The three new shape traits start with a standard deviation of 0.2
around a species centre before clipping to the range 0–1. A fish keeps its
anatomy throughout life. Change accumulates across generations.

- Deeper bodies store more energy and add drag. Large fins improve turning
  while adding drag. Larger tails increase thrust and the cost of swimming.
  Muscle, length and streamlining also affect top speed.
- The default age ceiling runs from 45 to 225 seconds. Longevity changes
  only that ceiling. Fish can die earlier from starvation or predation.
- Two mature, nearby fish of the same species need at least 73% reserves
  each to breed. Each contributes 34% of its capacity and enters recovery.
  The offspring receives up to 90% of the donated energy. Shorter animals
  mature and recover sooner. Each parent has six opportunities by default.
- In varied reefs, tight western kelp gaps favour slim grazers and shelter
  fish that fit. Plankton is more common in the east. Baleen feed on
  plankton in varied reefs. Other grazers feed on algae. With
  `--no-habitats` all grazers share algae and kelp offers no protection.
  Plants and rocks are scenery. Unused food expires after 32 seconds.
- `--algae 48` sets the total input of both food types per second.
  Hunters need sufficiently small prey and wait 13 seconds after a
  successful strike. Try `--digestion 9` to change this interval.
- Cognition affects perception, prediction of movement and memory of food.
  `--no-thinking` removes those advantages and the energy cost.
  `--no-schooling` disables group steering and the protection of a crowd.

The [rules](evolution/constants.py) are adjustable heuristics. The model
has fixed species boundaries and feeding modes. It supports evolution
within species, with no mechanism for speciation, learned policies or fluid
dynamics. Extinct lineages stay extinct. A safety ceiling of 400 fish
suspends births while full. The studies record any ticks spent at this limit.

## Replays and experiments

```bash
./render.sh --video output/reef.mp4 --seconds 20
./render.sh --snapshot output/reef.png --seconds 30
.venv/bin/python -m films --full --pack
.venv/bin/python report.py
```

Videos are local render outputs. The film command renders missing clips and
joins them, including the original chapter with `--full`. Add `--rebuild` to
rerender chapter two. The [first chapter](shots/README.md) can be rebuilt
separately with `.venv/bin/python montage.py --rebuild` using the original
local Git revision. The [experiment guide](results/README.md) explains how
to rerun the cohorts and read the measured effects.

To run the tests, install pytest into the project environment and use
`.venv/bin/python -m pytest -q`.
