"""Show species presence and joint breeding separately in every cove."""

import csv
from collections import defaultdict
from functools import cache
from math import cos, pi, sin

import numpy as np
import pygame
from evolution.ecology import REEFS, WINDOW
from PIL import Image

from . import ROOT, SIZE
from .controls import COVES
from .layout import (
    GOLD,
    PEARL,
    bitmap,
    circle,
    color,
    ease,
    fade,
    fish,
    gradient,
    ground,
    linger,
    mix,
    ripple,
    word,
)
from .majority import clock
from .reef import Reef

TIMES = {
    "fast": (3.84, 9.96, (6.01, 7.56)),
    "slow": (9.96, 15.00, tuple(10.59 + 0.51 * i for i in range(6))),
    "cove": (
        15.00,
        24,
        tuple(15.64 + 0.47 * i for i in range(6))
        + tuple(20.34 + 0.31 * i for i in range(6)),
    ),
}
SEEDS = range(7101, 7125)


@cache
def census():
    data = defaultdict(dict)
    for name in COVES:
        for seed in SEEDS:
            data[name, 0][seed] = (True, True, False)
    with (ROOT / "results/coexistence.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            key = row["reef"], int(row["seconds"])
            if key[0] in COVES:
                data[key][int(row["seed"])] = tuple(
                    int(row[k]) > 0 for k in ("Lance", "Ember", "coexist")
                )
    for name in COVES:
        for s in range(0, 1801, WINDOW):
            if sorted(data[name, s]) != list(SEEDS):
                raise ValueError(f"Incomplete cove data at {name} {s}")
    return data


@cache
def glass():
    y, x = np.mgrid[-105:106, -105:106].astype(np.float32) / 100
    r = np.hypot(x, y)
    light = np.exp(-3.2 * ((x + 0.34) ** 2 + (y + 0.59) ** 2))
    beam = 0.1 * np.sin(23 * x + 8 * y) + 0.06 * np.cos(44 * x + 14 * y)
    rim = np.exp(-35 * np.abs(r - 0.938))
    edge = np.clip((0.951 - r) * 100, 0, 1)
    light = light * (1 + beam) + rim * 0.98
    rgba = np.stack(
        [6 + 26 * light, 25 + 65 * light, 34 + 74 * light, 255 * edge], axis=-1
    )
    return bitmap(Image.fromarray(np.uint8(rgba.clip(0, 255))))


def window(frame, x, y, i, t, lo, hi, phase, appear, strength):
    if appear < 0.016:
        return
    img = glass()
    if appear < 1:
        img = pygame.transform.rotozoom(img, 0, appear)
    frame.blit(img, img.get_rect(center=(x, y)))
    a, b, pair = (
        mix(before, after, phase) for before, after in zip(lo, hi, strict=True)
    )
    for k, j, n in ((1, 1, a), (4, -1, b)):
        u = x + j * 10 * sin(i + t * 2)
        v = y - j * 37 * (b if k == 1 else a) + 4 * cos(2 * t + i)
        size = (116 if k == 1 else 87) * n * appear
        if size > 2:
            fish(
                frame,
                k,
                u,
                v,
                size,
                t,
                (0 if j > 0 else pi) + 0.08 * cos(4 * t + i),
                phase=5 * t + i,
            )
    power = pair * strength
    if power:
        circle(frame, (x, y), 98, color("#163747", GOLD, power), 4)
        ripple(frame, (x, y), t - 18.51, 108, GOLD, 1.4)


class Hunters:
    def __init__(self):
        self.camera = Reef("delta", 7001)
        self.frame = pygame.Surface(SIZE)
        self.data = census()

    def alone(self, t):
        cam = self.camera
        cam.seek(1.02 + 0.56 * t)
        cam.focus_on(cam.pos(76), mix(10.3, 6.6, ease(t, 0, 3.8)), 1271)
        out = cam.image(t, (76,), 0.52, front=0.91)
        gradient(out, "left", 0.96)
        a = linger(t, 0.12, 3.79, 0.65)
        word(out, "0 of 64", 165, 470, 140, "display", PEARL, a, "midleft")
        word(out, "Lance majorities", 169, 627, 56, "book", "#ffad96", a, "midleft")
        fade(out, 1 - ease(t, 0, 0.37) + ease(t, 3.45, 3.84))
        return out

    def tests(self, t, name):
        out = self.frame
        out.blit(ground(False), (0, 0))
        start, end, samples = TIMES[name]
        n = sum(t >= when for when in samples)
        sample = samples[n - 1] if n else start
        previous = max(0, n - 1) * WINDOW
        current = n * WINDOW
        phase = ease(t, sample, sample + 0.31)
        before = self.data[name, previous]
        after = self.data[name, current]
        strength = linger(t, 18.19, 21.32, 0.46)
        for i, seed in enumerate(SEEDS):
            r, m = divmod(i, 6)
            a = ease(t, start + 0.047 * (r + m), start + 0.047 * (r + m) + 0.49)
            window(
                out,
                695 + m * 210,
                209 + r * 220,
                i,
                t,
                before[seed],
                after[seed],
                phase,
                a,
                strength,
            )
        x = 299
        wait = REEFS[name].digestion
        word(out, f"{wait:g} s", x, 288, 128, "display", GOLD)
        word(out, "between hunts", x, 410, 50, "book", PEARL)
        word(out, clock(current), x, 595, 91, "mono", PEARL)
        word(out, "elapsed", x, 690, 50, "book", "#97b5c5")
        pygame.draw.line(out, "#3d535a", (124, 486), (470, 486), 2)
        if name == "fast":
            caption = "24 empty coves" if current == 300 else "24 coves"
        elif name == "slow":
            caption = "Only Ember left" if current >= 600 else "24 coves"
        else:
            caption = "24 coves"
            if current >= 900:
                pairs = sum(p for _, _, p in after.values())
                caption = f"{pairs} of 24 coves"
                word(
                    out,
                    "Both breeding",
                    x,
                    787,
                    42,
                    "book",
                    PEARL,
                    ease(t, 17.92, 18.42),
                )
        word(out, caption, x, 851, 50, "italic", GOLD, 1 - 0.42 * sin(pi * phase))
        fade(
            out,
            1
            - ease(t, start, start + 0.24)
            + ease(t, end - (0.54 if name == "cove" else 0.19), end),
        )
        return out

    def __call__(self, t):
        if t < 3.84:
            return self.alone(t)
        return self.tests(t, "fast" if t < 9.96 else "slow" if t < 15 else "cove")
