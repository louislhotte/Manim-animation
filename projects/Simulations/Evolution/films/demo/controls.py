"""Two interventions, each tested with matching founders."""

from math import cos, pi, sin

import pygame
from evolution import constants as c
from evolution.ecology import REEFS
from evolution.selection import condition
from evolution.simulation import World

from . import SIZE
from .layout import (
    DARK,
    GOLD,
    NIGHT,
    PAPER,
    PEARL,
    arc,
    circle,
    ease,
    fade,
    fish,
    gradient,
    ground,
    lay,
    linger,
    mix,
    rise,
    word,
)
from .opening import crop, engraving
from .reef import Reef, ticks

COVES = ("fast", "cove", "slow")
WAITS = tuple(REEFS[name].digestion for name in COVES)


def halves(out, t):
    out.blit(ground(True), (0, 0))
    for j, (k, title) in enumerate(((1, "Time between hunts"), (0, "Schooling"))):
        start = 0.1 + j * 0.35
        f = ease(t, start, start + 0.97)
        x = 480 + j * 960
        pic = crop(
            engraving(k), (958, 690), (790 if j == 0 else 2400, 765), 1.27 + 0.11 * t
        )
        pic = pygame.transform.flip(pic, True, False)
        h = round(f * 690)
        if h:
            out.blit(pic, (x - 479, 0), (0, 690 - h, 958, h))
        rise(out, title, x, 863, 68, t, start + 0.51, 3.83, style="display")
    fade(out, 1 - ease(t, 0, 0.4))
    fade(out, ease(t, 3.39, 3.88), PAPER)


def opposition(out, t):
    out.blit(ground(True), (0, 0))
    split = 756
    rule = round(358 * ease(t, 3.87, 4.76))
    pygame.draw.line(out, "#c1c3ba", (split, 540 - rule), (split, 540 + rule), 2)
    for k, n, col, x, h, dx, dy, length in (
        (1, 12, 3, 382, 612, 170, 154, 144),
        (4, 140, 14, 1300, 612, 67, 65, 58),
    ):
        delay = 0.81 if k == 4 else 0.06
        rise(
            out,
            f"{n} {c.NAMES[k]}",
            x,
            163,
            87,
            t,
            3.77 + delay,
            8.05,
            style="display",
            tint=DARK[k],
        )
        for i in range(n):
            r, m = divmod(i, col)
            enter = 3.82 + delay + 0.09 * r + 0.04 * m
            f = ease(t, enter, enter + 0.71)
            if f < 0.01:
                continue
            u = x + dx * (m - (col - 1) * 0.5)
            v = h + dy * (r - (n / col - 1) * 0.5)
            side = 1 if k == 1 else -1
            u += side * (-281 * (1 - f) + 6 * cos(1.7 * t + i))
            v += 3 * sin(i + t * 2)
            fish(
                out,
                k,
                u,
                v,
                length * f,
                t,
                pi * (k == 4) + 0.04 * sin(3 * t + i),
                phase=5 * t + i * 0.73,
            )


def chronometer(frame, x, y, seconds, alpha):
    glass = pygame.Surface((352, 352), pygame.SRCALPHA)
    circle(glass, (176, 176), 163, (1, 15, 27, 186))
    lay(frame, glass, alpha, (x - 176, y - 176))
    ticks(frame, (x, y), 154, alpha, "#e1eadc")
    arc(frame, (x, y), 166, seconds / 20 * alpha, GOLD, 4)
    word(frame, f"{seconds:g} s", x, y, 72, "book", PEARL, alpha)


class Controls:
    def __init__(self):
        self.frame = pygame.Surface(SIZE)
        self.cove = [Reef(key, 7112) for key in COVES]
        self.schools = []
        for enabled in (True, False):
            camera = Reef("delta", 3001)
            camera.world = World(condition(3001, enabled))
            camera.visible = camera.world.fish
            self.schools.append(camera)

    def triptych(self, t):
        out = self.frame
        for j, cam in enumerate(self.cove):
            x = 320 + 640 * j
            f = ease(t, 7.36 + 0.14 * j, 8.17 + 0.14 * j)
            h = round(f * 1080)
            if h <= 1:
                continue
            cam.seek(17 + 1.24 * (t - 7.36))
            cam.focus_on(complex(540 + 38 * (t - 7.36), 360), 1.23)
            img = cam.image(t, shade=0.13, front=0.35)
            gradient(img, "bottom", 1)
            out.blit(img, (x - 320, 1080 - h), (640, 0, 640, h))
            if j:
                pygame.draw.line(out, NIGHT, (x - 320, 1080 - h), (x - 320, 1080), 4)
            chronometer(
                out, x, 811, WAITS[j], ease(t, 8.11 + j * 0.38, 9.25 + j * 0.38)
            )
        fade(out, ease(t, 11.67, 12.05))

    def pair(self, t):
        out = self.frame
        out.blit(ground(False), (0, 0))
        f = ease(t, 13.33, 16.17)
        w = round(mix(1512, 862, f))
        h = round(w * 9 / 16)
        clock = max(0, (t - 15.67) * 1.62)
        for j in (1, 0):
            if j and not f:
                continue
            camera = self.schools[j]
            camera.seek(clock)
            img = camera.image(t, shade=0.03, front=0.22)
            view = pygame.transform.smoothscale(img, (w, h))
            x = round(960 + (2 * j - 1) * 452 * f)
            rect = view.get_rect(center=(x, round(578 - 41 * f)))
            area = out.get_rect()
            if f:
                half = pygame.Rect(960 * j, 0, 960, 1080)
                out.set_clip(half)
            out.blit(view, rect)
            out.set_clip(area)
            words = ("Schooling on", "Schooling off")[j]
            rise(
                out,
                words,
                x,
                900,
                66,
                t,
                15.56 + j * 0.36,
                21.99,
                style="display",
                tint=c.COLORS[0] if not j else PEARL,
            )
        word(
            out,
            "48 Shoal",
            960,
            mix(80, 161, f),
            61,
            "book",
            PEARL,
            linger(t, 12.02, 14.82),
        )
        word(out, "Mutation off", 960, 166, 57, "italic", GOLD, linger(t, 14.58, 18.79))
        word(
            out,
            "64 matched pairs",
            960,
            166,
            57,
            "book",
            PEARL,
            linger(t, 18.75, 21.85),
        )
        fade(out, 1 - ease(t, 12.05, 12.48) + ease(t, 21.49, 22))

    def __call__(self, t):
        if t < 3.86:
            halves(self.frame, t)
        elif t < 12.05:
            if t < 8.5:
                opposition(self.frame, t)
            self.triptych(t)
        else:
            self.pair(t)
        return self.frame
