#!/usr/bin/env bash
#
# Render "Rattle: code that comes with a proof" (Anthropic's research language, and what it changes).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
# The film reads facts.json (tracked). `python3 -I bake.py` rebuilds it from a clone of
# github.com/anthropics/rattle kept under data/ (git-ignored). Nothing of Rattle is built or run.
#
export MX_THEME=warm  # the house page: the film sets it too; tools/edgecheck.py reads it here
FILE=rattle.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Gap Contract Zlib Changes Trusted Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
