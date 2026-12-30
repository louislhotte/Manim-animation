# Simulations

Interactive, dynamics-driven simulations that don't fit Manim's scripted,
frame-by-frame model. Each runs its own physics and agent loop and can export MP4 footage.

| module | what it is |
|--------|------------|
| [`Evolution/`](Evolution/) | Run repeatable aquatic evolution experiments with five species, heritable traits and a live Python viewer. |
| [`PredatorPrey/`](PredatorPrey/) | A school of fish evading a hunting shark; a testbed for growing *collective intelligence* with reinforcement learning (survivors = fitness). |

Each module has its own `render.sh` that bootstraps a local `.venv` (no shared
Manim environment needed).
