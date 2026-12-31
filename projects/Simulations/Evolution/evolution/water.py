from functools import lru_cache
from math import ceil, cos, pi, sin, tau
from random import Random

import numpy as np
import pygame
from PIL import Image, ImageDraw


def _seabed(rng):
    width, height = 1280, 720
    y, x = np.mgrid[:height, :width].astype(np.float32)
    u, v = x / width, y / height

    def noise(columns, rows):
        values = rng.standard_normal((rows, columns), dtype=np.float32)
        return np.asarray(
            Image.fromarray(values).resize((width, height), Image.Resampling.BICUBIC)
        )

    depth = noise(6, 4) + 0.48 * noise(12, 8) + 0.22 * noise(25, 16)
    depth += 0.09 * noise(70, 38) + 0.06 * noise(180, 90)
    light = np.exp(-3.3 * (u + v * 0.3 - 0.45) ** 2 - 1.65 * v)
    shadow = np.clip(((u - 0.53) * 1.7) ** 2 + ((v - 0.48) * 1.4) ** 2, 0, 1)
    projection = (x + 0.75 * y) / (1 + v * 0.65)
    cast = np.interp(projection, np.arange(1550), rng.standard_normal(1550)).astype(
        np.float32
    )
    beams = np.exp(-2.2 * v) * (
        0.25 * cast + np.sin(projection / 46) + 0.4 * np.sin(projection / 14)
    )
    beams += 0.5 * np.exp(-3 * v) * np.sin(projection / 4.8 + np.sin(projection / 8.6))

    shelf = u + depth * 0.029 + 0.027 * np.sin(15 * v + 3 * u)
    shallows = 0.5 - 0.5 * np.tanh((shelf - 0.32) * 14)
    trench = 0.5 + 0.5 * np.tanh((shelf - 0.68) * 14)
    sand = np.sin(0.41 * x + 5.2 * noise(18, 12) + 2.3 * np.sin(0.09 * y))
    ripples = shallows * np.maximum(sand, 0) ** 3 * np.clip(depth + 0.7, 0, 1)
    exposure = (1 - 0.53 * shadow) * (light + 0.09 * depth + beams * 0.15)
    grain = rng.standard_normal((height, width), dtype=np.float32) * 1.35
    rgb = [
        base
        - shade * shadow
        + warm * shallows
        + deep * trench
        + gain * exposure
        + grain
        + 5 * ripples
        for base, shade, gain, warm, deep in (
            (6, 3, 9, 15, 2),
            (47, 21, 51, 22, -19),
            (62, 18, 55, -4, -4),
        )
    ]
    return Image.fromarray(np.uint8(np.clip(np.stack(rgb, axis=-1), 0, 255)))


def _rock(draw, rand, x, y, radius):
    angle = rand.uniform(0, tau)
    vertices = []
    for i in range(12):
        direction = angle + i * tau / 12
        r = radius * rand.uniform(0.81, 1.1)
        vertices.append((r * cos(direction), 0.76 * r * sin(direction)))

    def facet(scale, dx=0, dy=0):
        return [
            (x + a * scale + dx * radius, y + b * scale + dy * radius)
            for a, b in vertices
        ]

    for level in range(10):
        draw.polygon(facet(1.0 + level / 17, 0.2, 0.28), (0, 11, 21, 18))
    draw.polygon(facet(1), (4, 23, 35))
    tone = rand.randint(31, 51)
    draw.polygon(facet(0.96, -0.02, -0.05), (7, tone - 10, tone + 3))
    draw.polygon(facet(0.85, -0.08, -0.13), (11, tone, tone + 10))
    draw.polygon(facet(0.68, -0.13, -0.2), (18, tone + 8, tone + 15))
    draw.line(
        facet(0.83, -0.08, -0.14)[-7:-3], (67, 135, 142, 76), max(1, int(radius * 0.04))
    )
    for _ in range(int(radius * 0.38)):
        dx = x + radius * rand.uniform(-0.52, 0.38)
        dy = y + radius * rand.uniform(-0.46, 0.02)
        draw.circle((dx, dy), radius * rand.uniform(0.014, 0.05), (2, 22, 32, 62))


def _fan(draw, rand, x, y, heading, scale):
    def fork(x, y, theta, level, length):
        end_x, end_y = x + length * cos(theta), y + length * sin(theta)
        draw.line(
            (x, y, end_x, end_y),
            (148 - 16 * level, 98 - 10 * level, 100 - 8 * level),
            level + 1,
        )
        if level == 0:
            draw.circle((end_x, end_y), 1.2, (190, 149, 125))
        else:
            for delta in (-1, 1):
                turn = rand.uniform(0.08, 0.72) * delta
                fork(
                    end_x,
                    end_y,
                    theta + turn,
                    level - 1,
                    length * rand.uniform(0.64, 0.96),
                )

    level = 6 if scale >= 75 else 4 if scale >= 37 else 3
    fork(x, y, heading, level, scale * (0.27 if level == 6 else 0.34))


