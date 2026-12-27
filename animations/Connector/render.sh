#!/usr/bin/env bash
#
# Render "What Is a Connector?" (how Claude reaches the apps where your work lives).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
export MX_THEME=warm  # the house look: a flat peach page, cream cards, a clay accent (manimx/palette.py)
FILE=connector.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Alone Bridge Signin Menu Call Many Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
