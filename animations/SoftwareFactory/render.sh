#!/usr/bin/env bash
#
# Render the "Software Factories" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
# The pictures of the shop (data/shots) are taken from the recorded runs by
# data/bake.py (node data/factory/shots.mjs: needs Node, git and Google Chrome) when
# they are missing.
#
FILE=software_factory.py
FILM=SoftwareFactoryFilm
SCENES=(Intro Tickets Station Wall Gate Trains Limits Outro)
ASSETS=(data/shots.json)
ASSET_SCRIPT=data/bake.py
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
