# Evolution Lab

[Watch the film](Evolution-Lab.mp4) · [English captions](Evolution-Lab.srt) · [Editable timeline](../output/demo/Evolution-Lab.otio) · [Title plate](../output/demo/cover.png)

Can the fastest fish pass on its advantage? The film follows one young hunter from its birth to its last meal, then asks what changes when the same rules run across many reefs.

![Evolution Lab with five illustrated species](../output/demo/cover.png)

## Chapters

| Start | Chapter | Question |
| --- | --- | --- |
| [00:00](Evolution-Lab.mp4#t=0) | Introduction | Do identical rules produce the same winner? |
| [00:18](Evolution-Lab.mp4#t=18) | Ecosystem rules | What does each fish eat, how does it swim and which traits can its offspring inherit? |
| [01:42](Evolution-Lab.mp4#t=102) | Experiments | What happens when the seed, digestion interval or schooling rule changes? |
| [02:34](Evolution-Lab.mp4#t=154) | Results | Who kept a majority, who kept breeding and what happened to the fast youngster? |

## Editing the film

The 1920 × 1080 master runs for four minutes at 60 progressive frames per second. It contains four chapter markers, an H.264 picture and a stereo AAC mix. Load the SRT separately to display captions. All times in the table below are relative to the film. Each shot guide uses its own local clock.

| In | Clip | Length | Guide |
| --- | --- | ---: | --- |
| 00:00 | [One school, five species](21-overture.mp4) | 18 s | [Opening shutters and school formation](21-overture.md) |
| 00:18 | [The safety of a school](22-shallows.mp4) | 18 s | [Feeding and shelter](22-shallows.md) |
| 00:36 | [The cost of remembering](23-blue-water.mp4) | 19 s | [Recall and plankton](23-blue-water.md) |
| 00:55 | [The price of speed](24-pursuit.mp4) | 21 s | [Interception and swim cost](24-pursuit.md) |
| 01:16 | [A faster offspring](25-offspring.mp4) | 26 s | [The parents and the mutation](25-offspring.md) |
| 01:42 | [One reef becomes sixty-four](26-parallel.mp4) | 30 s | [Camera path and data windows](26-parallel.md) |
| 02:12 | [Two controlled experiments](27-controls.mp4) | 22 s | [Matched starting conditions](27-controls.md) |
| 02:34 | [Four kinds of winner](28-majority.mp4) | 28 s | [Census rule and totals](28-majority.md) |
| 03:02 | [How long between hunts?](29-hunters.mp4) | 24 s | [Three waiting times](29-hunters.md) |
| 03:26 | [Evolution without new mutations](30-selection.mp4) | 22 s | [Cohorts and paired differences](30-selection.md) |
| 03:48 | [Five catches, no offspring](31-return.mp4) | 12 s | [Catch times and starvation](31-return.md) |

**For a short cut**, keep the first 4.60 seconds of the opening, the full 30-second pullback, the winner count from 7.40 to 15.92 seconds in [Four kinds of winner](28-majority.mp4) and the [12-second return](31-return.mp4). Include the birth scene if the edit needs to explain why this particular hunter matters.

The 53 original voice takes and word timings are in `output/demo/narration`. The edit timeline references the [silent picture](../output/demo/picture.mp4) and three synchronized stereo tracks. [Narration](../output/demo/narration.wav), [effects](../output/demo/effects.wav) and [atmosphere](../output/demo/atmosphere.wav) each start at zero and run for exactly 11,520,000 samples per channel at 48 kHz. There are eleven aligned edits on each track. The [mastered mix](../output/demo/mix.wav) includes the final compression and level adjustment. Use it alone to keep the released sound.

Keep the portable timeline beside those four source files. If the editor requests media, select the folder containing the timeline. The kit also includes the full-resolution plates for [Shoal](../output/demo/plates/Shoal.png), [Ember](../output/demo/plates/Ember.png), [Oracle](../output/demo/plates/Oracle.png), [Baleen](../output/demo/plates/Baleen.png) and [Lance](../output/demo/plates/Lance.png).

## What the camera shows

The opening, swimming comparison and family diagrams illustrate quantities from the engine. Close-ups follow individual simulated fish. Circular windows in the cove result show which species are present, regardless of abundance. The 64-reef grid plays poses recorded at ten ticks per simulated second, interpolated for the camera. It switches to measured population shares to cross most of the hour.

The five species have fixed identities and diets in the mixed habitat. Their members can inherit and mutate traits such as depth, tail size, muscle, social behaviour, cognition and longevity. The engine can produce selection within a species and shifts in species abundance. It does not create new species. Cognition controls simple decisions about perception, prediction and memory.

| Experiment | Observation | Scope |
| --- | --- | --- |
| [64 delta reefs](../results/delta-hour.csv) | Shoal won 36, Oracle 15, Ember eight and Baleen five. | A winner held more than half the fish at four consecutive censuses. All 64 winners also held that lead through the final 15 minutes. |
| [72 two-species coves](../results/coexistence.csv) | At the intermediate 14.7-second wait, two coves met the joint breeding test at minute 15. None met it at minute 30. | The three waits were tested with the same 24 starting seeds. The result applies to this cove and food supply. |
| [64 pairs of Shoal populations](../results/selection.csv) | The last newborn cohort had a larger mean tail trait with schooling in 47 pairs. | Each pair shared its founders. Mutation stayed off. Existing variation was sufficient for the means to diverge. |

These are outcomes of a simplified model. The death of one fast fish illustrates a risk and cannot establish the effect of its mutation on survival.

## Reproduce from Manim-animation

Run these commands from `projects/Simulations/Evolution` in the Python checkout. The film uses the aquarium environment, FFmpeg and FFprobe, local Kokoro speech with the `af_heart` voice, and the repository’s audio tools. The production fonts on macOS include Didot, Iowan Old Style, Baskerville and Menlo. Font fallbacks can change the lettering.

```bash
bash films/demo/render.sh
uv run --no-project --python .venv/bin/python --with opentimelineio==0.18.1 python -m films.demo.package
```

The first command records or verifies all 64 tracks, renders the eleven scenes, builds the mix and prints the title and specimen plates. Set `WORKERS` to adjust the parallel recording count. The speech interpreter defaults to `~/docs/mlx-audio/.venv/bin/python` and the mixing interpreter to `~/.cache/manimx/venv/bin/python`. Override them with `SPEECH_PYTHON` and `MIX_PYTHON` for another local setup. The mixing interpreter needs NumPy and SciPy. The speech interpreter needs MLX Audio with the Kokoro model already cached.

The second command creates a timeline linked to the local media, a portable timeline beside the source files and the editing archive. OpenTimelineIO is needed only for this export.

Each spoken line uses a repeatable random seed. Small numerical differences in fresh audio synthesis can still change individual samples. To preserve the exact voice recording, copy the kit’s `output/demo/narration` directory into the same location in the checkout before rendering. To preserve the entire soundtrack, use the included mix and the picture-only command below.

To regenerate just the pullback after a full render, run

```bash
.venv/bin/python -m films.demo 26-parallel
PYTHONPATH=../../../tools "${MIX_PYTHON:-$HOME/.cache/manimx/venv/bin/python}" -m films.demo.sound --picture-only
```

To repeat the [four illustrated counts](../films/demo/counts.csv) and the controlled experiments, use fresh output paths for the last two commands.

```bash
.venv/bin/python -m films.demo.counts
.venv/bin/python -m evolution.ecology --reefs fast cove slow --first 7101 --seeds 24 --seconds 1800 --out output/cove-repeat.csv
.venv/bin/python study.py selection --first 3001 --seeds 64 --out output/selection-repeat
```

The first 15 minutes of the 64-reef experiment appear in the [early measurements](../results/intermediate.csv). The [remaining 45 minutes](../results/delta-hour.csv) continue the same seeds. The recorder compares every 150-second window before saving a new track.
