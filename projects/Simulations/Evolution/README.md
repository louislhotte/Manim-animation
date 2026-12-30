# Evolution Lab

A Python aquarium for testing which traits survive in a shared food web.
Five founding species compete in a bounded reef. Births, feeding, predation
and deaths are simulated. Extinct species stay extinct.

[Watch all five milestones](shots/Evolution.mp4) · [Clips and narration cues](shots/README.md)

## Play

From the Manim-animation checkout, run

```bash
cd projects/Simulations/Evolution
./render.sh
```

The launcher uses Python 3.11 or later and prepares this directory's own
virtual environment. The viewer uses Pygame CE. FFmpeg is only needed to
record or join video. The engine itself uses the Python standard library.

Click a swimmer to inspect its energy, behaviour, parents and genes. Gold marks
a change introduced at that birth. Click a species in the population panel
to highlight its members. Click it again to clear the highlight. The chart
tracks up to two minutes of simulated time.

| Control | Effect |
| --- | --- |
| New experiment or N | Set founder counts, seed, mutation probability, food supply, digestion time, cognition and schooling. Click a value to type. |
| Space or Right arrow | Pause or resume, or advance one tenth of a second. |
| 0.5x to 25x | Change playback speed. Physics still advances in fixed steps. |
| E | Show energy bars. |
| R | Restart with the same settings. |
| S | Save settings and per-species CSV observations through the most recent whole simulation second under `output/`. |
| Escape | Close the editor or clear a selection. |

## Run a paired experiment

Try two reefs with identical founders and a different minimum time between
successful hunts. Use a fresh output directory for each run.

```bash
./render.sh --headless --seed 7 --digestion 7 --seconds 300 --out output/short
./render.sh --headless --replay output/short --digestion 13 --out output/long
./render.sh --replay output/long
```

Each directory contains `settings.json` and `population.csv`. The table records
the living population, cumulative births, deaths by cause, highest living
generation and mean traits for each species. Empty populations have blank
trait fields. A replay regenerates the run from its seed. Keep the same engine
revision and runtime for exact comparisons. The final row describes one point
in time, and survivors may still go extinct later.

The interface takes mutation in percent. The command line takes a probability
from 0 to 1. Use `--mutation 0` as a control, `--no-schooling` to remove group
steering and group protection, or `--no-thinking` to remove the cognitive
advantage and its cost. Use `--founders 42 7 0 12 21` to test the reef without
giants. Founder counts follow the order below.

## What evolves

| Species | Founders | Starting strategy |
| --- | ---: | --- |
| Shoal | 42 | Small grazers that align with neighbours and recover quickly between births. |
| Lance | 7 | Fast hunters that spend heavily during a chase. |
| Baleen | 6 | Slow, broad filter feeders with large reserves and a wide feeding radius. |
| Oracle | 12 | Rays with strong prediction and memory, both costly. |
| Ember | 21 | Mid-sized reef grazers with moderate social behaviour. |

Each offspring inherits length, streamlining, muscle, sociability and cognition
independently from either parent. Each trait can then mutate. Mating requires
two nearby mature members of the same species with at least 73% reserves.
Both pay for the offspring and enter recovery. The child starts with at most
90% of the donated energy. Shorter animals mature and recover sooner.

Speed follows muscle, shape and length. Turning and acceleration are limited.
Energy pays for rest, muscle, cognition and swimming. A successful hunt supplies
energy based on prey size. The model approximates a food web and does not
simulate fluid dynamics or a closed thermodynamic system.

Cognition changes perception, prediction of moving prey and threats, and
memory of a recently productive feeding spot. There is no trained policy.
Diet, species boundaries and feeding mode stay fixed. Different genes can spread
within a species. The model cannot invent a new species or feeding strategy.

The rules in [constants.py](evolution/constants.py) favour large filter
feeders. They initially exceed the hunters' prey-size limit. School protection
also has an explicit advantage. Compare several seeds before interpreting an
outcome. Population is limited to 400 for interactive performance. At that
limit the engine suspends births until a place opens.

## Record and verify

```bash
./render.sh --seed 7 --seconds 20 --video output/reef.mp4
./render.sh --seed 7 --seconds 45 --snapshot output/reef.png
.venv/bin/python montage.py
.venv/bin/python montage.py --rebuild
```

The first command records a clean aquarium view. The second captures the whole
viewer. The montage command renders missing clips and joins them in order.
Pass `--rebuild` to replace all five local clips and the comparison data.
Videos are generated locally and excluded from Git. To run the tests, install
pytest into the local environment and run `.venv/bin/python -m pytest -q`.
