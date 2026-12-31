"""Animated chapter galleries with a continuous camera through the selected frame."""

from functools import cache
from math import cos, exp, pi, sin, tau

import numpy as np
import pygame
from evolution import constants as c
from evolution.aquarium import rosette
from films.demo.layout import (
    GOLD,
    PEARL,
    circle,
    color,
    ease,
    fish,
    lay,
    lettering,
    mix,
    ripple,
    word,
)
from films.recut.coves import dial
from films.recut.design import canvas

LABELS = {
    "rules": ("Food", "Hunting", "Swimming", "Breeding"),
    "experiments": ("Majority", "Coexistence", "Inheritance"),
}
HEADINGS = {"rules": "FOUR RULES", "experiments": "THREE EXPERIMENTS"}
TINTS = ("#237f76", "#2a5875", "#286597", "#6d5160", "#296581", "#285b66", "#37557d")
EDGE = "#608296"


@cache
def _water(i):
    y, x = np.mgrid[:405, :720].astype(np.float32)
    rays = x + (0.37 + 0.05 * i) * y
    light = 0.12 + 0.86 * np.exp(-(((x - 385) / 361) ** 2) - ((y - 90) / 296) ** 2)
    light *= (
        1
        + 0.083 * np.sin(rays / 28)
        + 0.041 * np.cos(rays / 12)
        + 0.035 * np.cos(rays / 8)
    )
    noise = np.random.default_rng(i).normal(0, 1.15, x.shape)
    tint = pygame.Color(TINTS[i])[:3]
    rgb = np.stack(
        [d + (b - d) * light + noise for b, d in zip(tint, (3, 15, 28), strict=True)],
        axis=-1,
    )
    return pygame.surfarray.make_surface(
        rgb.transpose(1, 0, 2).clip(0, 255).astype(np.uint8)
    )


def _shoal(out, t):
    for i, (x, y, r) in enumerate(
        (
            (537, 201, 23),
            (626, 164, 11),
            (602, 260, 18),
            (565, 111, 12),
            (640, 78, 7),
            (463, 293, 8),
        )
    ):
        leaf = rosette(r)
        p = x + 4 * sin(t + i), y + 9 * sin(t * 1.35 + 0.8 * i)
        out.blit(leaf, leaf.get_rect(center=p))
    for k in range(13):
        x = 540 + 18 * k
        top = 157 + 112 * sin(k * 2.7)
        blade = []
        for j in range(22):
            u = j / 21
            base = x + u * (16 * sin(t + u * 5 + k) + 22 * cos(k))
            y = 407 - u * (407 - top)
            blade.append((base, y, 6 * sin(pi * u) + 1))
        points = [(x - r, y) for x, y, r in blade] + [
            (x + r, y) for x, y, r in reversed(blade)
        ]
        pygame.draw.polygon(out, ("#0d5055", "#146363", "#217565")[k % 3], points)
    surge = 0.5 + 0.5 * cos(t * 1.72)
    for i, (x, y, length, slope) in enumerate(
        (
            (116, 159, 136, 0.04),
            (219, 87, 130, 0.18),
            (177, 294, 169, -0.16),
            (348, 193, 279, 0.02),
        )
    ):
        fish(
            out,
            0,
            x + 34 * surge,
            y + 11 * sin(1.76 * t + i),
            length,
            t + i,
            slope + 0.045 * cos(t * 2 + i),
        )
    ripple(out, (537, 201), t % (tau / 1.72), 64, "#e7ffad")


def _hunt(out, t):
    gain = 0.5 + 0.5 * cos(1.69 * t)
    for i in range(7):
        y = 164 + i * 19 + 8 * sin(i + 6 * t)
        x = 95 + gain * 69
        pygame.draw.aaline(out, "#7ab9c5", (x - 100 + i * 7, y + 20), (x, y))
    fish(out, 1, 266 + gain * 94, 204 + 11 * sin(t * 1.69), 367, t * 1.22, -0.12)
    fish(
        out,
        4,
        565 + gain * 39,
        145 + 29 * sin(t * 1.69 + 0.75),
        117,
        t * 1.55,
        -0.27 + 0.11 * cos(t * 1.69),
    )


