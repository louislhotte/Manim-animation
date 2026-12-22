#!/usr/bin/env bash
#
# Render "Another Millennium Problem Solved." (the Birch and Swinnerton-Dyer conjecture).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
# The film reads facts.json and assets/ (tracked). `python bake.py --fetch` rebuilds them:
# it counts points modulo every prime up to a million (C, about five minutes, cached in
# the git-ignored data/) and re-downloads the paper for its page images.
#
export MX_THEME=warm  # a flat peach page, cream cards, a clay accent (manimx/palette.py)
FILE=bsd.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Curve Rank Count Conjecture Paper Statement Bridge Forward Backward Impact Close Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
