# Manim Project - Making AI & Dev accessible for all
![Manim Animation Repository](assets/Manim.png)

[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg?style=flat)](http://choosealicense.com/licenses/mit/)
[![Subscribe on YouTube](https://img.shields.io/badge/YouTube-Subscribe-red?style=flat)](https://youtube.com/channel/UC_lqYWX_kD00D7yiZcrtBng/) 

## Overview

This project is dedicated to creating animations using Manim, a mathematical engine. The main objective is to visually illustrate algorithms, statistical and AI concepts. 
The animations are created in Python, leveraging Manim's extensive capabilities to produce high-quality visuals (https://github.com/3b1b/manim)


## Repository structure

- `animations/<Name>/`: the explainer series, one film per folder (Transformer, KV Cache,
  Mixtral, Neural Network, LangGraph, …): `<name>.py`, `render.sh`, `README.md`, `assets/`
- `manimx/`: the shared library every film imports: crisp text and house font, palette,
  pacing, captions, intro/outro cards, glyphs, code panels, data-as-picture primitives
- `tools/`: `render_lib.sh` (the one render driver), `new_film.py` (scaffold a film),
  `lint_film.py` (house-rule checks), `edgecheck.py` + `contact_sheet.sh` (visual checks),
  `scene_fingerprint.py` (prove a refactor changed no frame)
- `animations/2024/`, `animations/CNN/`, `animations/Quant/`: the earlier series and notebooks
- `Simulations/`: matplotlib simulations in the same house style
- `.claude/skills/manim-explainer/`: the standards, quality bar and workflow for Claude
- `projects/`, `images/`, `assets/`, `docs/`: side projects, inputs, banner, documentation

## Getting started

```bash
cd animations/KVCache
./render.sh cache --quick --check   # first run creates the shared venv (~/.cache/manimx/venv)
./render.sh full -q h               # final 1080p60
python3 tools/new_film.py MyTopic "My Topic" "One-line promise"   # from the repo root
```

The explainers need Python 3.11+ and ffmpeg, no LaTeX. See **[docs/README.md](docs/README.md)**
for the full guide: the render driver and its knobs, the legacy scenes, notebooks, the RL
project and the dev tooling.

## Development

```bash
pip install -r requirements-dev.txt
pre-commit install
```

Linting and formatting run automatically on every commit via **pre-commit**
(`ruff` + `isort`). Run them across the whole repo with `pre-commit run --all-files`.
