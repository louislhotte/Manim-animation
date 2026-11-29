"""Lay the takes under the rendered film: one audio track, one narrated video.

    MX_TRACE_DIR=<media>/trace ./render.sh full -q h         # the film, cut to voice.json
    ~/.cache/manimx/venv/bin/python narration/place.py -q h   # needs numpy and ffmpeg

Every line starts where the film started its beat (the render's trace says when),
so a cue that waited for a word lands on that word. Writes, next to the stitched
film: ``Embeddings_<res>-narrated.mp4``, the ``.srt`` of what is said, and
``media/narration/narration.wav``.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FILM_DIR, RATE, VOICE_JSON, render_sh, scenes  # noqa: E402

RES = {"l": "480p15", "m": "720p30", "h": "1080p60", "k": "2160p60"}
CARD_DELAY = 1.2  # the line over the title card starts this long after the card


def seconds(path):
    out = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)  # fmt: skip
    return float(out.stdout.strip())


def stamp(t):
    ms = round(max(0.0, t) * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("-q", default="h", choices=RES)
    ap.add_argument("--trace", type=Path)
    args = ap.parse_args()
    media = Path(os.environ.get("MX_MEDIA_DIR") or FILM_DIR / "media")
    clips = media / "videos" / Path(render_sh("FILE")).stem / RES[args.q]
    trace = args.trace or media / "trace"
    film = media / f"{FILM_DIR.name}_{RES[args.q]}.mp4"
    voice = json.loads(VOICE_JSON.read_text())
    takes = media / "narration" / "takes"

    placed, offset = [], 0.0
    for scene in scenes():
        path = trace / f"{scene}.json"
        if path.exists():
            rows = [r for part in json.loads(path.read_text())["parts"] for r in part["captions"]]
        else:  # a scene that says nothing (the outro card) leaves no trace
            assert not any(v["id"].startswith(f"{scene}-") for v in voice["lines"].values()), (
                f"no trace for {scene}, which has lines: render it with MX_TRACE_DIR"
            )
            rows = []
        for r in rows:
            if r.get("note"):
                line = voice["lines"][r["note"]]  # KeyError: the film says a line that was never spoken
                start = offset + r["t"] + (CARD_DELAY if not r["text"] and r["t"] == 0 and scene == scenes()[0] else 0.0)
                placed.append({"start": start, "end": start + line["dur"], "text": r["note"], "take": takes / line["take"]})
        offset += seconds(clips / f"{scene}.mp4")
    assert abs(offset - seconds(film)) < 0.5, (offset, seconds(film), "stitch the film again")
    for a, b in zip(placed, placed[1:], strict=False):
        assert a["end"] <= b["start"] + 0.02, f"two lines overlap: {a['text'][:40]!r} runs {a['end'] - b['start']:.2f} s into the next"

    track = np.zeros(int(offset * RATE) + RATE, dtype=np.float32)
    for p in placed:
        with wave.open(str(p["take"]), "rb") as f:
            assert f.getframerate() == RATE and f.getnchannels() == 1
            a = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float32) / 32767
        i = int(p["start"] * RATE)
        track[i : i + len(a)] += a
    track = track[: int(offset * RATE)]
    out_wav = media / "narration" / "narration.wav"
    with wave.open(str(out_wav), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        f.writeframes(np.round(np.clip(track, -1, 1) * 32767).astype("<i2").tobytes())

    out = film.with_name(film.stem + "-narrated.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(film), "-i", str(out_wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(out)],
                   check=True)  # fmt: skip
    srt = "\n".join(f"{k + 1}\n{stamp(p['start'])} --> {stamp(p['end'])}\n{p['text']}\n" for k, p in enumerate(placed))
    out.with_suffix(".srt").write_text(srt)
    gaps = [b["start"] - a["end"] for a, b in zip(placed, placed[1:], strict=False)]
    print(f"{out}  ({offset:.1f} s, {len(placed)} lines, {sum(p['end'] - p['start'] for p in placed):.1f} s of speech, "
          f"pauses {min(gaps):.2f} to {max(gaps):.2f} s)")  # fmt: skip


if __name__ == "__main__":
    main()
