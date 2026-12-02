#!/usr/bin/env bash
#
# Render "The Riemann Hypothesis: primes, zeros, and one line" (flat scenes, stitched).
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
# The film is made to be narrated. For the timed voice-over script, render with
# MX_TRACE_DIR set and run tools/voiceover.py (see README.md).
#
# The values of zeta are baked by bake.py into data/ (mpmath, which the render venv
# does not have): ~/docs/mlx-audio/.venv/bin/python -I bake.py. data.py checks them.
#
FILE=riemann_hypothesis.py
FILM=""  # `full` stitches SCENES
SCENES=(Intro Primes Zeta Zeros Hypothesis Proof Outro)
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../tools/render_lib.sh"
