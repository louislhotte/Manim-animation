"""Show shared starting variation, then every reef mean and the paired contrast."""

import csv
from math import sin
from statistics import fmean

import pygame
from evolution.selection import TIMES, condition
from evolution.simulation import World

from . import ROOT, SIZE
from .layout import (
    INK,
    MUTE,
    NIGHT,
    PEARL,
    TEAL,
    circle,
    color,
    ease,
    fade,
    fish,
    ground,
    linger,
    mix,
    ripple,
    word,
)

SEEDS = range(3001, 3065)
GROUPS = (True, False)
PALETTE = ("#69f2c2", "#ffae72")


def cohorts():
    with (ROOT / "results/selection.csv").open(newline="", encoding="utf-8") as file:
        table = {
            (int(r["seed"]), bool(int(r["schooling"])), int(r["seconds"])): float(
                r["tail"]
            )
            for r in csv.DictReader(file)
        }
    curves = [
        [[table[seed, school, t] for t in TIMES] for seed in SEEDS] for school in GROUPS
    ]
    if any(on[0] != off[0] for on, off in zip(*curves, strict=True)):
        raise ValueError("Both runs in the pair must share founder traits")
    return curves


def founders(out, t, members):
    out.blit(ground(True), (0, 0))
    release = ease(t, 1.15, 3.2)
    duplicate = ease(t, 2.38, 4.27)
    for j in (1, 0):
        if j == 1 and not duplicate:
            continue
        for i, swimmer in enumerate(members):
            row, col = divmod(i, 8)
            dx = (col - 3.5) * 103
            dy = (row - 2.5) * 118
            length = 91
            u = 960 + dx * mix(1.43, 1, duplicate) + (2 * j - 1) * duplicate * 458
            v = 570 + dy
            if i == 20:
                length = mix(1040, 91, release)
                u = mix(1055, u, release)
                v = mix(525, v, release)
            else:
                start = 1.36 + (abs(dx) + abs(dy)) * 0.00095
                p = ease(t, start, start + 0.96)
                length *= p
                u += dx * 1.1 * (1 - p)
                v += dy * 1.1 * (1 - p)
            if length > 2:
                fish(
                    out, 0, u, v, length, t, 0, swimmer.genes, phase=t * 5.2 + i * 0.64
                )
    ripple(out, (661, 526), t - 0.26, 263, TEAL, 1.37)
    a = linger(t, 0.12, 1.85)
    word(out, "Tail size", 701, 171, 83, "display", INK, a)
    word(out, "48 founders", 960, 125, 70, "display", INK, linger(t, 2.07, 5.25))
    height = round(368 * duplicate)
    pygame.draw.line(out, "#b8c2bd", (960, 556 - height), (960, 556 + height), 2)
    fade(out, 1 - ease(t, 0, 0.37) + ease(t, 4.98, 5.38))


def point(slot, score):
    return 256 + slot * 344, round(816 - 925 * (score - 0.35))


def line(out, scores, p, tint, featured):
    seen = min(3, int(p))
    pts = [point(i, scores[i]) for i in range(seen + 1)]
    if seen < 3:
        pts.append(point(p, mix(scores[seen], scores[seen + 1], p - seen)))
    if featured:
        pygame.draw.lines(out, tint, False, pts, 6)
        for pos in pts:
            circle(out, pos, 10, tint)
    else:
        pygame.draw.aalines(out, tint, False, pts)
        circle(out, pts[-1], 3, tint)


