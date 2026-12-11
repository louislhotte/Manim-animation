#!/usr/bin/env bash
#
# Render the "Polymorphism" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
FILE=polymorphism.py
FILM=PolymorphismFilm
SCENES=(Intro Plus Loop Grow Lookup Vtable Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
