#!/usr/bin/env bash
#
# Render the "The Stack and the Heap" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
FILE=stack_heap.py
FILM=StackHeapFilm
SCENES=(Intro Names Bytes Greet Down Free Default Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
