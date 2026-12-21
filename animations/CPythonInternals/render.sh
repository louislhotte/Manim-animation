#!/usr/bin/env bash
#
# Render the "Python, Under the Hood" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
FILE=cpython_internals.py
FILM=CPythonInternalsFilm
SCENES=(Intro Process Compile Loop Objects Memory List Dict Gil Syscall Waiting Recap Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
