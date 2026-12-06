#!/usr/bin/env bash
#
# Render "VP vs VNP: the permanent, the determinant, and a sign" (flat scenes, stitched).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
# The film is made to be narrated. For the timed voice-over script, render with
# MX_TRACE_DIR set and run tools/voiceover.py (see README.md). data.py computes and
# checks every number on screen at import.
#
FILE=vp_vs_vnp.py
FILM=""  # `full` stitches SCENES
SCENES=(Intro Signs Shortcut Valiant Disguise Claim Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