def chart(out, t, curves, means):
    out.blit(ground(False), (0, 0))
    word(out, "Mean tail size", 936, 104, 75, "display", PEARL)
    for i in range(4, 11):
        x, y = point(0, i / 10)
        pygame.draw.line(out, "#33414b", (x, y), (1288, y))
        word(out, f"{i / 10:.1f}", x - 44, y, 35, "mono", "#a9b8c0", anchor="midright")
    for j, label in enumerate(("Founders", "0–150 s", "150–300 s", "300–450 s")):
        x = point(j, 0)[0]
        word(out, label, x, 884, 40, "book", PEARL)
    word(out, "Birth window", 942, 973, 41, "italic", "#a2b9bc")
    pygame.draw.line(out, "#43545d", (544, 975), (792, 975))
    pygame.draw.line(out, "#43545d", (1098, 975), (1331, 975))
    paths = []
    for j, (group, mean, tint) in enumerate(zip(curves, means, PALETTE, strict=True)):
        start, end = ((5.76, 9.76), (11.3, 14.61))[j]
        if t < start:
            continue
        for k, values in enumerate(group):
            delay = k / 128
            p = 3 * ease(t, start + delay, end + delay)
            line(out, values, p, color(NIGHT, tint, 0.29), False)
        p = 3 * ease(t, start + 0.18, end + 0.18)
        paths.append((mean, p, tint))
        x, y = point(3, mean[-1])
        a = ease(t, end - 0.89, end + 0.36)
        yy = y - 63 if not j else y + 64
        if a:
            pygame.draw.aalines(
                out, tint, False, [(x, y), (x + 34, y), (x + 78, mix(y, yy, a))]
            )
        word(out, f"{mean[-1]:.3f}", 1544, yy - 14, 79, "book", tint, a)
        word(
            out,
            ("Schooling on", "Schooling off")[j],
            1544,
            yy + 58,
            41,
            "book",
            PEARL,
            a,
        )
    for scores, p, tint in paths:
        line(out, scores, p, tint, True)
    fx, fy = point(0, means[0][0])
    circle(out, (fx, fy), 10, PEARL)
    word(out, f"{means[0][0]:.3f}", fx + 35, fy - 68, 44, "book", PEARL)
    fade(out, 1 - ease(t, 5.38, 5.79) + ease(t, 15.56, 16))


def contrast(out, t, diffs):
    out.blit(ground(True), (0, 0))
    count = sum(d > 0 for d in diffs)
    fish(out, 0, 438 + 14 * sin(t * 2), 360, 506, t, 0.03 * sin(3 * t))
    word(
        out,
        f"{count} of {len(diffs)}",
        436,
        634,
        125,
        "display",
        INK,
        ease(t, 16.5, 17.64),
    )
    word(
        out,
        "Larger tails with schooling",
        436,
        758,
        49,
        "book",
        TEAL,
        ease(t, 16.82, 18.06),
    )
    x0 = 1170
    base = (x0, 103)
    pygame.draw.line(out, "#9eaead", base, (x0, 905), 2)
    for i, value in enumerate(diffs):
        y = 128 + 12 * i
        f = ease(t, 16.09 + i * 0.043, 17.18 + i * 0.043)
        tx = x0 + round(1500 * value * f)
        tint = TEAL if value > 0 else "#bd6439"
        if tx != x0:
            pygame.draw.line(out, tint, (x0, y), (tx, y), 6)
            circle(out, (tx, y), 4, tint)
    for v in (-0.2, 0, 0.2, 0.4):
        word(out, f"{v:+.1f}" if v else "0", x0 + 1500 * v, 936, 32, "mono", MUTE)
    word(out, "Tail size with schooling minus without", 1325, 1000, 39, "italic", INK)
    fade(out, 1 - ease(t, 16, 16.41) + ease(t, 21.5, 22))


class Selection:
    def __init__(self):
        self.frame = pygame.Surface(SIZE)
        self.members = sorted(
            World(condition(3001, True)).fish, key=lambda f: f.genes.tail
        )
        self.curves = cohorts()
        self.means = [
            [fmean(column) for column in zip(*group, strict=True)]
            for group in self.curves
        ]
        self.diffs = sorted(
            (on[-1] - off[-1] for on, off in zip(*self.curves, strict=True)),
            reverse=True,
        )

    def __call__(self, t):
        out = self.frame
        if t < 5.38:
            founders(out, t, self.members)
        elif t < 16:
            chart(out, t, self.curves, self.means)
        else:
            contrast(out, t, self.diffs)
        return out
