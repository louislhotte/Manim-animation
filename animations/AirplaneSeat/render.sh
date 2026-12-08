#!/usr/bin/env bash
#
# Render the "The Lost Boarding Pass" explainer (on a white page: MX_THEME=light).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
export MX_THEME=light
FILE=airplane_seat.py
FILM=AirplaneSeatFilm
SCENES=(Intro Queue Flight Twelve CoinScene Million Chaos Outro)
ALIASES=(coin=CoinScene)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