def _swim(out, t):
    for j in range(-4, 5):
        points = []
        y0 = 207 + 27 * j
        for x in range(-12, 745, 6):
            bow = exp(-(((x - 392) / 193) ** 2))
            y = (
                y0
                + sin(x / 62 + t * 3.1 + j) * 6
                + (1 if j > 0 else -1) * bow * (67 - 5 * abs(j))
            )
            points.append((x, y))
        pygame.draw.aalines(out, "#3d7092", False, points)
        first = int((j * 23 - 64 * t) % 144) - 20
        streak = points[max(0, first) : max(0, first + 20)]
        if len(streak) > 1:
            pygame.draw.aalines(out, "#b2ebff", False, streak)
    fish(out, 2, 368 + 18 * cos(t * 1.3), 202 + 7 * sin(t * 1.3), 431, t * 0.55, -0.04)


def _breed(out, t):
    for side in (-1, 1):
        angle = 0.29 if side < 0 else pi - 0.29
        x = 360 + side * (179 + 14 * sin(t * 1.3))
        fish(out, 4, x, 147 + 15 * cos(t * 1.3 + side), 253, t + side, angle)
    pos = 360 + 18 * sin(t * 1.74), 282 + 8 * cos(t * 1.74)
    ripple(out, pos, t % 2, 104, GOLD, 1.8)
    fish(out, 4, *pos, 133 + 4 * sin(t * 2), t * 1.3, -0.17)


def _majority(out, t):
    for i in range(12):
        row, col = divmod(i, 4)
        x, y = 39 + col * 163, 28 + row * 119
        bounds = pygame.Rect(x, y, 153, 108)
        pygame.draw.rect(out, "#0a2939", bounds, border_radius=10)
        pygame.draw.rect(out, "#498498", bounds, 2, border_radius=10)
        for j in range(4):
            kind = (i * 7 + j) % 5 if j < 2 else (i * 7) % 5
            px = x + 43 + j % 2 * 65 + 8 * cos(t * 1.72 + i + j)
            py = y + 32 + j // 2 * 45 + 6 * sin(1.4 * t + i + j)
            fish(
                out,
                kind,
                px,
                py,
                (46, 57, 62, 54, 46)[kind],
                t + j,
                0.16 * sin(i + j + t),
            )


def _cove(out, t):
    dial(out, t * 2, 360, 202, 149)
    x = 182 + 12 * sin(1.2 * t)
    fish(out, 1, x, 155 + 11 * cos(1.2 * t), 241, t, -0.21)
    fish(out, 4, 720 - x, 253 + 16 * sin(1.23 * t), 210, t + 0.4, pi - 0.2)


def _tails(out, t):
    for i, trait in enumerate((0.13, 0.53, 0.98)):
        y = 77 + i * 120
        x = 371 + 12 * cos(t * 1.65 + i)
        g = c.ARCHETYPES[0]._replace(tail=trait)
        fish(out, 0, x, y, 220, t * 0.77, 0, g, phase=t * 3.1 + 0.35 * i)
        r = 28 + 24 * trait
        circle(out, (x - 89, y), r, GOLD, 2)
        pygame.draw.aaline(out, GOLD, (x - 89 - r, y), (x - 180, y))
        circle(out, (x - 180, y), 3.5, GOLD)


PAINTERS = (_shoal, _hunt, _swim, _breed, _majority, _cove, _tails)


def _picture(i, t):
    out = _water(i).copy()
    for j in range(54):
        x = (j * 31.92 + 15 * cos(t + j) - t * 7) % 720
        y = (j * 74.2 + 171 * i - t * (3 + j % 7)) % 405
        circle(out, (x, y), 1.2 + j % 3 * 0.42, "#699aa5")
    PAINTERS[i](out, t)
    return out


