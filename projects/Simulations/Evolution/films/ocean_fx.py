from functools import lru_cache
from math import cos, exp, pi, sin, tau
from random import Random

import numpy as np
import pygame


@lru_cache(maxsize=96)
def _glow(radius, warm=False):
    axis = np.linspace(-1, 1, 2 * radius + 1, dtype=np.float32)
    distance = axis[None, :] ** 2 + axis[:, None] ** 2
    rgba = np.empty((*distance.shape, 4), dtype=np.uint8)
    rgba[:, :, :3] = (255, 227, 169) if warm else (180, 246, 255)
    rgba[:, :, 3] = 255 * np.exp(-5.4 * distance)
    return pygame.image.frombytes(rgba.tobytes(), distance.shape, "RGBA")


@lru_cache(maxsize=24)
def _bubble(radius):
    length = 6 * radius + 6
    sprite = pygame.Surface((length, length), pygame.SRCALPHA)
    center = length // 2, length // 2
    r = 3 * radius
    pygame.draw.circle(sprite, (17, 91, 124, 42), center, r)
    pygame.draw.circle(sprite, (132, 227, 246, 132), center, r, 2)
    bounds = pygame.Rect(5, 5, 2 * r - 4, 2 * r - 4)
    pygame.draw.arc(sprite, (220, 255, 255, 242), bounds, 0.44, 1.77, 3)
    pygame.draw.arc(sprite, (106, 207, 220, 176), bounds, 3.36, 4.65, 2)
    pygame.draw.circle(sprite, (255, 255, 245), (r + 4, 7), max(1, r // 7))
    return pygame.transform.smoothscale(sprite, (length // 3,) * 2)


def _stamp(surface, sprite, x, y, opacity):
    sprite.set_alpha(max(0, min(255, round(opacity))))
    surface.blit(sprite, sprite.get_rect(center=(round(x), round(y))))


class OceanFX:
    """Time-driven scattering, drifting silt, rising air and short strike wakes."""

    def __init__(self, size: tuple[int, int], seed=17):
        self.width, self.height = size
        self.scale = self.width / 1920
        self.light = pygame.Surface((384, 216))
        self.scatter = pygame.Surface(size)
        v, u = np.mgrid[:216, :384].astype(np.float32)
        u /= 383
        v /= 215
        self.projection = (u + 0.52 * v) / (1 + 0.25 * v)
        self.attenuation = np.exp(-2.2 * v)
        edge = np.clip(((u - 0.5) * 1.65) ** 2 + ((v - 0.44) * 1.47) ** 2, 0, 1.4)
        mask = pygame.Surface(self.light.get_size(), pygame.SRCALPHA)
        mask.fill((1, 12, 31))
        pygame.surfarray.pixels_alpha(mask)[:] = (63 * edge.T**1.5).astype(np.uint8)
        self.vignette = pygame.transform.smoothscale(mask, size)

        rng = Random(seed)
        self.dust = [
            (rng.random(), rng.random(), rng.random(), rng.random() * tau)
            for _ in range(236)
        ]
        self.air = [
            (
                source + rng.gauss(0, 0.009),
                rng.random(),
                rng.uniform(0.35, 1),
                rng.random() * tau,
            )
            for source in (0.15, 0.8, 0.96)
            for _ in range(10)
        ]

    def _sun(self, surface, t, pan, intensity):
        u = self.projection + 0.024 * sin(0.23 * t) + 0.042 * pan
        u = u + 0.008 * np.sin(15 * u + 0.64 * t)
        broad = np.exp(-26 * (u - 0.69) ** 2)
        bands = np.sin(u * 49 + 0.54 * t) + 0.63 * np.sin(u * 82 - t * 0.72)
        ripples = np.sin(u * 151 - t * 0.72) + np.cos(u * 390 + 1.2 * t)
        shafts = np.maximum(0, 0.77 + bands + 0.34 * ripples)
        haze = (2.4 + (8 + 5.2 * shafts) * broad + 1.5 * shafts) * self.attenuation
        strength = np.minimum(haze * intensity, 43).astype(np.uint32)
        pygame.surfarray.blit_array(self.light, strength.T * 0x020303)
        pygame.transform.smoothscale(self.light, surface.get_size(), self.scatter)
        surface.blit(self.scatter, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    def draw(self, surface, t_seconds, *, camera=None, intensity=1.0):
        if intensity <= 0:
            return
        t = t_seconds
        x, y, w, h = camera.window if camera is not None else (0, 0, 1, 1)
        pan = (x + 0.5 * w - 0.5) / w**0.62
        tilt = (y + 0.5 * h - 0.5) / h**0.62
        self._sun(surface, t, pan, intensity)
        for u, v, depth, phase in self.dust:
            layer = 0.16 + 0.85 * depth
            drift = t * 0.013 + 0.008 * sin(phase + t * 0.87)
            rise = t * 0.024 + 0.015 * cos(phase + t * 0.52)
            px = self.width * ((u + (drift - pan) * layer) % 1.08 - 0.04)
            py = self.height * ((v - (rise + tilt) * layer) % 1.08 - 0.04)
            flash = (0.5 + 0.5 * sin(phase + t * 1.73)) ** 4
            radius = round((3 + 27 * depth**8) * self.scale)
            opacity = intensity * (1 - 0.84 * depth) * (62 + 152 * flash)
            _stamp(surface, _glow(max(2, radius)), px, py, opacity)
        for u, v, depth, phase in self.air:
            rise = 0.067 + 0.056 * depth
            px = u - 0.63 * pan + 0.009 * cos(phase + t * 1.81) + 0.014 * sin(t * 0.72)
            py = (v - 0.63 * tilt - rise * t) % 1.12 - 0.06
            size = max(2, round(self.scale * (1.3 + 6 * depth**3) * (1.1 - py * 0.32)))
            opacity = intensity * (110 + 72 * sin(t * 1.4 + phase))
            _stamp(
                surface,
                _bubble(size),
                (px % 1.08 - 0.04) * self.width,
                py * self.height,
                opacity,
            )
        self.vignette.set_alpha(min(255, round(255 * intensity)))
        surface.blit(self.vignette, (0, 0))

    def burst(self, surface, center, radius, age, *, seed=1):
        """Draw a drag-limited strike at a pixel center with radius in pixels."""
        if age < 0 or age >= 1.1 or radius <= 0:
            return
        rng = Random(seed)
        cx, cy = center
        spread = 1 - exp(-5.6 * age)
        fade = (1 - age / 1.1) ** 1.5
        scale = radius / 180
        flash = max(0, 1 - age * 3.5) ** 2
        if flash > 0:
            _stamp(
                surface, _glow(max(2, round(0.61 * radius)), True), cx, cy, 155 * flash
            )
        for i in range(7):
            angle = i * tau / 7 + rng.uniform(-0.3, 0.3) + age * 0.27
            arc = rng.uniform(0.27, 0.84)
            ring = (0.12 + spread) * radius * rng.uniform(0.45, 0.86)
            for k in range(28):
                f = k / 27
                a = angle + f * arc
                distance = ring * (1 + 0.045 * sin(10 * a - 5 * age) - f * 0.22 * age)
                px = cx + distance * cos(a)
                py = cy + distance * 0.78 * sin(a) - 0.24 * age * radius
                r = max(2, round((4 + 8 * f) * scale))
                _stamp(surface, _glow(r), px, py, 34 * fade * sin(pi * f))
        for i in range(76):
            start = rng.uniform(0, tau)
            distance = radius * rng.uniform(0.41, 1.13) * (0.07 + 0.93 * spread)
            whirl = rng.uniform(-0.74, 0.74)
            theta = start + whirl * age
            lift = rng.uniform(0.12, 0.62) * radius * age**1.5
            px = cx + distance * cos(theta)
            py = cy + distance * 0.82 * sin(theta) - lift
            strength = fade * rng.uniform(115, 245)
            r = max(2, round(scale * rng.uniform(2, 7)))
            if i % 4 == 0:
                _stamp(surface, _bubble(r), px, py, strength)
            else:
                tail = distance * (0.37 * (1 - spread) + 0.034)
                steps = max(3, min(18, round(tail * 2 / r)))
                for k in range(steps, -1, -1):
                    f = k / steps
                    trail = theta - whirl * f * 0.046
                    x = cx + (distance - tail * f) * cos(trail)
                    y = cy + (distance - tail * f) * 0.82 * sin(trail) - lift
                    _stamp(surface, _glow(r, i % 3 == 0), x, y, strength * (1 - f))