def _kelp(draw, rand, x, y, heading, scale):
    for _ in range(13):
        theta = heading + rand.uniform(-1.3, 1.3)
        dx, dy = cos(theta), sin(theta)
        length = rand.uniform(0.4, 1) * scale
        width = length * rand.uniform(0.035, 0.12)
        bend = rand.uniform(-0.18, 0.18) * length
        light = rand.randint(0, 45)
        center, left, right = [], [], []
        for i in range(17):
            t = i / 16
            curve = bend * t * sin(pi * t * 1.6)
            a, b = x + dx * length * t - dy * curve, y + dy * length * t + dx * curve
            span = width * sin(pi * t) * (1 + 0.2 * sin(18 * t))
            center.append((a, b))
            left.append((a - dy * span, b + dx * span))
            right.append((a + dy * span, b - dx * span))
        draw.polygon(left + right[::-1], (5, 37 + light, 47 + light // 2))
        draw.polygon(center + right[::-1], (11, 51 + light, 56 + light // 2))
        draw.line(center, (83, 153, 135, 74), 1)


def _colony(draw, rand, x, y, radius):
    colors = rand.choice(
        [
            ((58, 31, 56), (118, 62, 68), (190, 122, 91)),
            ((21, 35, 57), (68, 81, 102), (119, 142, 145)),
            ((39, 43, 42), (105, 85, 60), (191, 157, 91)),
        ]
    )
    for _ in range(13):
        px = x + rand.gauss(0, radius)
        py = y + rand.gauss(0, radius * 0.5)
        r = rand.uniform(0.22, 0.59) * radius
        draw.circle((px, py), r, colors[0])
        draw.circle((px, py - r * 0.35), r * 0.93, colors[1])
        draw.circle((px, py - r * 0.59), r * 0.78, colors[2])
        draw.circle((px, py - r * 0.63), r * 0.51, colors[0])


def _outcrop(draw, rand, x, y, length, angle):
    for i in range(42):
        span = length * rand.gauss(0, 0.46)
        spread = length * rand.gauss(0, 0.17)
        sx = x + span * cos(angle) - spread * sin(angle)
        sy = y + spread * cos(angle) + span * sin(angle)
        radius = rand.uniform(0.07, 0.26) * length
        if i < 29:
            _rock(draw, rand, sx, sy, radius * (0.18 if i < 21 else 1))
            continue
        _rock(draw, rand, sx, sy, radius * 0.65)
        if i < 38:
            _kelp(draw, rand, sx, sy, rand.uniform(-pi, 0), radius * 1.7)
        elif i < 40:
            _fan(draw, rand, sx, sy, rand.uniform(-pi, 0), radius * 2.1)
        else:
            _colony(draw, rand, sx, sy, radius * 0.55)


def _reef(seabed):
    rand = Random(8295)
    reef = seabed.resize((2560, 1440))
    draw = ImageDraw.Draw(reef, "RGBA")
    shoals = [
        (14, 28, 196, 128, 0.7),
        (2540, 20, 298, 145, 2.4),
        (16, 1410, 396, 222, -0.68),
        (2510, 1410, 273, 178, -2.04),
        (0, 530, 39, 130, -0.5),
        (2560, 875, 61, 169, -2.19),
    ]
    for x, y, w, h, direction in shoals:
        for i in range(62):
            angle = rand.uniform(0, tau)
            distance = rand.uniform(0.6, 1.55) if i < 38 else rand.uniform(0.1, 1.05)
            sx = x + w * cos(angle) * distance
            sy = y + h * sin(angle) * distance
            size = (
                rand.uniform(3, 14) if i < 38 else rand.uniform(0.24, 0.76) * min(w, h)
            )
            _rock(draw, rand, sx, sy, size)
        for i in range(14):
            angle = direction + rand.uniform(-1.2, 1.2)
            sx = x + w * cos(angle) * rand.uniform(0.15, 1.1)
            sy = y + h * sin(angle) * rand.uniform(0.15, 1.1)
            scale = rand.uniform(0.25, 0.9) * min(w, h)
            if i in (0, 5):
                _fan(draw, rand, sx, sy, angle, scale * 1.25)
            else:
                _kelp(draw, rand, sx, sy, angle, scale)
    _fan(draw, rand, 246, 1341, -0.75, 181)
    _fan(draw, rand, 2413, 76, 2.4, 125)
    _fan(draw, rand, 97, 88, 0.34, 87)
    for x, y, length, angle in (
        (224, 479, 104, 0.5),
        (357, 563, 60, 0.74),
        (582, 259, 141, -0.75),
        (697, 123, 80, -0.8),
        (537, 1028, 151, -0.46),
        (753, 959, 79, -0.4),
        (1115, 556, 122, 0.82),
        (986, 447, 66, 0.82),
        (1182, 1358, 126, -0.12),
        (1640, 205, 71, -0.31),
        (1619, 955, 102, -1.12),
        (2043, 672, 57, -1.32),
        (2158, 1196, 43, 0.52),
    ):
        _outcrop(draw, rand, x, y, length, angle)
    for _ in range(28):
        x = rand.uniform(0, 260)
        y = rand.choice((25, 1390)) + rand.gauss(0, 50)
        size = rand.uniform(6, 18)
        _rock(draw, rand, x, y, size * 1.5)
        _colony(draw, rand, x, y, size)
    return reef


class _Caustics:
    def __init__(self, size):
        self.ripples = pygame.Surface((321, 181))
        self.overlay = pygame.Surface(size)
        self.window = None

    def _project(self, window):
        left, top, width, height = window
        x = left + width * np.linspace(0, 1, 321, dtype=np.float32)
        y = top + height * np.linspace(0, 1, 181, dtype=np.float32)[:, None]
        warp = np.sin(31 * x + 12 * y) + 0.36 * np.sin(44 * y - 59 * x)
        self.wave_x = 70 * x + warp + 1.1 * np.cos(26 * y - 11 * x)
        self.wave_y = 63 * y + np.sin(24 * x - 13 * y) + 0.55 * np.sin(49 * x + 24 * y)
        self.wave_cross = 0.7 * self.wave_x - 0.9 * self.wave_y
        light = np.exp(-2.6 * (x + 0.3 * y - 0.28) ** 2 - 1.28 * y)
        self.intensity = (1.3 + 7.5 * light) * np.clip(0.65 + 0.31 * warp, 0, 1)
        self.window = window

    def draw(self, surface, seconds, window):
        if self.window != window:
            self._project(window)
        lines = np.sin(self.wave_x + 0.12 * seconds) + np.sin(
            self.wave_y - 0.15 * seconds
        )
        lines += np.sin(self.wave_cross - 0.09 * seconds)
        glow = np.exp(-9 * lines**2) + 0.23 * np.exp(-(lines**2))
        color = (glow * self.intensity + 0.5).astype(np.uint32) * 0x010202
        pygame.surfarray.blit_array(self.ripples, color.T)
        pygame.transform.smoothscale(
            self.ripples, self.overlay.get_size(), self.overlay
        )
        surface.blit(self.overlay, (0, 0), special_flags=pygame.BLEND_RGB_ADD)


@lru_cache(maxsize=128)
def _mote(radius, opacity):
    sprite = pygame.Surface((radius * 2 + 1,) * 2, pygame.SRCALPHA)
    for r in range(radius, 0, -1):
        alpha = int(opacity * (1 - (r - 1) / radius))
        pygame.draw.circle(sprite, (149, 222, 209, alpha), (radius, radius), r)
    return sprite


def _projection(origin, extent, source, target):
    """Cover subpixel camera bounds and account for smoothscale's final sample."""
    start = int(origin * source)
    stop = min(source, ceil((origin + extent) * source))
    ratio = target / (extent * source)
    samples = stop - start
    if round(samples * ratio) > samples + 1:
        if stop == source:
            start = max(0, start - 1)
        else:
            stop += 1
    offset = round((origin * source - start) * ratio)
    return start, stop - start, max(target + offset, round(samples * ratio)), offset


@lru_cache(maxsize=1)
def _atlas():
    image = _reef(_seabed(np.random.default_rng(108)))
    return pygame.image.frombytes(image.tobytes(), image.size, "RGB").convert(32)


class Water:
    def __init__(self, size: tuple[int, int]):
        self.atlas = _atlas()
        self.background = pygame.Surface(size)
        self.window = None
        self.caustics = _Caustics(size)
        rand = Random(310)
        self.silt = []
        for _ in range(388):
            radius = rand.choice((1, 1, 1, 1.7, 2.5, 4))
            opacity = round(rand.choice((32, 54, 72, 96)) / radius)
            self.silt.append(
                (radius, opacity, rand.random(), rand.random(), rand.uniform(0.6, 2.5))
            )

    def _project(self, window):
        left, top, width, height = window
        x, w, sx, dx = _projection(
            left, width, self.atlas.get_width(), self.background.get_width()
        )
        y, h, sy, dy = _projection(
            top, height, self.atlas.get_height(), self.background.get_height()
        )
        crop = self.atlas.subsurface((x, y, w, h))
        scaled = pygame.transform.smoothscale(crop, (sx, sy))
        self.background.blit(scaled, (-dx, -dy))
        self.window = window

    def draw(self, surface: pygame.Surface, seconds: float, *, window=None):
        """Draw a normalized (left, top, width, height) view of the world."""
        window = (0, 0, 1, 1) if window is None else tuple(window)
        if self.window != window:
            self._project(window)
        surface.blit(self.background, (0, 0))
        self.caustics.draw(surface, seconds, window)
        left, top, width, height = window
        sx = self.background.get_width() / width
        sy = self.background.get_height() / height
        for radius, opacity, u, v, speed in self.silt:
            x = (
                u + 0.002 * speed * seconds + 0.006 * sin(v * tau + seconds * 0.39)
            ) % 1
            y = (
                v - 0.003 * speed * seconds + 0.007 * sin(u * tau + seconds * 0.51)
            ) % 1
            if (
                left - 0.005 < x < left + width + 0.005
                and top - 0.005 < y < top + height + 0.005
            ):
                r = max(1, round(radius * sx / 1536))
                pos = round((x - left) * sx) - r, round((y - top) * sy) - r
                surface.blit(_mote(r, opacity), pos)
