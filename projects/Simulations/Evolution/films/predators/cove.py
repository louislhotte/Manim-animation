"""Follow the last meals and a recorded four-generation lineage."""

import csv
from math import cos, sin, tau

import pygame
from evolution import constants as c
from films.kit import FPS, SIZE, smooth

from . import ROOT
from .camera import Camera, Lens, blur, dim, icon, ink, mix, ramp


def cut(frame, t, begin, end, edge=0.32):
    dim(frame, 1 - smooth(t, begin, begin + edge) + smooth(t, end - edge, end))


def initial_counts(frame, t):
    for x, kind, number, at in [(580, 1, 12, 4.65), (1350, 4, 140, 5.96)]:
        k = smooth(t, at - 0.2, at + 0.2)
        if k:
            icon(frame, kind, (x - 115, 815), 154 * k, -0.05, 4 * t)
            ink(frame, number, (x + 100, 815), 106, k, c.COLORS[kind])


def cove(seconds):
    shot = Camera("fast", 7112)
    slow = Camera("slow", 7112)
    lens = Lens()
    frame = pygame.Surface(SIZE)
    for i in range(seconds * FPS):
        t = i / FPS
        if t < 7.8:
            shot.seek(t * 0.62)
            shot.follow(616 + 382j, 2.4 - 1.4 * smooth(t, 0.1, 5.55))
            shot.draw(frame, t, shade=0.09 + 0.32 * smooth(t, 4.2, 5.2))
            lens.finish(frame, t, shot)
            initial_counts(frame, t)
            cut(frame, t, 0, 7.8, 0.47)
        elif t < 14.5:
            time = ramp(t, [(7.8, 133.7), (10.2, 135.7), (11.62, 136.3), (14.5, 137.4)])
            shot.seek(time)
            a, b = 484, 472
            if i == round(7.8 * FPS):
                shot.focus = None
            shot.follow(
                mix(shot.pos(a), shot.pos(b), 0.46 * (1 - smooth(t, 11.3, 12.4))),
                2 + 4 * smooth(t, 7.9, 11.76),
                0.22,
            )
            shot.draw(frame, t, (a, b), 0.25)
            lens.finish(frame, t, shot)
            lens.fx.burst(frame, shot.tank.screen(shot.pos(b)), 250, t - 11.62, seed=b)
            ink(frame, "13 s", (1515, 215), 120, smooth(t, 8, 8.6), title=True)
            cut(frame, t, 7.8, 14.5)
        elif t < 19.8:
            shot.seek(171.2 + t - 16.9)
            if i == round(14.5 * FPS):
                shot.focus = None
            shot.follow(shot.pos(502), 5.6 - 3.8 * smooth(t, 16.9, 19.8))
            shot.draw(frame, t, (502,), 0.32)
            lens.finish(frame, t, shot)
            lens.scatter(frame, shot.tank.screen(shot.pos(502)), t - 16.9)
            cut(frame, t, 14.5, 19.8)
        else:
            slow.seek(353.5 + (t - 23.49) * 0.84)
            slow.follow(slow.pos(815), 5.15 - 4.1 * smooth(t, 23.5, 27.7))
            slow.draw(frame, t, (815,) if t < 23.49 else (), 0.25)
            lens.finish(frame, t, slow)
            lens.scatter(frame, slow.tank.screen(slow.pos(815)), t - 23.49)
            ink(
                frame,
                "16 s",
                (1515, 215),
                120,
                smooth(t, 20.2, 21) * (1 - smooth(t, 24, 25)),
                title=True,
            )
            cut(frame, t, 19.8, seconds, 0.44)
        yield frame


BIRTHS = (
    (0, 7.9, 5.93, 758.0, 2052, 2066, 2113),
    (7.9, 10.8, 9.82, 780.3, 2113, 2088, 2169),
    (10.8, 13.07, 12.33, 799.4, 2169, 2159, 2224),
    (13.07, 17.2, 14.55, 863.2, 2224, 2308, 2374),
)


