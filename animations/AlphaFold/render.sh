#!/usr/bin/env bash
#
# Render the "AlphaFold" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
FILE=alpha_fold.py
FILM=AlphaFoldFilm
SCENES=(Intro Protein Problem Inside Test Impact Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
