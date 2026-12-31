set -eu
cd "$(dirname "$0")/../.."
SCENES=(overture rules food hunt-map hunt swim-map swim breed-map breed experiments majority start-delta delta finish-delta winners cove-map cove-founders start-coves coves finish-coves breeding-test tail-map founders start-tails tails finish-tails inheritance return)
export PYGAME_HIDE_SUPPORT_PROMPT=1
export PYTHONPATH="../../../tools${PYTHONPATH:+:$PYTHONPATH}"
audio="${AUDIO_PYTHON:-$HOME/.cache/manimx/venv/bin/python}"
voice="${SPEECH_PYTHON:-$HOME/docs/mlx-audio/.venv/bin/python}"
python=.venv/bin/python

"$voice" ../../../tools/narration/speak.py films/feature --out output/feature/narration
"$python" -m films.demo.tracks --workers 4
"$python" -m films.feature.capture --workers "${WORKERS:-8}"
"$python" -m films.feature.delta
"$python" -m films.feature.comparison coves tails
"$python" -m films.feature.render
"$audio" -m films.feature.foley
"$audio" -m films.feature.mix
uv run --no-project --python "$python" --with opentimelineio==0.18.1 python -m films.feature.package
ffmpeg -v error -xerror -y -i shots/feature/Evolution-Lab.mp4 -t 36 -map 0:v:0 -map 0:a:0 -map_chapters -1 -sn -c:v libx264 -threads 4 -preset veryfast -crf 17 -af afade=t=out:st=35.8:d=0.2 -c:a aac -b:a 256k -movflags +faststart shots/feature/Opening.mp4
ffmpeg -v error -xerror -y -threads 4 -i shots/feature/Evolution-Lab.mp4 -map 0:v:0 -map 0:a:0 -map_chapters 0 -sn -vf fps=30 -c:v libx264 -preset veryfast -crf 20 -threads 6 -maxrate 13M -bufsize 26M -pix_fmt yuv420p -c:a copy -movflags +faststart shots/feature/Evolution-Lab-30fps.mp4
