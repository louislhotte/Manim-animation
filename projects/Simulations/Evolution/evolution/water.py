from math import cos, pi, sin, tau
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

    exposure = (1 - 0.57 * shadow) * (light + 0.068 * depth + beams * 0.15)
    grain = rng.standard_normal((height, width), dtype=np.float32) * 1.25
    rgb = [
        base - shade * shadow + gain * exposure + grain
        for base, shade, gain in ((7, 3, 10), (40, 14, 58), (55, 19, 57))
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

    fork(x, y, heading, 6, scale * 0.27)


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
    return reef


class _Caustics:
    def __init__(self, size, rng):
        self.ripples = pygame.Surface((320, 180))
        self.overlay = pygame.Surface(size)

        def warp(columns, rows):
            samples = rng.standard_normal((rows, columns), dtype=np.float32)
            return np.asarray(Image.fromarray(samples).resize(self.ripples.get_size()))

        y, x = np.mgrid[:180, :320].astype(np.float32)
        self.wave_x = x / 6.5 + warp(11, 6) + 0.19 * warp(27, 16)
        self.wave_y = y / 4.5 + warp(12, 7) + 0.22 * warp(32, 18)
        self.wave_cross = 0.7 * self.wave_x - 0.9 * self.wave_y
        light = np.exp(-3.3 * (x / 320 + y / 600 - 0.45) ** 2 - y / 110)
        self.intensity = (1.4 + 8 * light) * np.clip(0.52 + 0.45 * warp(14, 9), 0, 1)

    def draw(self, surface, seconds):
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


class Water:
    def __init__(self, size: tuple[int, int]):
        rng = np.random.default_rng(108)
        image = _reef(_seabed(rng)).resize(size, Image.Resampling.LANCZOS)
        self.background = pygame.image.frombytes(image.tobytes(), size, "RGB")
        self.caustics = _Caustics(size, rng)
        self.silt = []
        rand = Random(310)
        for _ in range(225):
            radius = rand.choice((1, 1, 1, 1.7, 2.5, 4))
            extent = max(1, round(radius * size[0] / 1280))
            sprite = pygame.Surface((extent * 2 + 1,) * 2, pygame.SRCALPHA)
            opacity = rand.randint(32, 108) / radius
            for r in range(extent, 0, -1):
                alpha = int(opacity * (1 - (r - 1) / extent))
                pygame.draw.circle(sprite, (149, 222, 209, alpha), (extent, extent), r)
            self.silt.append(
                (sprite, rand.random(), rand.random(), rand.uniform(0.6, 2.5))
            )

    def draw(self, surface: pygame.Surface, seconds: float):
        width, height = self.background.get_size()
        surface.blit(self.background, (0, 0))
        self.caustics.draw(surface, seconds)
        for sprite, u, v, speed in self.silt:
            x = width * (
                (u + 0.002 * speed * seconds + 0.006 * sin(v * tau + seconds * 0.39))
                % 1
            )
            y = height * (
                (v - 0.003 * speed * seconds + 0.007 * sin(u * tau + seconds * 0.51))
                % 1
            )
            surface.blit(sprite, (round(x), round(y)))
