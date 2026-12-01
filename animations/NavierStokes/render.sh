#!/usr/bin/env bash
#
# Render "The Fluid That Breaks: OpenAI's Navier-Stokes blow-up, in 3D" (flat
# scenes, stitched; the 3D vortex projects itself, see kit.py).
#
# The film is made to be narrated. For the timed voice-over script, render with
# MX_TRACE_DIR set and run tools/voiceover.py (see README.md).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
FILE=navier_stokes.py
FILM=""  # `full` stitches SCENES
SCENES=(Intro Question Flow Force Machine Status Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
