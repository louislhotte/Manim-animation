"""Pull away from a single live camera to the sixty-four recorded delta reefs."""

from functools import lru_cache
from math import ceil, exp, log, tau

import numpy as np
import pygame
from evolution import constants as c
from evolution.ecology import REEFS

from . import HEIGHT, SIZE, WIDTH
from .layout import (
    GOLD,
    NIGHT,
    PEARL,
    ease,
    fade,
    fish,
    gradient,
    ground,
    lay,
    linger,
    mix,
    word,
)
from .reef import Reef
from .tracks import SEEDS, load, references

COLS = 8
SLOTS = list(SEEDS)
SLOTS[:2], SLOTS[27:29] = SLOTS[27:29], SLOTS[:2]
TILE = 480
MINI = TILE, TILE * 9 // 16
CARD = 192, 108
CENTRAL = (7001, 7002)


def wall_seconds(t):
    if t < 21.14:
        return 1 + t
    if t >= 26.99:
        return min(3600, 3600 + t - 29.12)
    return mix(22.14, 3597.87, ease(t, 21.14, 26.99))


def grid(slot, amount=1):
    row, col = divmod(slot, COLS)
    width = round(WIDTH * exp(log(CARD[0] / WIDTH) * amount))
    height = round(width * 9 / 16)
    gutter = round(4 + 6 * amount)
    x = 960 + (col - 3.5) * (width + gutter)
    y = 540 + (row - 3 - 0.5 * amount) * (height + gutter) + 37 * amount
    rect = pygame.Rect(0, 0, width, height)
    rect.center = round(x), round(y)
    return rect


@lru_cache(maxsize=32)
def silhouette(kind, length):
    width = 2 * ceil(length * 1.6)
    tile = pygame.Surface((width, width), pygame.SRCALPHA)
    fish(tile, kind, width / 2, width / 2, length * 2, 0)
    return tile


@lru_cache(maxsize=4096)
def sprite(kind, length, degrees):
    image = pygame.transform.rotozoom(silhouette(kind, length), -degrees * 7.5, 0.5)
    box = image.get_bounding_rect()
    return (
        image.subsurface(box),
        box.x - image.get_width() // 2,
        box.y - image.get_height() // 2,
    )


def draw_school(target, pose):
    scale = target.get_width() / c.WIDTH
    xy = np.rint(pose[:, :2] * scale).astype(int)
    kinds = pose[:, 4].astype(int)
    sizes = np.maximum(3, np.rint(pose[:, 6] * scale)).astype(int)
    angles = (
        np.rint((pose[:, 2] + 0.06 * np.sin(pose[:, 3])) * (48 / tau)).astype(int) % 48
    )
    stamps = []
    for (x, y), kind, length, angle in zip(
        xy.tolist(), kinds.tolist(), sizes.tolist(), angles.tolist(), strict=True
    ):
        image, dx, dy = sprite(kind, length, angle)
        stamps.append((image, (x + dx, y + dy), None, pygame.BLEND_PREMULTIPLIED))
    target.blits(stamps, doreturn=False)


def stacked(seed):
    series = [REEFS["delta"].founders]
    series.extend(
        tuple(int(r[k]) for k in c.NAMES) for r in references()[seed].values()
    )
    values = np.asarray(series, dtype=float)
    height = values.sum(axis=1)
    if not height.all():
        raise ValueError(f"Empty delta history at seed {seed}")
    return values.cumsum(axis=1) / height[:, None]


def history_chart(seed, size=CARD):
    w, h = size
    area = pygame.Surface((w * 2, h * 2))
    bounds = stacked(seed)
    for k in reversed(range(5)):
        points = [
            (round(2 * w * i / (len(bounds) - 1)), round(2 * h * (1 - row[k])))
            for i, row in enumerate(bounds)
        ]
        pygame.draw.polygon(area, c.COLORS[k], [(0, 2 * h), *points, (2 * w, 2 * h)])
    return pygame.transform.smoothscale(area, size)


