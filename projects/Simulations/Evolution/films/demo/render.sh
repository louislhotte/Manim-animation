set -eu
cd "$(dirname "$0")/../.."
SCENES=(21-overture 22-shallows 23-blue-water 24-pursuit 25-offspring 26-parallel 27-controls 28-majority 29-hunters 30-selection 31-return)
export PYGAME_HIDE_SUPPORT_PROMPT=1
"${SPEECH_PYTHON:-$HOME/docs/mlx-audio/.venv/bin/python}" ../../../tools/narration/speak.py films/demo --out output/demo/narration
.venv/bin/python -m films.demo.tracks --workers "${WORKERS:-4}"
.venv/bin/python -m films.demo "${SCENES[@]}"
PYTHONPATH="../../../tools${PYTHONPATH:+:$PYTHONPATH}" "${MIX_PYTHON:-$HOME/.cache/manimx/venv/bin/python}" -m films.demo.sound
.venv/bin/python -m films.demo.cover
