#!/usr/bin/env bash
#
# Render "Embeddings: how a list of numbers carries meaning" (flat scenes, stitched).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
# The film is made to be narrated: the picture and the voice carry it, and each
# scene keeps one caption, its takeaway. For the timed voice-over script, render
# with MX_TRACE_DIR set and run tools/voiceover.py (see README.md).
#
# Every number comes from assets/embeddings.json, baked from two real models by
# generate_assets.py. That script needs scikit-learn and fastembed, which the render
# venv does not have: run it with `uv run generate_assets.py` (see its header).
#
FILE=embeddings.py
FILM=""  # `full` stitches SCENES
SCENES=(Intro Point Direction Search Machines Outro)
ASSETS=(assets/embeddings.json)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