def family_birth(shot, lens, frame, t, beat):
    start, end, at, instant, a, b, child = beat
    moment = instant + (t - at) * 0.72
    shot.seek(moment)
    target = (shot.pos(a) + shot.pos(b)) / 2
    if moment >= instant:
        born = shot.world.pedigree[child]
        if sorted(born.parents) != sorted((a, b)):
            raise ValueError(f"Unexpected parents of {child}")
        target = mix(target, shot.pos(child), smooth(t, at, at + 0.86))
    if t - start < 1 / FPS:
        shot.focus = None
    shot.follow(target, 2.15 + 3.1 * smooth(t, max(start, at - 2.8), at + 0.7), 0.4)
    before = 1 - smooth(t, at, at + 0.24)
    shot.draw(frame, t, (a, b) if t < at else (child,), 0.54 - 0.17 * before)
    lens.finish(frame, t, shot)
    if t >= at:
        center = shot.tank.screen(shot.pos(child))
        lens.fx.burst(frame, center, 215, t - at, seed=child)
        follow_glint(
            frame,
            center,
            t - at,
            shot.world.pedigree[child].genes.length * shot.tank.scale,
        )
    if child == 2113:
        ink(
            frame,
            "14.7 s",
            (1480, 180),
            115,
            smooth(t, 3.8, 4.5) * (1 - smooth(t, 6, 6.6)),
            title=True,
        )
    cut(frame, t, start, end, 0.16 if start else 0.45)


def follow_glint(frame, center, age, length):
    radius = length * (0.79 + 0.06 * sin(age * 4))
    for k in range(24):
        angle = 2.3 * age + k * 0.033
        r = radius * (0.92 + 0.08 * cos(0.8 * age))
        for sign in (-1, 1):
            x = center[0] + sign * r * cos(angle)
            y = center[1] + sign * r * sin(angle)
            pygame.draw.aacircle(frame, "#ffe5a0", (x, y), 1 + k * 0.18)


def result_ring(frame, t, counts):
    for i, row in enumerate(counts):
        theta = tau * i / len(counts) + 0.04 * t
        x = 960 + 385 * sin(theta)
        y = 529 - 385 * cos(theta)
        reveal = smooth(t, 17.5 + i * 0.114, 17.75 + i * 0.114)
        if not reveal:
            continue
        alive = row["coexist"] == "1"
        color = c.COLORS[1] if alive else "#437585"
        pygame.draw.aacircle(frame, color, (x, y), reveal * (32 if alive else 19))
        if alive:
            pygame.draw.aacircle(frame, "#ffe7b0", (x, y), reveal * 14)
    value = sum(int(row["coexist"]) for row in counts)
    ink(frame, f"{value} / {len(counts)}", (960, 529), 154, smooth(t, 19.9, 20.6))


def family(seconds):
    shot = Camera("cove", 7112)
    with (ROOT / "results/coexistence.csv").open(encoding="utf-8") as source:
        counts = [
            r
            for r in csv.DictReader(source)
            if r["reef"] == "cove" and r["seconds"] == "900"
        ]
    lens = Lens()
    frame = pygame.Surface(SIZE)
    for i in range(seconds * FPS):
        t = i / FPS
        if t < 17.2:
            beat = next(b for b in BIRTHS if t < b[1])
            family_birth(shot, lens, frame, t, beat)
        elif t < 23.75:
            shot.seek(896.9 + 0.68 * (t - 17.2))
            shot.follow(559 + 378j, 1.4 + 0.12 * (t - 17.2))
            shot.draw(frame, t, shade=0.62)
            blur(frame, 256)
            lens.finish(frame, t, shot)
            result_ring(frame, t, counts)
            cut(frame, t, 17.2, 23.75, 0.43)
        else:
            shot.seek(1144.3 + (t - 27.91) * 0.63)
            if t - 23.75 < 1 / FPS:
                shot.focus = None
            shot.follow(shot.pos(2752), 5.6 - 3.7 * smooth(t, 27.9, 31), 0.2)
            shot.draw(frame, t, (2752,), 0.26)
            lens.finish(frame, t, shot)
            lens.scatter(frame, shot.tank.screen(shot.pos(2752)), t - 27.91)
            cut(frame, t, 23.75, seconds, 0.6)
        yield frame
