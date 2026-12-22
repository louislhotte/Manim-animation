"""Automated off-screen / edge-bleed detector for rendered Manim scenes.

Samples frames from a video and flags any real content (non-background pixels)
that touches the outer border, which is what a cut-off label looks like. Also
reports the nearest-content gap to each edge for context.

Catches: text/elements running off-screen.
Does NOT catch: elements overlapping each other (eyeball those: see the skill).

Usage:
    python edgecheck.py <video.mp4> [n_samples]      # default 40 samples

Needs ffmpeg/ffprobe on PATH and numpy + Pillow (the Manim venv has both).
Usually run for you by ``./render.sh <scene> --check``; by hand:
    ~/.cache/manimx/venv/bin/python tools/edgecheck.py Scene.mp4 48

A film whose background is a picture that fills the frame (a map, a photograph)
sets ``MX_EDGE_THRESH`` in its render.sh: only pixels that differ from the house
background by more than that count as content, so the dim picture may touch the
edges while text and bright marks still may not (MIP uses 150).
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

# house background #0E1117; a film on a white page (MX_THEME=light) is #FFFFFF, one on
# warm paper (MX_THEME=warm) is #E8D1BF: the values of manimx/palette.py
_PAGES = {"light": [255, 255, 255], "warm": [232, 209, 191]}
BG = np.array(_PAGES.get(os.environ.get("MX_THEME", "").strip().lower(), [14, 17, 23]))
MARGIN = 9  # px border strip to inspect
# channel distance from BG to count a pixel as "content"
COLOR_THRESH = int(os.environ.get("MX_EDGE_THRESH", 34))
BLEED_THRESH = 20  # content px in a strip → flag as cut off


def content_mask(im):
    return np.abs(im.astype(int) - BG).max(axis=2) > COLOR_THRESH


def check_frame(path):
    im = np.array(Image.open(path).convert("RGB"))
    m = content_mask(im)
    h, w = m.shape
    strips = {
        "top": int(m[:MARGIN, :].sum()),
        "bottom": int(m[-MARGIN:, :].sum()),
        "left": int(m[:, :MARGIN].sum()),
        "right": int(m[:, -MARGIN:].sum()),
    }
    flagged = {k: v for k, v in strips.items() if v > BLEED_THRESH}
    ys, xs = np.where(m)
    gaps = None
    if len(xs):
        gaps = {
            "top": int(ys.min()),
            "bottom": int(h - 1 - ys.max()),
            "left": int(xs.min()),
            "right": int(w - 1 - xs.max()),
        }
    return flagged, gaps


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python edgecheck.py <video.mp4> [n_samples]")
    video = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    dur = float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "quiet",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                video,
            ]
        )
        .decode()
        .strip()
    )
    name = Path(video).stem
    any_flag = False
    with tempfile.TemporaryDirectory() as td:
        for i in range(n):
            t = min(dur * (i + 0.5) / n, max(0.0, dur - 0.15))
            fp = f"{td}/f{i:03d}.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-ss",
                    f"{t:.2f}",
                    "-i",
                    video,
                    "-frames:v",
                    "1",
                    fp,
                ],
                check=False,
            )
            if not Path(fp).exists():
                continue
            flagged, gaps = check_frame(fp)
            if flagged:
                any_flag = True
                print(f"  [{name}] t={t:5.1f}s  EDGE-BLEED {flagged}  gaps={gaps}")
    if not any_flag:
        print(
            f"  [{name}] OK: no content within {MARGIN}px of any edge across {n} frames"
        )


if __name__ == "__main__":
    main()
