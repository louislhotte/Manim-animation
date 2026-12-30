# One reef becomes sixty-four

[Play the 30-second shot](26-parallel.mp4) · [Film at 01:42](Evolution-Lab.mp4#t=102) · [Montage guide](tech-demo.md)

Begin with a single camera and end with all 64 simulations. The central pair remains visible through the pullback. Each miniature follows the positions and headings recorded for its own seed.

| Local time | Edit |
| --- | --- |
| 0.00–5.52 s | The picture splits into matching views of seed 7001. |
| 5.52–8.00 s | The right side switches to 7002 at the same simulated instant. |
| 8.00–16.76 s | Keep this move uninterrupted. The lens widens inside both reefs, then the whole grid recedes into view. |
| 16.76–20.54 s | All 64 reefs play together. The heading gives the shared starting parameters. |
| 20.54–27.11 s | Charts replace the moving fish. Each coloured band shows the population share of one species. |
| 27.11–30.00 s | Return to the recorded final seconds. Hold the hour mark before cutting away. |

The delta experiment uses seeds 7001–7064, 176 founders on a 1,280 × 720 map, a supply setting of 26 food particles per second and 12 seconds of digestion. All five species start with the counts from the opening. The seed changes placements, initial variation and later random decisions. The default reef shown earlier uses a larger map, a supply setting of 48 and 13 seconds of digestion.

The engine advances at ten steps per simulated second. The renderer interpolates poses for the 60 fps camera, simplifying each body at small scale. The time jump uses 24 measured endpoints per reef with straight lines between samples. Together the runs cover 2,304,000 engine steps. The camera windows and 1,536 population checkpoints come from the same runs.

[First 15 minutes](../results/intermediate.csv) · [Remainder of the hour](../results/delta-hour.csv)
