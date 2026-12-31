"""Chapter timing, callouts and a common underwater stage."""

from bisect import bisect_right
from functools import cache
from math import sin
from pathlib import Path

import numpy as np
import pygame
from films.demo import SIZE
from films.demo.layout import bitmap
from PIL import Image

GUIDE = Path(__file__).resolve().parents[2] / "shots/recut"
NAVY = "#0b1320"
SLATE = "#20384b"


def seconds(timestamp):
    minutes, rest = map(int, timestamp.split(":"))
    return minutes * 60 + rest


def read_cues():
    rows = []
    for line in (GUIDE / "voiceover.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and line[2].isdigit():
            anchor, script = (cell.strip() for cell in line.strip("|").split("|"))
            start, end = anchor.split("<br>")[0].split("–")
            label = anchor.split("`")[1]
            rows.append((seconds(start), seconds(end), label, script))
    if not rows or rows[0][0] != 0 or rows[-1][1] != 240:
        raise ValueError("The four-minute script is incomplete")
    if any(a[1] != b[0] for a, b in zip(rows, rows[1:], strict=False)):
        raise ValueError("The script must be continuous")
    return rows


CUES = read_cues()
STARTS = [a for a, *_ in CUES]


def cue_label(t):
    return CUES[bisect_right(STARTS, t) - 1][2]


@cache
def stage():
    y, x = np.indices((SIZE[1], SIZE[0]), dtype=np.float32)
    light = np.exp(-(((x - 960) / 850) ** 2) - ((y - 364) / 780) ** 2)
    rays = np.sin((x + 0.53 * y) / 46) * 0.025 + np.sin((x + 0.57 * y) / 129) * 0.06
    glow = light * (0.90 + rays)
    grain = np.random.default_rng(692).normal(0, 0.66, y.shape)
    pixels = np.dstack(
        [
            n + glow * (s - n) + grain
            for n, s in zip(
                pygame.Color(NAVY)[:3], pygame.Color(SLATE)[:3], strict=True
            )
        ]
    )
    return bitmap(Image.fromarray(np.uint8(pixels))).convert(32)


def canvas(t):
    surface = stage().copy()
    for i in range(80):
        phase = i * 1.128
        x = (97 * i + 12 * sin(phase + 0.49 * t) + 2.4 * t) % 1920
        y = (317 * i - (4 + i % 6) * t) % 1080
        pygame.draw.aacircle(
            surface,
            "#305061" if i % 4 else "#456273",
            (round(x), round(y)),
            1.1 + 0.54 * sin(t + i),
        )
    return surface
