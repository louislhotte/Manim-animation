#!/usr/bin/env bash
#
# Render the "Everyone Is Using RAG Wrong (And It's Costing Them 10x)" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
export MX_THEME=warm  # the house look: a flat peach page, cream cards, a clay accent (manimx/palette.py)
FILE=rag.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Cheat Agent Structure Curve Boundary Rule Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
