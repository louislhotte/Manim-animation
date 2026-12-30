# The Last Hunter

[Play chapter three](Evolution-III.mp4) · [Optional subtitles](Evolution-III.srt) · [Experiment results](../results/predators.md)

The four-minute film follows individual hunters through their final
meals, then asks what keeps a whole population alive. The pictures come
from seeded Python simulations. Each light represents one trial. The camera follows simulated fish during
hunts and births. The energy ring shows how much of the hunters’ spending
they could recover from food.

## Edit points

The chapter has nine embedded markers. All cuts fall on whole seconds at 30 fps. The links beside each shot give
its simulation settings, fish identities and suggested edit points.
Clip times in those guides start at zero.

| In | First frame | Duration | Clip | What to keep |
| --- | ---: | ---: | --- | --- |
| 00:00 | 0 | 21 s | [The sixth catch](14-strike.mp4) · [Guide](14-strike.md) | Slow down for the strike and stay for the silence after it. |
| 00:21 | 630 | 28 s | [Thirty-two reefs](15-missing.mp4) · [Guide](15-missing.md) | Watch the school of icons vanish, then follow the energy ring. |
| 00:49 | 1470 | 28 s | [The last grazer](16-cove.mp4) · [Guide](16-cove.md) | Match the wide shots of the same reef with different feeding delays. |
| 01:17 | 2310 | 31 s | [Four births](17-family.mp4) · [Guide](17-family.md) | Each newborn becomes a parent in the next cut. |
| 01:48 | 3240 | 32 s | [One inlet](18-inlet.mp4) · [Guide](18-inlet.md) | The three-way split shows the range of winners and their frequency. |
| 02:20 | 4200 | 16 s | [The fourth winner](18b-delta.mp4) · [Guide](18b-delta.md) | The lower right quadrant opens onto a school of Ember. |
| 02:36 | 4680 | 30 s | [The lagoon](19-lagoon.mp4) · [Guide](19-lagoon.md) | Keep the 32 fresh trials with the unusually long run. |
| 03:06 | 5580 | 21 s | [More algae](19b-supply.mp4) · [Guide](19b-supply.md) | Compare the three rings at five and fifteen minutes. |
| 03:27 | 6210 | 33 s | [Two last hunts](20-last-hunts.mp4) · [Guide](20-last-hunts.md) | One hunter runs out of prey. The other runs out of mates. |

For a 54-second version, cut directly from the opening to the two final
hunts. For a 48-second story about chance, use the inlet and delta together.
Their populations start with the same five species and the same 32 seeds.

## Sound and image

The chapter and each individual clip include narration and effects.
For a new mix, import the following files from the editing kit at frame
zero on a 1920 × 1080, 30 fps timeline. All three stereo WAV files use
48 kHz audio and run for exactly 240 seconds.

- [Silent picture](../output/predators/picture.mp4) contains all nine clips.
- [Voice](../output/predators/narration.wav) and [effects](../output/predators/effects.wav) can be adjusted independently.
- [Finished mix](../output/predators/mix.wav) replaces both tracks when using the original balance.
- [Cue sheet](../films/predators/narration/cues.json) gives speech and sound times relative to each clip.

The original editing kit also includes an earlier cut of the delta at 15 minutes. Its
populations differ from those in the one-hour comparison. Its guide
identifies the matching measurements.

## Regenerate from the project

Run `bash films/predators/render.sh` from the Evolution directory after
the Python launcher has prepared the simulation environment. The script
uses the repository's Kokoro narration and sound effects tools. Set
`SPEECH_PYTHON` to an interpreter with MLX Audio and `MIX_PYTHON` to one
with NumPy and SciPy if their local environments live elsewhere.
FFmpeg and FFprobe must be on the path.

To change only one picture, run the first command with the clip name.
Once the voice takes and other pictures exist, the second command
rebuilds the soundtrack, clips, chapter and subtitles.

```bash
.venv/bin/python -m films.predators 14-strike
PYTHONPATH=../../../tools "${MIX_PYTHON:-$HOME/.cache/manimx/venv/bin/python}" -m films.predators.sound
```

Rebuild the editing kit with `.venv/bin/python -m films.predators.package`.
The optional earlier delta cut is included when present.
