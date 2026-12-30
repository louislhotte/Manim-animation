"""A moving kelp canopy for the close-up in the shallows."""

from math import cos, pi, sin, tau
from random import Random

import pygame

from . import SIZE


def _xy(p):
    return p.real, p.imag


def _tint(rgb, f):
    return tuple(min(255, int(c * f)) for c in rgb)


def _blade(surface, start, span, breadth, phase, t, light, *, silhouette=None):
    end = start + span
    if (
        max(start.imag, end.imag) < -breadth * 3
        or min(start.imag, end.imag) > surface.get_height() + breadth * 3
        or max(start.real, end.real) < -breadth * 3
        or min(start.real, end.real) > surface.get_width() + breadth * 3
    ):
        return
    normal = complex(span.imag, -span.real) / abs(span)
    if span.real < 0:
        normal = -normal
    rim, rib, back = [], [], []
    count = 9 if silhouette else 24
    wave = 1.65 * t + phase
    for i in range(count + 1):
        u = i / count
        taper = max(0, sin(pi * u)) ** 0.72
        fold = sin(6.7 * u + wave)
        ruffle = cos(24 * u - 1.2 * t + phase)
        broad = breadth * taper * (0.93 + 0.16 * ruffle)
        curve = breadth * (1.18 * sin(phase) * taper + 0.83 * u * fold)
        axis = start + u * span + normal * curve
        if not silhouette:
            rib.append(_xy(axis))
        rim.append(_xy(axis + normal * broad * (0.75 + 0.48 * fold)))
        back.append(_xy(axis - normal * broad * (0.93 - 0.38 * fold)))
    if silhouette:
        pygame.draw.polygon(surface, silhouette, rim + back[::-1])
        return
    light *= 1 + 0.16 * sin(phase + 2.8 * t)
    lit = _tint((38, 170, 123), light)
    shade = _tint((8, 92, 92), light)
    gold = _tint((212, 232, 121), light)
    vein = _tint((117, 184, 125), light)
    pygame.draw.polygon(surface, (*shade, 236), rim + back[::-1])
    pygame.draw.polygon(surface, (*lit, 224), rim + rib[::-1])
    seam = [
        (x * 0.75 + u * 0.25, y * 0.75 + v * 0.25)
        for (x, y), (u, v) in zip(rim, rib, strict=True)
    ]
    pearl = _tint((168, 219, 118), light)
    pygame.draw.polygon(surface, (*pearl, 179), rim + seam[::-1])
    pygame.draw.aalines(surface, shade, False, back)
    pygame.draw.aalines(surface, vein, False, rib)
    pygame.draw.aalines(surface, gold, False, rim)
    if breadth > 13:
        filaments = _tint((19, 119, 105), light)
        for i in range(3, count - 4, 3):
            pygame.draw.aaline(surface, filaments, rib[i], back[i + 3])
        pygame.draw.aalines(surface, _tint((91, 187, 120), light), False, seam[3:17])
        glint = min(count - 3, 5 + round(7 * (1 + sin(phase + 2.4 * t))))
        pygame.draw.aalines(
            surface, _tint((232, 247, 169), light), False, rim[glint - 2 : glint + 2]
        )
        if cos(phase) > 0.13:
            for i in (5, 9, 10, 16, 18):
                pygame.draw.circle(surface, gold, seam[i], 1 if i != 9 else 2)


