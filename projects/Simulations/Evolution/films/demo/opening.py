"""An atlas becomes executable inheritance and then a living school."""

from bisect import bisect_right
from functools import lru_cache
from math import atan2, cos, exp, log, pi, sin
from random import Random

import pygame
from evolution import constants as c

from . import CUTS, FPS, ROOT, SIZE
from .layout import (
    DARK,
    INK,
    PEARL,
    bitmap,
    ease,
    fade,
    fish,
    font,
    ground,
    lay,
    linger,
    mix,
    settle,
    swoop,
    word,
)
from .plates import plate
from .reef import Reef

PRINTS = (
    (0, 1630, 930, 1, 1.081),
    (4, 1150, 759, 1.68, 1.42),
    (2, 1936, 782, 1.32, 1.59),
    (3, 2063, 766, 1.66, 1.42),
    (1, 563, 755, 2.62, 3.32),
)
COLUMNS = (2, 4, 6, 6, 4, 3, 4, 5, 7, 9, 10, 11, 12, 12, 12, 12, 12, 11, 10, 9, 7, 5, 3)


@lru_cache(maxsize=5)
def engraving(kind):
    return bitmap(plate(kind)).convert(32)


def crop(source, size, center, zoom):
    w, h = size
    sw, sh = source.get_size()
    width = round(min(sw, sh * w / h) / zoom)
    area = pygame.Rect(0, 0, width, round(width * h / w))
    area.center = tuple(round(v) for v in center)
    area.clamp_ip(source.get_rect())
    return pygame.transform.smoothscale(source.subsurface(area), size)


@lru_cache(maxsize=1)
def source_code():
    layer = ground(False).copy()
    file = "evolution/genetics.py"
    source = (ROOT / file).read_text().splitlines()
    start = next(i for i, s in enumerate(source) if "original = rng.choice" in s)
    word(layer, file, 236, 310, 30, "mono", "#9aaeb8", anchor="midleft")
    for n, line in enumerate(source[start : start + 3]):
        text = line[8:]
        y = 432 + n * 105
        x = 232
        for bit in text.split(" "):
            tint = PEARL
            if bit.startswith("rng."):
                tint = "#91e4bf"
            if bit in ("if", "<", "="):
                tint = "#b59ef6"
            if bit.startswith("probability"):
                tint = "#ffca81"
            word(layer, bit, x, y, 66, "mono", tint, anchor="midleft")
            x += font("mono", 66).getlength(bit + " ")
    return layer


def atlas(t):
    i = bisect_right(CUTS, round(t * FPS)) - 1
    u = (t * FPS - CUTS[i]) / (CUTS[i + 1] - CUTS[i])
    if i == 5:
        return crop(source_code(), SIZE, (927, 533), 1 + 0.053 * u)
    k, x, y, lo, hi = PRINTS[i]
    zoom = mix(lo, hi, 0.65 * u + 0.35 * settle(u, 1.66))
    return crop(engraving(k), SIZE, (x + 47 * (u - 0.5), y - 23 * u), zoom)


def title(frame, t):
    frame.blit(ground(False), (0, 0))
    scale = 0.968 + 0.032 * exp(-1.5 * t)
    word(frame, "Introducing", 960, 422, 56, "display", "#c9d4db", zoom=scale)
    word(frame, "Evolution Lab", 960, 570, 158, "display", PEARL, zoom=scale)
    fade(frame, ease(t, 2.4, 2.64))


def shoal_points():
    coords = []
    for col, n in enumerate(COLUMNS):
        for row in range(n):
            x = (col - 11) * 69
            y = (row - (n - 1) * 0.5) * 53
            if col < 3:
                y += (-1 if row < n / 2 else 1) * (3 - col) * 76
            coords.append((x, y))
    return coords


def formation(p, t):
    x, y = p
    wave = 4.8 * t - 0.0036 * x
    sway = sin(wave) * (0.13 + max(0, -x / 764) ** 2)
    return 935 + x + 60 * (t - 10.74) - 0.05 * x * sway**2, 540 + y + 58 * sway


