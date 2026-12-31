from math import cos, sin, tau
from random import Random

import numpy as np
import pygame
from PIL import Image, ImageDraw, ImageFilter


def _fan(mask, rng, x, y, angle, reach):
    draw = ImageDraw.Draw(mask)

    def branch(x, y, tilt, length, order):
        bend = rng.uniform(-0.2, 0.2)
        dx, dy = length * cos(tilt + bend), length * sin(tilt + bend)
        end = x + dx, y - dy
        mid = x + length * cos(tilt) * 0.48, y - length * sin(tilt) * 0.48
        width = max(1, round(0.69 * order**1.43))
        draw.line(((x, y), mid, end), 229, width)
        draw.circle(end, max(1.35, width * 0.5), 229)
        if order:
            for side in (-1, 1):
                turn = side * rng.uniform(0.16, 0.56)
                direction = 0.80 * (tilt + bend) + 0.20 * angle + turn
                branch(*end, direction, length * rng.uniform(0.68, 0.96), order - 1)

    for i in range(-2, 3):
        branch(x, y, angle + 0.42 * i, reach * rng.uniform(0.15, 0.25), 6)


def _blades(rng, x, y, reach, count):
    for i in range(count):
        length = reach * rng.uniform(0.67, 1.08)
        tilt = 0.38 + 1.12 * i / count + rng.uniform(-0.15, 0.15)
        width = rng.uniform(0.058, 0.092)
        phase = rng.random() * tau
        start = x + rng.uniform(-16, 16)
        spine = []
        for j in range(25):
            t = j / 24
            sway = 0.118 * length * t**1.65
            curve = 0.134 * t * length * sin(phase + 8.6 * t)
            half = width * length * (1 - t) ** 0.59 * (0.79 + 0.21 * sin(7 * t))
            u = start + length * t * cos(tilt) + curve * sin(tilt)
            v = y - length * t * sin(tilt) + curve * cos(tilt)
            spine.append((u, v, half * sin(tilt), half * cos(tilt), sway, 0.72 * t))
        yield spine, phase, rng.randrange(184, 255)


class _Fronds:
    def __init__(self, size, rng, *, right=False, top=False, near=False):
        self.right = right
        self.top = top
        self.near = near
        self.scale = size[0] / 960
        self.mask = Image.new("L", (268, 248))
        self.base = pygame.Surface(self.mask.size, pygame.SRCALPHA)
        self.sprite = pygame.Surface(
            tuple(max(1, round(v * self.scale)) for v in self.mask.size),
            pygame.SRCALPHA,
        )
        self.blur = ImageFilter.GaussianBlur(2.45 if near else 0.9)
        self.phase = rng.random() * tau
        self.blades = []
        if top:
            _fan(self.mask, rng, 30, 226, 0.55, 152)
        elif not near and not right:
            _fan(self.mask, rng, 68, 215, 0.78, 172)
            self.blades = list(_blades(rng, 54, 222, 162, 5))
        elif near and right:
            _fan(self.mask, rng, 48, 223, 0.87, 181)
            self.blades = list(_blades(rng, 51, 222, 148, 4))
        else:
            self.blades = list(_blades(rng, 62, 218, 183, 9))

        tint = (4, 12, 31) if near else (19, 26, 61)
        rim = (9, 24, 27) if near else (14, 23, 36)
        light = np.linspace(1, 0, self.mask.height, dtype=np.float32) ** 1.75
        if self.top:
            light = light[::-1]
        pygame.surfarray.pixels3d(self.base)[:] = np.array(tint) + light[:, None] * rim

        if not self.blades:
            self._render(0)

    def _render(self, t):
        mask = self.mask.copy()
        draw = ImageDraw.Draw(mask)
        for spine, phase, shade in self.blades:
            left, right = [], []
            for u, v, dx, dy, sway, lag in spine:
                x = u + sway * (
                    sin(0.84 * t - lag) + 0.44 * sin(1.41 * t + phase - 3 * lag)
                )
                left.append((x - dx, v - dy))
                right.append((x + dx, v + dy))
            draw.polygon(left + right[::-1], shade)
        draw.line((0, 0, self.mask.width, 0, self.mask.width, self.mask.height), 0, 16)
        mask = mask.filter(self.blur)
        alpha = np.asarray(mask)
        if self.right:
            alpha = alpha[:, ::-1]
        if self.top:
            alpha = alpha[::-1]
        pygame.surfarray.pixels_alpha(self.base)[:] = alpha.T
        pygame.transform.smoothscale(self.base, self.sprite.get_size(), self.sprite)

    def draw(self, canvas, t, pan, tilt, intensity):
        if self.blades:
            self._render(t)
        opacity = 0.94 if self.near else 0.8
        self.sprite.set_alpha(min(255, round(255 * intensity * opacity)))
        depth = 1.0 if self.near else 0.54
        drift = depth * (4 * sin(0.57 * t + self.phase) - 21 * pan)
        rise = depth * (3 * cos(0.73 * t + self.phase) - 15 * tilt)
        edge = 48 * self.scale
        x = canvas.get_width() - self.sprite.get_width() + edge if self.right else -edge
        y = -edge if self.top else canvas.get_height() - self.sprite.get_height() + edge
        canvas.blit(
            self.sprite, (round(x + drift * self.scale), round(y + rise * self.scale))
        )


class Foreground:
    """Optional close reef silhouettes with two focal distances."""

    def __init__(self, size, seed=17):
        rng = Random(seed)
        self.clusters = (
            _Fronds(size, rng, right=True, top=True),
            _Fronds(size, rng),
            _Fronds(size, rng, right=True),
            _Fronds(size, rng, near=True),
            _Fronds(size, rng, right=True, near=True),
        )

    def draw(self, surface, t_seconds, *, camera=None, intensity=1.0):
        if intensity <= 0:
            return
        x, y, w, h = camera.window if camera is not None else (0, 0, 1, 1)
        pan = (x + 0.5 * w - 0.5) * 2
        tilt = (y + 0.5 * h - 0.5) * 2
        for cluster in self.clusters:
            cluster.draw(surface, t_seconds, pan, tilt, intensity)
