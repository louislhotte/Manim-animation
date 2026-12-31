set -eu
cd "$(dirname "$0")/../.."
SCENES=(14-strike 15-missing 16-cove 17-family 18-inlet 18b-delta 19-lagoon 19b-supply 20-last-hunts)
export PYGAME_HIDE_SUPPORT_PROMPT=1
"${SPEECH_PYTHON:-$HOME/docs/mlx-audio/.venv/bin/python}" ../../../tools/narration/speak.py films/predators --out output/predators/narration
.venv/bin/python -m films.predators "${SCENES[@]}"
PYTHONPATH="../../../tools${PYTHONPATH:+:$PYTHONPATH}" "${MIX_PYTHON:-$HOME/.cache/manimx/venv/bin/python}" -m films.predators.sound