class Mirror:
    def __init__(self):
        self.cameras = [Reef("delta", seed) for seed in CENTRAL]
        self.frame = pygame.Surface(SIZE)

    def hero(self, index, t, at):
        camera = self.cameras[index]
        camera.seek(at)
        zoom = exp(log(7.5) * (1 - ease(t, 6.53, 10.26)))
        zoom += 2.1 * (1 - ease(t, 0.06, 2.77))
        pan = ease(t, 6.1, 8.0)
        x = 960 + 480 * pan * (1 if not index else -1)
        camera.focus_on(camera.pos(76), zoom, x)
        subjects = (76,) if t < 8.06 else ()
        return camera.image(
            t,
            subjects,
            0.38 - 0.27 * ease(t, 6.61, 8.04),
            haze=round(450 + 760 * ease(t, 7.44, 8.04)),
            front=1 - 0.81 * ease(t, 6.47, 9.24),
        )

    def opening(self, t):
        out = self.frame
        out.fill(NIGHT)
        f = ease(t, 1.28, 2.94)
        at = 1 + t
        px = round(960 * (2 - f))
        still = ease(t, 6.1, 8)
        offset = round(480 * (f + still))
        width = round(4 * f)
        primary = self.hero(0, t, at)
        out.blit(primary, (-offset, 0), (0, 0, offset + px - width // 2, HEIGHT))
        if f:
            second = primary if t < 5.52 else self.hero(1, t, at)
            out.blit(second, (px + width // 2, 0), (960 - offset, 0, 1920 - px, 1080))
        op = linger(t, 2.18, 7.53)
        if op:
            gradient(out, "bottom", 0.85 * op)
            for x, number in ((480, 7001), (1440, 7001 if t < 5.52 else 7002)):
                word(out, "Seed", x - 81, 935, 41, "italic", PEARL, op)
                word(
                    out,
                    number,
                    x + 46,
                    935,
                    59,
                    "book",
                    GOLD if number == 7002 else PEARL,
                    op,
                )
            if 5.52 <= t < 5.55:
                out.subsurface((962, 0, 958, 1080)).fill(
                    (59, 63, 59), special_flags=pygame.BLEND_RGB_ADD
                )
        fade(out, 1 - ease(t, 0, 0.4))
        return out


class Wall(Mirror):
    def __init__(self):
        super().__init__()
        self.records = {seed: load(seed) for seed in SEEDS}
        self.mini = pygame.Surface(MINI)
        atlas = self.cameras[0].tank.water.atlas
        self.back = pygame.transform.smoothscale(atlas, MINI)
        self.back.fill((146, 170, 182), special_flags=pygame.BLEND_RGB_MULT)
        self.charts = {n: history_chart(n) for n in SEEDS}
        self.empty = pygame.Surface(CARD)
        self.empty.fill("#0a1a23")
        self.underlay = {seed: self.little(seed, 22.14, CARD) for seed in SEEDS}

    def little(self, seed, at, size):
        self.mini.blit(self.back, (0, 0))
        pose = self.records[seed].pose(at)
        draw_school(self.mini, pose)
        return pygame.transform.smoothscale(self.mini, size)

    def picture(self, seed, t, at, rect):
        if seed in CENTRAL and t < 11.85:
            index = CENTRAL.index(seed)
            view = self.hero(index, t, at)
            if rect.size != SIZE:
                view = pygame.transform.smoothscale(view, rect.size)
            if t > 11.05:
                lay(view, self.little(seed, at, rect.size), ease(t, 11.05, 11.84))
            return view
        return self.little(seed, at, rect.size)

    def tile(self, slot, t, at, rect):
        seed = SLOTS[slot]
        if t < 21.14:
            img = self.picture(seed, t, at, rect)
            self.frame.blit(img, rect)
            if seed not in CENTRAL:
                row, col = divmod(slot, COLS)
                distance = max(abs(row - 3), abs(col - 3.5))
                progress = ease(t, 8.43 + distance * 0.88, 9.4 + distance * 1.18)
                fade(
                    self.frame.subsurface(rect.clip(self.frame.get_rect())),
                    0.65 * (1 - progress),
                )
        if t >= 20.54:
            if t < 27.95:
                if t >= 21.14:
                    self.frame.blit(self.underlay[seed], rect)
                amt = 0.76 * ease(t, 20.54, 21.29)
                lay(self.frame, self.empty, amt, rect.topleft)
                w = round(rect.width * at / 3600) if t >= 21.14 else 0
                if w > 0:
                    self.frame.blit(self.charts[seed], rect, (0, 0, w, rect.h))
                if 0 < w < rect.w:
                    pygame.draw.line(
                        self.frame,
                        PEARL,
                        (rect.left + w, rect.top),
                        (rect.left + w, rect.bottom - 1),
                        2,
                    )
            if t > 27.11:
                f = ease(t, 27.11, 27.9)
                lay(self.frame, self.little(seed, at, rect.size), f, rect.topleft)

    def layout(self, t):
        out = self.frame
        out.blit(ground(False), (0, 0))
        z = ease(t, 8, 16.76)
        at = wall_seconds(t)
        for slot in range(64):
            rect = grid(slot, z)
            if rect.colliderect(out.get_rect()):
                self.tile(slot, t, at, rect)
        alpha = ease(t, 15.36, 16.52)
        if alpha:
            word(out, "64 reefs", 159, 62, 54, "book", PEARL, alpha, "midleft")
            minutes, seconds = divmod(int(at), 60)
            word(
                out,
                f"{minutes:02}:{seconds:02}",
                1762,
                62,
                40,
                "mono",
                GOLD,
                alpha,
                "midright",
            )
            rules = REEFS["delta"]
            word(
                out,
                f"{sum(rules.founders)} fish    ·    {rules.algae_rate:g} food particles/s    ·    {rules.digestion:g} s digestion",
                960,
                62,
                34,
                "book",
                PEARL,
                linger(t, 15.78, 20.57),
            )
            word(
                out,
                "Population share",
                960,
                62,
                41,
                "italic",
                PEARL,
                linger(t, 20.63, 27.7),
            )
        return out

    def __call__(self, t):
        if t < 8:
            return self.opening(t)
        out = self.layout(t)
        fade(out, ease(t, 29.58, 30))
        return out
