#!/usr/bin/env bash
#
# Render the "Opus 5.6 is available. I am impressed" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
export MX_THEME=warm  # the house look: a flat peach page, cream cards, a clay accent (manimx/palette.py)
FILE=opus56.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Scores Cost Engineer Computer Pictures Sonnet Block Close Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