class Atlas:
    def __init__(
        self,
        group: str,
        index: int,
        seconds: float,
        before: pygame.Surface,
        after: pygame.Surface,
    ):
        if group not in LABELS or not 0 <= index < len(LABELS[group]):
            raise ValueError(f"Unknown chapter {group} {index}")
        self.group = group
        self.index = index
        self.seconds = seconds
        self.before = before
        self.after = after
        if group == "rules":
            self.boxes = [
                pygame.Rect(257 + 750 * (i % 2), 143 + 460 * (i // 2), 656, 369)
                for i in range(4)
            ]
            self.header = 77
        else:
            self.boxes = [pygame.Rect(70 + 610 * i, 344, 560, 315) for i in range(3)]
            self.header = 207

    def __call__(self, t: float) -> pygame.Surface:
        if t <= 0:
            return self.before.copy()
        if t >= self.seconds:
            return self.after.copy()
        opening = self.index == 0
        pull = 0 if opening else 1 - ease(t, 0, 1.25)
        push = ease(t, self.seconds - 1.5, self.seconds)
        choose = ease(t, 7 if opening else 1.29, 7.63 if opening else 1.98)
        previous = 0 if opening else 1 - ease(t, 1.21, 1.8)
        out = canvas(t)
        target = self.boxes[self.index - (1 if pull else 0)]
        travel = pull + push
        scale = mix(1, 1920 / target.width, travel)
        dx, dy = (1 - travel - scale) * target.x, (1 - travel - scale) * target.y
        title_y = self.header * scale + dy
        if -120 < title_y < 1200:
            heading = word(
                out,
                HEADINGS[self.group],
                960 * scale + dx,
                title_y,
                70,
                "display",
                PEARL,
                tracking=6,
                zoom=scale,
            )
            for side in (-1, 1):
                x = (heading.left if side < 0 else heading.right) + side * 40 * scale
                end = x + side * 156 * scale
                pygame.draw.aaline(out, "#aa9675", (x, title_y), (end, title_y))
                radius = 5 * scale
                pygame.draw.polygon(
                    out,
                    GOLD,
                    [
                        (x - radius, title_y),
                        (x, title_y - radius),
                        (x + radius, title_y),
                        (x, title_y + radius),
                    ],
                )
        for i, box in enumerate(self.boxes):
            reveal = ease(t, 0.06 + 0.095 * i, 0.96 + 0.095 * i) if opening else 1
            if reveal == 0:
                continue
            bounds = pygame.Rect(
                round(box.left * scale + dx),
                round(box.top * scale + dy + 57 * (1 - reveal)),
                round(box.width * scale),
                round(box.height * scale),
            )
            if not bounds.inflate(40, 310).colliderect(out.get_rect()):
                continue
            emphasis = (
                choose if i == self.index else previous if i == self.index - 1 else 0
            )
            dim = 1 - 0.52 * (max(choose, previous) - emphasis)
            self._tile(out, bounds, i, t, emphasis, dim * reveal, scale)
        if opening and t < 1.3:
            frame = self.before.copy()
            lay(frame, out, ease(t, 0, 0.88))
            return frame
        return out

    def _tile(self, out, bounds, i, t, emphasis, opacity, scale):
        shot = None
        amount = 0
        if i == self.index:
            shot = self.after
            amount = ease(t, self.seconds - 2.12, self.seconds - 1.5)
        elif i == self.index - 1:
            shot = self.before
            amount = 1 - ease(t, 1.21, 1.75)
        offset = 0 if self.group == "rules" else 4
        tint = color("#192e42", color(EDGE, GOLD, emphasis), opacity)
        pygame.draw.rect(out, tint, bounds.inflate(8, 8), 4)
        if emphasis:
            pygame.draw.rect(
                out, color("#304350", GOLD, emphasis * 0.78), bounds.inflate(20, 20), 2
            )
        if amount < 1:
            image = pygame.transform.smoothscale(_picture(i + offset, t), bounds.size)
            lay(out, image, opacity, bounds)
        if amount:
            lay(
                out,
                pygame.transform.smoothscale(shot, bounds.size),
                amount * opacity,
                bounds,
            )
        y = bounds.bottom + (43 if self.group == "rules" else 72) * scale
        if -70 < y < 1150:
            width = lettering(LABELS[self.group][i], 51, "book", PEARL, 0).get_width()
            digits = lettering(f"{i + 1:02d}", 37, "mono", GOLD, 0).get_width()
            x = bounds.centerx + (digits - width) * scale / 2
            word(
                out,
                f"{i + 1:02d}",
                x - 30 * scale,
                y,
                37,
                "mono",
                GOLD,
                opacity,
                "midright",
                zoom=scale,
            )
            word(
                out,
                LABELS[self.group][i],
                x + 30 * scale,
                y,
                51,
                "book",
                PEARL,
                opacity,
                "midleft",
                zoom=scale,
            )
            pygame.draw.line(out, tint, (x, y - 20 * scale), (x, y + 20 * scale), 2)
