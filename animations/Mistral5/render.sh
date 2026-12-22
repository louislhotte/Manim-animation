#!/usr/bin/env bash
#
# Render the "Why is everyone apologizing to Mistral?" explainer (Mistral 5 Nano and Flash).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
# The film reads facts.json (tracked). `python3 bake.py --fetch` rebuilds it from the
# published files (params.json, the weight files' headers, the model cards, the licence,
# Artificial Analysis), which it keeps under data/ (git-ignored).
#
FILE=mistral5.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Scoreboard Links Experts Shortcut Stack FinePrint Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