def _stipe(
    surface, rng, side, base, lean, height, bottom, t, light, count, *, shadow=None
):
    phase = rng.random() * tau
    swell = height * 0.056

    def axis(u):
        x = (
            base
            + lean * u
            + swell * (sin(7.1 * u - t * 1.27 + phase) + 0.32 * cos(13 * u - t * 1.65))
        )
        return complex(x if side == 1 else surface.get_width() - x, bottom - u * height)

    stem = [_xy(axis(i / 48)) for i in range(49)]
    thick = max(1, round(height / 158))
    pygame.draw.lines(surface, shadow or _tint((21, 94, 77), light), False, stem, thick)
    if not shadow:
        pygame.draw.aalines(surface, _tint((123, 161, 96), light), False, stem)
    if not shadow and bottom > height:
        tip = complex(side * 0.049, -0.128) * height
        _blade(surface, axis(1), tip, 0.016 * height, phase, t, light)
        _blade(
            surface, axis(0.984), -tip.conjugate(), 0.011 * height, phase + 1, t, light
        )
    for i in range(count):
        u = 0.06 + 0.92 * (i + rng.uniform(-0.15, 0.15)) / count
        root = axis(u)
        direction = side if i % 2 == 0 else -side
        length = rng.uniform(0.13, 0.225) * height * (1 - 0.41 * u**4)
        width = rng.uniform(0.071, 0.139) * length
        phi = phase + 1.22 * i
        angle = rng.uniform(0.28, 1.14) + 0.16 * sin(1.63 * t - 4.3 * u + phi)
        span = length * complex(direction * cos(angle), -sin(angle))
        glow = (
            light * rng.uniform(0.62, 1.04) * (1 + 0.11 * sin(phase + 2.4 * t - u * 12))
        )
        _blade(surface, root, span, width, phi, t, glow, silhouette=shadow)
        if not shadow:
            pod = root + 0.029 * span
            r = max(2, round(0.023 * length))
            pygame.draw.circle(surface, _tint((135, 143, 70), glow), _xy(pod), r)
            pygame.draw.aacircle(surface, _tint((252, 216, 112), glow), _xy(pod), r, 1)
            pygame.draw.circle(
                surface,
                _tint((255, 253, 157), glow),
                _xy(pod - r * 0.4j),
                max(1, r // 3),
            )


def _canopy(frame, side, t, push):
    drift = 17 * sin(t * 0.91 + side)
    rng = Random(523 + side)
    top = -264 + 250 * push + 27 * side + drift

    def anchor(u):
        x = 25 + (532 + 127 * push) * u
        return complex(x if side == 1 else 1920 - x, top + 92 * sin(4.35 * u))

    stem = [_xy(anchor(i / 28)) for i in range(29)]
    pygame.draw.lines(frame, (19, 87, 76), False, stem, 6)
    for i in range(13):
        u = (i + 1) / 14
        length = rng.uniform(86, 204)
        tilt = 0.61 + 0.35 * sin(t * 1.47 + 4.5 * u + side)
        span = length * complex(side * cos(tilt), sin(tilt))
        if i % 3 == 0:
            span = span.conjugate()
        _blade(
            frame, anchor(u), span, 0.088 * length, 2.79 * i, t, rng.uniform(0.45, 0.82)
        )


class Kelp:
    def __init__(self):
        self.depth = pygame.Surface((640, 360), pygame.SRCALPHA)
        self.blur = pygame.Surface(self.depth.get_size(), pygame.SRCALPHA)
        self.screen = pygame.Surface(SIZE, pygame.SRCALPHA)

    def _soft(self, frame, t, push, near):
        rng = Random(21 if near else 63)
        layer = self.depth
        layer.fill((0, 0, 0, 0))
        for side in (-1, 1):
            if near:
                for i in range(8):
                    tilt = 0.27 + 0.22 * i
                    height = rng.uniform(136, 263)
                    base = -88 + 108 * push + 20 * sin(t * 0.85 + side)
                    anchor = complex(base if side == 1 else 640 - base, 419)
                    span = complex(side * cos(tilt), -sin(tilt)) * height
                    _blade(
                        layer,
                        anchor,
                        span,
                        height * 0.07,
                        i * 1.83,
                        t,
                        1,
                        silhouette=(1, 17 + i * 2, 33 + i * 2, 243),
                    )
                _stipe(
                    layer,
                    rng,
                    side,
                    -78 + 91 * push,
                    18,
                    492,
                    412,
                    t,
                    1,
                    16,
                    shadow=(2, 16, 35, 245),
                )
            else:
                for i in range(3):
                    x = -87 + i * 49 + 80 * push
                    _stipe(
                        layer,
                        rng,
                        side,
                        x,
                        13,
                        436,
                        421,
                        t,
                        1,
                        21,
                        shadow=(7, 65 + 9 * i, 65 + 6 * i, 151 - 18 * i),
                    )
        pygame.transform.box_blur(layer, 4 if near else 1, dest_surface=self.blur)
        pygame.transform.smoothscale(self.blur, SIZE, self.screen)
        frame.blit(self.screen, (0, 0))

    def draw(self, frame: pygame.Surface, t: float):
        u = min(1, max(0, t / 4.22))
        push = u * u * (3 - 2 * u)
        self._soft(frame, t, push, False)
        rng = Random(511)
        leaves = self.screen
        leaves.fill((0, 0, 0, 0))
        for side in (-1, 1):
            _stipe(
                leaves,
                rng,
                side,
                -58 + 117 * push,
                75,
                1420,
                1220 - 106 * push,
                t,
                0.52,
                21,
            )
            _canopy(leaves, side, t, push)
            _stipe(
                leaves,
                rng,
                side,
                46 + 247 * push,
                62 * side,
                1360,
                1290 - 139 * push,
                t,
                0.92,
                17,
            )
            _stipe(
                leaves,
                rng,
                side,
                148 + 328 * push,
                42,
                692,
                1270 - 142 * push,
                t,
                0.89,
                14,
            )
            p = 150 + 120 * push
            root = complex(p if side == 1 else 1920 - p, 1240 - 93 * push)
            _blade(
                leaves,
                root,
                complex(side * (426 + 238 * push), -140 - 40 * push),
                51,
                side * 1.72,
                t,
                0.61,
            )
            for i in range(6):
                d = 48 + 128 * push
                anchor = complex(d if side == 1 else 1920 - d, 1215 - 70 * push)
                reach = rng.uniform(390, 540) + push * 118
                tilt = 0.39 + 0.247 * i + 0.081 * sin(1.29 * t + side)
                span = reach * complex(side * cos(tilt), -sin(tilt))
                _blade(
                    leaves,
                    anchor,
                    span,
                    reach * rng.uniform(0.051, 0.087),
                    i + side,
                    t,
                    rng.uniform(0.31, 0.79),
                )
        frame.blit(leaves, (0, 0))
        self._soft(frame, t, push, True)