class Overture:
    def __init__(self, *, fade_out=True):
        self.fade_out = fade_out
        self.cam = Reef()
        self.frame = pygame.Surface(SIZE)
        self.members = self.cam.world.fish.copy()
        rng = Random(72)
        ranks = list(range(len(self.members)))
        rng.shuffle(ranks)
        targets = shoal_points()
        rng.shuffle(targets)
        self.paths = []
        count = [0] * 5
        for member, rank, target in zip(self.members, ranks, targets, strict=True):
            i = member.kind
            row, col = divmod(rank, 16)
            start = (216 + col * 99, 134 + row * 62)
            ncols = (6, 3, 3, 5, 4)[i]
            r, k = divmod(count[i], ncols)
            count[i] += 1
            cols = 332 + i * 314
            span = (40, 92, 95, 57, 65)[i]
            cluster = (
                cols + span * (k - 0.5 * (ncols - 1)),
                459
                + ((r + 0.5) - 0.5 * c.FOUNDERS[i] / ncols)
                * min(93, 600 * ncols / c.FOUNDERS[i]),
            )
            grain = rng.random()
            end = self.cam.tank.screen(member.pos)
            self.paths.append((start, cluster, target, end, grain))

    def markers(self, t):
        out = self.frame
        intro = linger(t, 4.65, 6.53)
        word(out, "176 fish", 960, 912, 109, "display", INK, intro)
        for k, num in enumerate(c.FOUNDERS):
            delay = k * 0.073
            alpha = linger(t, 6.65 + delay, 9.12 + delay)
            x = 332 + k * 314
            word(out, c.NAMES[k], x, 855 + (1 - alpha) * 26, 55, "book", DARK[k], alpha)
            word(out, num, x, 946 + (1 - alpha) * 26, 57, "display", INK, alpha)

    def migration(self, t):
        out = self.frame
        out.blit(ground(True), (0, 0))
        dive = ease(t, 11.86, 13.43)
        if dive:
            background = self.cam.frame
            self.cam.tank.water.draw(background, t, window=self.cam.tank.camera.window)
            self.cam.tank.draw_food(background, self.cam.world, 1)
            background.fill((217, 217, 217), special_flags=pygame.BLEND_RGB_MULT)
            lay(out, background, dive)
        self.markers(t)
        for f, (start, cluster, target, end, r) in zip(
            self.members, self.paths, strict=True
        ):
            k = f.kind
            appear = ease(
                t,
                4.54 + start[0] * 0.00029 + r * 0.17,
                4.97 + start[0] * 0.00029 + r * 0.17,
            )
            if appear <= 0.015:
                continue
            a = ease(t, 5.91 + r * 0.44, 7.14 + r * 0.49)
            b = ease(t, 8.48 + r * 0.69, 10.36 + r * 0.59)
            d = ease(t, 11.41 + r * 0.72, 12.95 + r * 0.55)
            school = formation(target, t)
            pos = swoop(start, cluster, a, (74 * sin(r * 16), 140 * cos(r * 10)))
            pos = swoop(pos, school, b, (168 * cos(12 * r), 222 * sin(8 * r)))
            x, y = swoop(pos, end, d, (137 * sin(6 * r), -246 * cos(12 * r)))
            size = mix(55, (32, 76, 80, 48, 48)[k], a)
            size = mix(size, 55, b)
            size = mix(size, f.genes.length * self.cam.tank.scale, d)
            angle = (
                0.07 * sin(t * 4 + 12 * r)
                + 0.34 * sin(9 * r) * sin(a * pi)
                + 0.43 * sin(8 * r) * sin(b * pi)
            )
            angle += (
                0.27
                * b
                * sin(t * 4.8 - 0.0036 * target[0])
                * max(0, -target[0] / 764) ** 2
            )
            angle = mix(angle, atan2(sin(f.angle), cos(f.angle)), d)
            fish(
                out,
                k,
                x + 44 * (appear - 1),
                y,
                size * appear,
                t,
                angle,
                f.genes,
                phase=mix(4 * t + 12 * r, f.stroke, d),
            )
        return out

    def closeup(self, t):
        cam = self.cam
        cam.seek(t - 13.5)
        z = ease(t, 13.66, 17.92)
        cam.focus_on(cam.pos(6), exp(log(15.1) * z), 1260)
        frame = cam.image(
            t,
            (6,) if z > 0.72 else (),
            0.15 + 0.23 * z,
            front=mix(0.1, 1, z),
            haze=round(mix(1570, 488, z)),
        )
        if self.fade_out:
            fade(frame, ease(t, 17.51, 18))
        return frame

    def __call__(self, t):
        if t < CUTS[-1] / FPS:
            return atlas(t)
        if t < 4.6:
            title(self.frame, t - CUTS[-1] / FPS)
            return self.frame
        if t < 13.50:
            return self.migration(t)
        return self.closeup(t)
