#!/usr/bin/env bash
#
# Render "Meet Muse" (what Meta's personal agent is, how good it is, why it matters).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
export MX_THEME=light  # the Lean French Law paper (kit.PAPER) over manimx's light theme
FILE=muse.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Own Keys Good Everyone Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
