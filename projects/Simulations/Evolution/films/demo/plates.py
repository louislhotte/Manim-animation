"""Hand-coloured naturalist plates for the five reef species."""

from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from evolution.constants import NAMES
from PIL import Image, ImageDraw, ImageFont

SIZE = (3200, 1800)
PAPER = (245, 235, 208)
INK = (38, 31, 24)
CHALK = (255, 247, 218)
SCALE = 2
EYES = ((2665, 687), (515, 708), (2697, 792), (2450, 632), (552, 707))

_WASHES = (
    (
        "#173f40",
        "#327169",
        "#5f9782",
        "#96b697",
        "#c9cca2",
        "#e4d7ac",
        "#efe4c1",
        "#c5af89",
    ),
    (
        "#612e29",
        "#893d2c",
        "#ae5031",
        "#c87548",
        "#d6a373",
        "#e8cca2",
        "#f2deba",
        "#cbb695",
    ),
    (
        "#142e3c",
        "#26465c",
        "#355f7a",
        "#59859b",
        "#89adba",
        "#b9c9bf",
        "#eee0c0",
        "#c1ad8c",
    ),
    (
        "#352d47",
        "#5b4769",
        "#776185",
        "#987f9b",
        "#b499ae",
        "#cbb4b6",
        "#eddcc7",
        "#bc967b",
    ),
    (
        "#8b4621",
        "#b46726",
        "#d28724",
        "#df9c38",
        "#e6b24c",
        "#e9c678",
        "#f1d89c",
        "#d39b55",
    ),
)


def _rgb(value):
    return tuple(bytes.fromhex(value[1:]))


def _mix(a, b, t):
    t = min(1, max(0, t))
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


def _curve(*controls, steps=40):
    vertices = np.asarray(controls, dtype=np.float64)
    t = np.linspace(0, 1, steps + 1)[:, None]
    basis = np.hstack(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t**2 * (1 - t), t**3))
    return np.vstack(
        [basis @ vertices[i : i + 4] for i in range(0, len(vertices) - 1, 3)]
    )


def _offset(path, x, y):
    return np.asarray(path) + (x, y)


class _Press:
    def __init__(self, kind):
        self.kind = kind
        self.rng = Random(1700 + kind)
        self.wash = [_rgb(v) for v in _WASHES[kind]]
        self.sheet = Image.new("RGB", tuple(n * SCALE for n in SIZE), PAPER)
        self.pen = ImageDraw.Draw(self.sheet, "RGBA")

    def line(self, path, ink=INK, width=1, opacity=255):
        self.pen.line(
            [(x * SCALE, y * SCALE) for x, y in path],
            (*ink, opacity),
            max(1, round(width * SCALE)),
        )

    def shape(self, path, ink, opacity=255):
        self.pen.polygon([(x * SCALE, y * SCALE) for x, y in path], (*ink, opacity))

    def dot(self, x, y, r, ink=INK, opacity=255, ratio=1):
        self.pen.ellipse(
            (
                (x - r) * SCALE,
                (y - r * ratio) * SCALE,
                (x + r) * SCALE,
                (y + r * ratio) * SCALE,
            ),
            (*ink, opacity),
        )

    def groove(self, path, width=4):
        self.line(_offset(path, 3, 4), CHALK, width + 1, 174)
        self.line(path, INK, width, 212)
        self.line(_offset(path, -5, -5), INK, 1, 157)

    def hatch(self, path, normal, count, depth, ink=INK):
        line = np.asarray(path)
        a, b = normal
        for i in range(count):
            u = (i + self.rng.random()) / count
            x, y = line[round(u * (len(line) - 1))]
            d = depth * (0.08 + sin(pi * u) ** 0.7) * self.rng.uniform(0.25, 1.08)
            self.line(
                [
                    (x, y),
                    (x + a * d * 0.5 + b * 2, y + b * d * 0.5 - a * 2),
                    (x + a * d, y + b * d),
                ],
                ink,
                self.rng.uniform(0.65, 1.6),
                self.rng.randint(80, 181),
            )

    def vignette(self, x, y, rx, ry, ink, opacity):
        for i in range(20, 0, -1):
            self.dot(x, y, rx * i / 20, ink, round(opacity / 20), ry / rx)


class _Profile:
    def __init__(self, upper, lower):
        self.upper = _curve(*upper, steps=136)
        self.lower = _curve(*lower, steps=136)
        self.start = int(upper[0][0])
        self.end = int(upper[-1][0])
        self.x = np.arange(self.start, self.end + 1)
        self.top = np.interp(self.x, *self.upper.T)
        self.height = np.interp(self.x, *self.lower.T) - self.top

    def point(self, x, t):
        i = min(len(self.x) - 1, max(0, round(x - self.start)))
        return x, self.top[i] + t * self.height[i]

    def contour(self, t, start=0, end=1):
        cut = slice(round(len(self.x) * start), round(len(self.x) * end), 4)
        return np.column_stack((self.x[cut], (self.top + self.height * t)[cut]))


def _pigment(p, profile, y0, y1):
    x = profile.x[None, :].astype(np.float32)
    y = np.arange(y0, y1, dtype=np.float32)[:, None]
    v = (y - profile.top[None, :].astype(np.float32)) / np.maximum(
        1, profile.height[None, :].astype(np.float32)
    )
    depth = np.clip(v, 0, 1)
    tone = (
        depth
        + 0.018 * np.cos(0.013 * x + depth * 10)
        + 0.014 * np.cos(0.007 * y + 0.001 * x)
    )
    tone += 0.055 * np.exp(-(((depth - 0.51) / 0.029) ** 2))
    if p.kind != 3:
        eye_x, eye_y = EYES[p.kind]
        if p.kind in (1, 4):
            eye_x = SIZE[0] - eye_x
        orbit = ((x - eye_x) / 264) ** 2 + ((y - eye_y) / 181) ** 2
        tone += 0.13 * np.exp(-1.5 * orbit)
        tone -= 0.08 * np.exp(
            -(((x - eye_x + 444) / 135) ** 2) - ((depth - 0.47) / 0.41) ** 2
        )
    if p.kind == 3:
        tone = (
            0.06
            + 0.44 * (np.abs(2 * depth - 1) ** 0.7)
            + 0.13 * np.cos(0.014 * x + np.abs(depth - 0.5) * 8)
        )
    if p.kind in (0, 4):
        bands = np.zeros_like(v)
        rim = np.zeros_like(v)
        if p.kind == 0:
            bars = [(1110, 49, 100), (1420, 75, 180), (1790, 104, 197), (2170, 82, 103)]
        else:
            bars = [(1330, 78, 110), (1740, 120, 255), (2270, 103, 183)]
        for center, width, bow in bars:
            delta = np.abs(x - center + bow * np.sin(3.24 * depth))
            extent = width * (1.12 - 0.19 * depth + 0.09 * np.cos(14 * depth))
            bands = np.maximum(bands, np.clip((extent - delta) / 12, 0, 1))
            rim = np.maximum(rim, np.clip((extent + 51 - delta) / 15, 0, 1))
        if p.kind == 0:
            bands *= np.clip((0.78 - depth) / 0.24, 0, 1)
            rim *= 0.18
        dark = (16, 57, 54) if p.kind == 0 else (86, 40, 25)
    field = np.empty((*v.shape, 3), dtype=np.uint8)
    for channel, stops in enumerate(zip(*p.wash, strict=True)):
        pigment = np.interp(tone, [0, 0.09, 0.22, 0.35, 0.51, 0.68, 0.88, 1], stops)
        if p.kind in (0, 4):
            pigment += (CHALK[channel] - pigment) * 0.84 * rim
            pigment += (
                (dark[channel] - pigment) * (0.77 if p.kind == 0 else 0.9) * bands
            )
        field[:, :, channel] = pigment
    blend = np.clip((x - profile.start) / 116 + 0.28 * np.abs(v - 0.5), 0, 1)
    if p.kind == 3:
        blend = np.clip((x - profile.start) / 60, 0, 1)
    mask = Image.fromarray((((v >= 0) & (v <= 1)) * blend * 255).astype(np.uint8))
    return Image.fromarray(field), mask


def _tint(p, profile):
    top = int(profile.top.min()) - 1
    bottom = int(np.max(profile.top + profile.height)) + 2
    field = Image.new("RGB", (len(profile.x), bottom - top))
    opacity = Image.new("L", field.size)
    for y in range(top, bottom, 144):
        pigment, mask = _pigment(p, profile, y, min(y + 144, bottom))
        field.paste(pigment, (0, y - top))
        opacity.paste(mask, (0, y - top))
    dims = (field.width * SCALE, field.height * SCALE)
    p.sheet.paste(
        field.resize(dims), (profile.start * SCALE, top * SCALE), opacity.resize(dims)
    )


def _engrave(p, b):
    rng = p.rng
    for side in (-1, 1):
        edge = b.upper if side < 0 else b.lower
        p.line(edge, INK, 3.8, 235)
        for i in range(1, 13):
            t = i * 0.008
            line = b.contour(t if side < 0 else 1 - t)
            p.line(line, INK, 1.25, round(138 * (1 - i / 15)))
        for x in np.arange(b.start + 18, b.end - 40, 4.7):
            x += rng.uniform(-1, 1)
            amount = rng.uniform(0.026, 0.174)
            travel = min(x - b.start, amount * 410)
            stroke = []
            for j in range(5):
                f = j / 4
                t = 0.007 + amount * f
                stroke.append(
                    b.point(
                        x - travel * (f * 0.58 + 0.42 * f * f), t if side < 0 else 1 - t
                    )
                )
            p.line(stroke, INK, rng.uniform(0.6, 1.55), rng.randint(65, 171))
    for _ in range(42):
        t = rng.uniform(0.035, 0.955)
        start = rng.uniform(0.015, 0.84)
        p.line(
            b.contour(t, start, min(0.93, start + rng.uniform(0.06, 0.24))),
            INK,
            0.8,
            rng.randint(25, 58),
        )
    for _ in range(17400):
        x = rng.uniform(b.start + 5, b.end - 7)
        t = rng.uniform(0.015, 0.985)
        x, y = b.point(x, t)
        p.dot(
            x,
            y,
            rng.uniform(0.32, 1.43),
            INK if rng.random() < 0.78 else CHALK,
            rng.randint(33, 130),
        )


def _scales(p, b, limit, rows, step):
    rng = p.rng

    def node(column, row):
        t = min(
            0.993,
            max(0.007, (row + 1 + 0.21 * sin(column * 0.27 + row * 0.12)) / (rows + 1)),
        )
        x = (
            b.start
            + 24
            + (column + 0.04 * sin(column * 1.74 + row * 0.6)) * step
            + 67 * sin(t * pi)
        )
        return b.point(x, t)

    for row in range(rows):
        for j in range(1 + round((limit - b.start) / step)):
            column = j + (row % 2) * 0.5
            x, y = node(column, row)
            if x > limit + 160 * (row / rows - 0.46) ** 2:
                break
            rx = step * 0.48
            upper = node(column + 0.5, row - 1)
            lower = node(column + 0.5, row + 1)
            control_x = (8 * x - upper[0] - lower[0]) / 6
            control_y = (8 * y - upper[1] - lower[1]) / 6
            ry = (lower[1] - upper[1]) * 0.34
            curve = _curve(
                upper,
                (control_x, control_y - ry),
                (control_x, control_y + ry),
                lower,
                steps=14,
            )
            p.line(_offset(curve, 1.7, -1), CHALK, 2.1, rng.randint(86, 176))
            p.line(curve, INK, 1.45, rng.randint(128, 197))
            p.line(_offset(curve[2:-2], 5, 0), INK, 0.7, 101)
            for i in range(2, 13):
                sx, sy = curve[i]
                length = rng.uniform(0.25, 0.68)
                p.line(
                    [
                        (sx, sy),
                        (sx + (x + 0.4 * rx - sx) * length, sy + (y - sy) * length),
                    ],
                    INK,
                    0.85,
                    rng.randint(62, 150),
                )
            for _ in range(5):
                p.dot(
                    x + rx * rng.uniform(0.28, 0.91),
                    y + ry * rng.uniform(-0.57, 0.57),
                    rng.uniform(0.4, 0.96),
                    INK,
                    115,
                )
    line = b.contour(0.488, 0, 0.74)
    p.line(line, CHALK, 6, 181)
    p.line(_offset(line, 0, 4), INK, 1.7, 197)
    for x, y in line[::4]:
        p.dot(x, y, 2.2, INK, 202)


def _fin(p, base, edge, bend, rays, *, clear=False):
    front, back = np.asarray(base, dtype=float)
    rim = _curve(*edge, steps=100)
    steps = rays * 8
    t = np.linspace(0, 1, steps + 1)[:, None]
    endpoints = rim[np.rint(t[:, 0] * (len(rim) - 1)).astype(int)]
    roots = front + (back - front) * t
    u = np.linspace(0, 1, 54)[None, :, None]
    curve = np.broadcast_to(bend, (2, 2))
    tangents = curve[0] * (1 - t) + curve[1] * t
    grid = (
        roots[:, None, :] * (1 - u)
        + endpoints[:, None, :] * u
        + 4 * u * (1 - u) * tangents[:, None, :]
    )
    for i in range(steps + 1):
        grid[i] += u[0] ** 3 * np.array((0, 2.9 * cos(i * tau / 8)))
    outline = np.concatenate((grid[0], grid[:, -1], grid[-1, ::-1]))
    p.shape(outline, p.wash[4])
    for j in range(grid.shape[1] - 1):
        f = j / (grid.shape[1] - 1)
        tone = 0.15 + 0.46 * f + 0.12 * sin(6.6 * f)
        if clear:
            tone += 0.14
        if p.kind == 1:
            tone -= 0.23
        if p.kind == 4:
            tone -= 0.43 * np.exp(-(((f - 0.76) / 0.056) ** 2)) + 0.21 * np.exp(
                -(((f - 0.98) / 0.047) ** 2)
            )
        if p.kind == 3:
            tone -= 0.33 * np.exp(-(((f - 0.71) / 0.09) ** 2))
        pigment = _mix(p.wash[1], p.wash[6], tone)
        p.shape(np.concatenate((grid[:, j, :], grid[::-1, j + 1, :])), pigment)
    for i, path in enumerate(grid):
        if i % 8 == 0:
            p.line(_offset(path, 2, 2), CHALK, 3.2, 157)
            p.line(path, INK, 1.9, 190)
            p.line(grid[max(0, i - 1)], p.wash[0], 1, 179)
            for j in range(5, len(path) - 2, 2):
                start = path[j]
                end = grid[min(i + 3, steps), j + 1]
                p.line([start, end], INK, 1.25, 119)
        else:
            end = p.rng.randint(30, 53)
            p.line(path[:end], INK, 0.83, p.rng.randint(65, 126))
            if i % 4 == 0:
                p.line(path[20:], p.wash[0], 1.2, 136)
    for _ in range(350):
        x, y = grid[p.rng.randint(0, steps), p.rng.randint(2, 52)]
        p.dot(x, y, p.rng.uniform(0.42, 1.23), INK, 96)
    p.line(outline, INK, 3.5, 222)
    p.line(grid[:, -4], p.wash[0], 1.4, 164)
    if p.kind == 3:
        for i in range(12, steps - 7, 8):
            x, y = grid[i, 38 + (i // 8) % 2]
            p.dot(x, y, 7.6, p.wash[0], 165)
            p.dot(x, y, 5.2, CHALK, 220)
    if p.kind == 4:
        p.line(grid[:, -8], CHALK, 4.7, 209)


def _blade(p, leading, trailing, *, spots=False):
    first = _curve(*leading, steps=112)
    last = _curve(*trailing, leading[-1], steps=112)
    a = np.linspace(0, 1, 125)
    fan = (
        first[None, :, :] * (1 - a[:, None, None]) + last[None, :, :] * a[:, None, None]
    )
    for i, strip in enumerate(fan[:-1]):
        t = a[i]
        tone = 0.17 + 0.35 * sin(t * pi) + 0.14 * sin(6 * t)
        p.shape(
            np.concatenate((strip, fan[i + 1, ::-1])), _mix(p.wash[0], p.wash[4], tone)
        )
    for i, path in enumerate(fan):
        start = p.rng.randint(0, 35)
        end = p.rng.randint(82, 112)
        opacity = p.rng.randint(30, 75)
        p.line(path[start:end], INK, 1, opacity)
        if i % 5 == 1:
            p.line(_offset(path, -1, 0), CHALK, 0.84, 91)
    for i in range(24):
        p.line(fan[i], INK, 1.2, 116 - 4 * i)
        p.line(fan[-i - 1], INK, 0.83, 125 - 4 * i)
    for _ in range(1940):
        i, j = p.rng.randrange(125), p.rng.randrange(96)
        x, y = fan[i, j]
        p.dot(x, y, p.rng.uniform(0.36, 1.37), INK, p.rng.randint(60, 163))
    if spots:
        for i in range(11):
            x, y = fan[31 + i % 2 * 8, 6 + 8 * i]
            p.dot(x, y, 10 - i * 0.65, CHALK, 170)
    p.line(last, INK, 3.8, 224)
    p.line(first, INK, 4.2, 245)
    p.line(fan[3], CHALK, 2.4, 164)


def _eye(p, x, y, r):
    rng = p.rng
    p.vignette(x - 8, y + 7, 1.76 * r, 1.58 * r, INK, 152)
    for i in range(9):
        a = np.linspace(0.15 * pi, 0.88 * pi, 57)
        rx = r * (1.18 + 0.055 * i)
        ry = r * (1.20 + 0.037 * i)
        p.line(
            np.column_stack((x + rx * np.cos(a), y + ry * np.sin(a))),
            INK,
            0.92,
            136 - 12 * i,
        )
    for i in range(210):
        a = i * tau / 210
        outer = r * rng.uniform(1.12, 1.414)
        p.line(
            [
                (x + cos(a) * r, y + sin(a) * r),
                (x + cos(a + 0.05) * outer, y + sin(a + 0.05) * outer),
            ],
            INK,
            rng.uniform(0.7, 1.85),
            rng.randint(97, 168),
        )
    for size, color in (
        (1.15, INK),
        (1.095, p.wash[5]),
        (1.06, INK),
        (0.97, (112, 74, 31)),
        (0.91, (199, 144, 61)),
        (0.74, (214, 166, 79)),
    ):
        p.dot(x, y, r * size, color, 255, 0.97)
    tint = ((131, 107, 48), (121, 49, 22), (92, 95, 79), (128, 72, 48), (174, 90, 31))[
        p.kind
    ]
    p.dot(x, y, r * 0.927, tint, 111)
    for i in range(240):
        a = i * tau / 240
        u = r * rng.uniform(0.48, 0.72)
        v = r * rng.uniform(0.8, 0.96)
        p.line(
            [
                (x + cos(a) * u, y + sin(a) * u),
                (x + cos(a + 0.03) * v, y + sin(a + 0.03) * v),
            ],
            INK if i % 3 else CHALK,
            rng.uniform(0.62, 2.45),
            rng.randint(96, 210),
        )
    for _ in range(380):
        angle = rng.random() * tau
        distance = rng.uniform(0.59, 0.98) * r
        p.dot(
            x + cos(angle) * distance,
            y + sin(angle) * distance,
            rng.uniform(0.6, 1.5),
            INK,
            126,
        )
    p.dot(x + 2, y, r * 0.61, (45, 29, 17))
    p.dot(x + 2, y, r * 0.54, (14, 23, 23), 255, 0.90 if p.kind == 1 else 1)
    p.dot(x - r * 0.13, y - r * 0.28, r * 0.27, (81, 99, 89), 144, 0.43)
    p.dot(x - r * 0.31, y - r * 0.36, r * 0.105, CHALK, 225)
    p.dot(x - r * 0.05, y - r * 0.41, r * 0.045, CHALK, 250)
    p.dot(x + r * 0.36, y + r * 0.25, r * 0.042, (244, 225, 172), 175)
    arc = _curve(
        (x - r * 1.18, y - r * 0.61),
        (x - r * 0.54, y - r * 1.62),
        (x + r * 0.86, y - r * 1.42),
        (x + r * 1.17, y - r * 0.45),
    )
    p.line(arc, INK, 4, 221)
    p.line(_offset(arc, 0, -6), CHALK, 2.6, 155)


def _mouth(p, path, depth):
    outline = _curve(*path, steps=106)
    lip = outline.copy()
    lip[:, 1] += np.sin(np.linspace(0, pi, len(lip))) * depth
    p.shape(np.concatenate((outline, lip[::-1])), p.wash[0])
    p.line(_offset(outline, 0, -5), CHALK, 4.2, 165)
    p.line(outline, INK, 4.5, 244)
    p.line(lip, INK, 2, 199)
    if p.kind == 1:
        for i in range(7, 99, 4):
            x, y = outline[i]
            tip = (
                x - p.rng.uniform(-1, 5),
                y + (lip[i, 1] - y) * p.rng.uniform(0.52, 0.92),
            )
            p.shape([(x, y), outline[i + 3], tip], CHALK, 195)
            p.line([outline[i + 3], tip], p.wash[0], 0.95, 157)
            p.shape(
                [lip[i + 1], lip[i + 3], (x + 6, lip[i, 1] - (lip[i, 1] - y) * 0.38)],
                CHALK,
                173,
            )
    if p.kind == 2:
        for i in range(5, 102, 2):
            p.line([outline[i], lip[i] + (3, 0)], p.wash[5], 1.3, 178)
    p.hatch(lip, (-0.27, 0.53), 89, 30)
    p.line(_offset(lip, -4, 12), INK, 1.75, 149)


def _cheek(p, a, b, c, d):
    plate = _curve(a, b, c, d, steps=180)
    p.groove(plate, 5.4)
    p.hatch(plate, (-0.82, 0.38), 172, 89)
    for i in range(1, 15):
        inside = _curve(a, _mix(b, a, i * 0.018), _mix(c, d, i * 0.024), d, steps=88)
        p.line(inside, INK, 1.45 if i < 4 else 0.94, 168 - i * 6)
    for _ in range(800):
        x, y = plate[p.rng.randrange(15, 154)]
        p.dot(
            x + p.rng.uniform(5, 70),
            y + p.rng.uniform(-12, 10),
            p.rng.uniform(0.5, 1.52),
            INK,
            p.rng.randint(47, 131),
        )


def _slits(p, x, y, dx, height, n):
    for i in range(n):
        xx = x + i * dx
        yy = y - 20 * sin(i * pi / n)
        h = height * (0.84 + 0.16 * sin(i * pi / n))
        line = _curve(
            (xx, yy),
            (xx - 79, yy + h * 0.3),
            (xx - 88, yy + h * 0.64),
            (xx + 4, yy + h),
            steps=92,
        )
        thin = line.copy()
        thin[:, 0] += 19 * np.sin(np.linspace(0, pi, len(line)))
        p.shape(np.concatenate((line, thin[::-1])), p.wash[0])
        for a, b in zip(line[::2], thin[::2], strict=True):
            p.line([a, b + (0, 3)], INK, 0.9, 124)
        p.groove(thin, 3.2)
        p.hatch(line, (-0.72, 0.47), 92, 49)


def _shoal(p):
    _fin(
        p,
        ((769, 787), (786, 912)),
        (
            (148, 307),
            (254, 591),
            (463, 718),
            (478, 824),
            (475, 939),
            (294, 1091),
            (180, 1323),
        ),
        ((62, -12), (36, 24)),
        29,
    )
    _fin(
        p,
        ((1196, 699), (1998, 501)),
        ((1111, 430), (1483, 470), (1490, 257), (1862, 158)),
        ((-46, -14), (41, -11)),
        21,
    )
    _fin(
        p,
        ((917, 953), (1408, 1060)),
        ((877, 1178), (1080, 1106), (1056, 1287), (1262, 1358)),
        (-17, 5),
        13,
        clear=True,
    )
    _fin(
        p,
        ((1647, 1101), (1902, 1145)),
        ((1402, 1407), (1454, 1394), (1563, 1424), (1637, 1381)),
        ((23, 17), (5, 30)),
        9,
        clear=True,
    )
    body = _Profile(
        (
            (674, 741),
            (1126, 766),
            (1266, 423),
            (1902, 402),
            (2474, 374),
            (2816, 562),
            (3032, 791),
        ),
        (
            (674, 946),
            (1197, 938),
            (1445, 1229),
            (1930, 1218),
            (2475, 1208),
            (2832, 1081),
            (3032, 791),
        ),
    )
    _tint(p, body)
    _engrave(p, body)
    _scales(p, body, 2253, 21, 48)
    _cheek(p, (2413, 485), (2110, 637), (2243, 1063), (2575, 1072))
    _cheek(p, (2470, 549), (2256, 757), (2395, 976), (2685, 1014))
    p.groove(_curve((2519, 789), (2500, 871), (2601, 955), (2734, 962)), 2.8)
    _mouth(p, ((2773, 850), (2841, 832), (2937, 848), (3031, 791)), 11)
    p.dot(2883, 733, 15, INK, 220, 0.46)
    p.dot(2893, 733, 6, CHALK, 193, 0.47)
    _eye(p, 2665, 687, 94)
    _fin(
        p,
        ((2214, 816), (2192, 967)),
        ((1450, 1122), (1600, 1168), (1817, 1177), (1950, 1137)),
        ((-24, -24), (-12, 39)),
        16,
        clear=True,
    )
    p.groove(_curve((2210, 805), (2227, 839), (2219, 912), (2188, 979)), 3.1)


def _lance(p):
    _fin(
        p,
        ((739, 732), (763, 848)),
        (
            (190, 165),
            (359, 466),
            (435, 616),
            (485, 746),
            (471, 910),
            (388, 1112),
            (301, 1242),
        ),
        ((7, -78), (32, 30)),
        16,
    )
    _blade(
        p,
        ((1980, 545), (1811, 366), (1553, 201), (1174, 146)),
        ((1300, 600), (1386, 455), (1334, 286)),
    )
    _blade(
        p,
        ((1169, 696), (1041, 545), (917, 542), (834, 510)),
        ((928, 731), (932, 641), (915, 579)),
    )
    _blade(
        p,
        ((1380, 902), (1257, 1089), (1106, 1054), (893, 1107)),
        ((1065, 810), (1102, 946), (993, 1018)),
    )

    body = _Profile(
        (
            (625, 668),
            (854, 732),
            (1486, 476),
            (2049, 471),
            (2453, 460),
            (3004, 615),
            (3056, 706),
        ),
        (
            (625, 873),
            (970, 786),
            (1453, 1063),
            (1971, 1082),
            (2409, 1097),
            (3021, 843),
            (3056, 706),
        ),
    )
    _tint(p, body)
    _engrave(p, body)
    for _ in range(110):
        t = p.rng.uniform(0.09, 0.92)
        start = p.rng.uniform(0.035, 0.76)
        p.line(
            body.contour(t, start, min(0.87, start + p.rng.uniform(0.062, 0.21))),
            INK,
            0.98,
            p.rng.randint(32, 107),
        )
    for j in range(4):
        for x in range(754 + j * 27, 2114, 55):
            xx, y = body.point(x, 0.21 + j * 0.072 + 0.023 * sin(x * 0.02))
            r = p.rng.uniform(3.2, 6.1)
            p.dot(xx, y, r * 1.6, p.wash[0], 110, 0.73)
            p.dot(xx + 1, y, r, CHALK, 169, 0.61)
    _slits(p, 2175, 580, 67, 345, 5)
    _mouth(p, ((2581, 861), (2671, 860), (2805, 815), (2912, 822)), 31)
    p.groove(_curve((2544, 896), (2541, 862), (2578, 852), (2604, 853)), 3.3)
    p.dot(2902, 766, 20, INK, 202, 0.38)
    p.dot(2914, 771, 8, CHALK, 169, 0.37)
    _eye(p, 2685, 708, 53)
    _blade(
        p,
        ((2124, 840), (1914, 1154), (1653, 1376), (1239, 1412)),
        ((1960, 970), (1690, 989), (1437, 1332)),
    )
    p.groove(_curve((2124, 840), (2046, 859), (2011, 949), (1960, 970)), 3.5)
    p.hatch(
        _curve((2124, 840), (2046, 859), (2011, 949), (1960, 970)),
        (-0.84, -0.38),
        80,
        40,
    )


def _baleen(p):
    _fin(
        p,
        ((735, 805), (749, 908)),
        (
            (220, 230),
            (251, 454),
            (490, 705),
            (436, 840),
            (460, 960),
            (313, 1130),
            (246, 1360),
        ),
        ((31, -47), (36, 29)),
        18,
    )
    _blade(
        p,
        ((1674, 535), (1435, 334), (1190, 281), (964, 199)),
        ((1009, 705), (1097, 561), (1104, 317)),
        spots=True,
    )
    _blade(
        p,
        ((1451, 1000), (1302, 1198), (1106, 1208), (811, 1261)),
        ((1012, 927), (988, 1097), (953, 1160)),
    )
    body = _Profile(
        (
            (598, 724),
            (999, 744),
            (1380, 371),
            (2030, 347),
            (2672, 326),
            (2948, 539),
            (3007, 851),
        ),
        (
            (598, 969),
            (1145, 934),
            (1615, 1232),
            (2187, 1203),
            (2715, 1175),
            (3004, 1106),
            (3007, 851),
        ),
    )
    _tint(p, body)
    for row in range(6):
        for i in range(26):
            x = 686 + 80 * i + (row % 2) * 37 + p.rng.uniform(-7, 7)
            f = (x - 688) / 2030
            t = (
                0.088
                + 0.078 * row
                + 0.024 * sin(f * 15 + row * 0.43)
                + p.rng.uniform(-0.015, 0.015)
            )
            if x > 2085 and row > 1:
                continue
            x, y = body.point(x, t)
            r = p.rng.uniform(10, 21) * (0.46 + 0.62 * sin(pi * f))
            p.dot(x, y, 1.3 * r, p.wash[0], 89, 0.97)
            p.dot(x, y, r, CHALK, p.rng.randint(160, 218), p.rng.uniform(0.68, 1.07))
            for _ in range(5):
                p.dot(
                    x + p.rng.uniform(-r, r),
                    y + p.rng.uniform(-r, r),
                    p.rng.uniform(0.7, 1.7),
                    INK,
                    126,
                )
    _engrave(p, body)
    for j in range(19):
        t = 0.62 + j * 0.017
        start = 982 + j * 39
        points = [
            body.point(x, t + 0.02 * sin(x / 269))
            for x in range(start, 2880 - j * 9, 13)
        ]
        p.line(_offset(points, 0, 3), CHALK, 2.4, 157)
        p.line(points, INK, 1.35, 141)
    _slits(p, 2222, 617, 56, 372, 5)
    _mouth(p, ((2527, 938), (2631, 892), (2886, 907), (3005, 865)), 39)
    p.groove(_curve((2543, 1024), (2632, 1027), (2886, 976), (2964, 955)), 3.3)
    _eye(p, 2697, 792, 48)
    _blade(
        p,
        ((2152, 847), (2189, 1293), (1651, 1547), (1300, 1453)),
        ((1960, 846), (1843, 1033), (1409, 1265)),
        spots=True,
    )
    p.groove(_curve((2152, 847), (2107, 862), (1994, 862), (1960, 846)), 4)


def _oracle(p):
    spine = _curve(
        (157, 1109),
        (489, 1215),
        (664, 857),
        (966, 902),
        (1253, 935),
        (1455, 854),
        (1667, 809),
        steps=104,
    )
    radius = 2 + 65 * np.linspace(0, 1, len(spine)) ** 2.5
    transverse = np.column_stack((np.zeros(len(spine)), radius))
    p.shape(np.concatenate((spine - transverse, (spine + transverse)[::-1])), p.wash[0])
    for off in (-0.62, -0.36, 0, 0.4, 0.7):
        line = spine + transverse * off
        p.line(line, CHALK if off <= 0 else INK, 2.1, 164)
    for _ in range(960):
        i = p.rng.randrange(102, 148)
        x, y = spine[i]
        p.dot(
            x + p.rng.uniform(-3, 3),
            y + radius[i] * p.rng.uniform(-0.97, 0.97),
            p.rng.uniform(0.52, 1.51),
            CHALK,
            p.rng.randint(10, 95),
        )
    for i in range(2, len(spine)):
        x, y = spine[i]
        p.dot(x, y + 15 * (i / len(spine)) ** 2, 1.9, INK, 153)
    _fin(
        p,
        ((1582, 779), (2379, 674)),
        ((1125, 106), (1745, 234), (2150, 265), (2534, 699)),
        ((42, -25), (26, -31)),
        34,
    )
    _fin(
        p,
        ((1545, 864), (2394, 883)),
        ((1172, 1482), (1599, 1403), (2224, 1447), (2528, 889)),
        ((42, 36), (18, 26)),
        34,
    )
    body = _Profile(
        (
            (1251, 874),
            (1640, 814),
            (1689, 388),
            (2077, 417),
            (2464, 456),
            (2549, 628),
            (2756, 751),
        ),
        (
            (1251, 926),
            (1576, 885),
            (1761, 1235),
            (2100, 1182),
            (2459, 1115),
            (2526, 940),
            (2756, 751),
        ),
    )
    _tint(p, body)
    _engrave(p, body)
    for side in (-1, 1):
        for i in range(3):
            ridge = _curve(
                (1528 + i * 26, 835),
                (1710, 820 + side * (45 + i * 13)),
                (1912, 810 + side * (285 - i * 41)),
                (2230 - i * 31, 795),
                steps=120,
            )
            p.line(ridge, p.wash[0], 3.2, 149)
            for x, y in ridge[1:-1:3]:
                p.dot(x, y, p.rng.uniform(1.7, 4.6), CHALK, 181)
        for j in range(7):
            for i in range(12):
                x = 1634 + i * 67 + (j % 2) * 33
                t = 0.5 + side * (0.21 + j * 0.034 + 0.02 * sin(x * 0.013))
                x, y = body.point(x, t)
                r = p.rng.uniform(2, 11)
                p.dot(x, y, r + 2, p.wash[0], 173)
                p.dot(x, y, r, CHALK, p.rng.randint(163, 243))
        y = 632 if side < 0 else 940
        p.vignette(2327, y + side * 16, 70, 44, p.wash[0], 171)
        spiracle = _curve(
            (2371, y),
            (2337, y + side * 28),
            (2290, y + side * 42),
            (2260, y + side * 22),
        )
        p.line(spiracle, INK, 7, 179)
        p.line(_offset(spiracle, 0, side * 7), CHALK, 3, 155)
        _eye(p, 2450, y, 47)
    for i in range(7):
        line = _curve(
            (1498 + i * 26, 852),
            (1753, 813 - i * 13),
            (2041, 773 - i * 12),
            (2381 - i * 26, 785),
        )
        p.line(line, CHALK, 3.8, 107)
        p.line(_offset(line, 0, 3), INK, 0.94, 166)
    p.groove(_curve((2550, 650), (2590, 669), (2652, 746), (2740, 761)), 4)
    p.groove(_curve((2550, 921), (2590, 888), (2652, 788), (2740, 761)), 4)


def _ember(p):
    _fin(
        p,
        ((1119, 745), (1094, 959)),
        ((364, 332), (173, 550), (118, 1055), (375, 1376)),
        (17, 5),
        33,
    )
    _fin(
        p,
        ((1128, 854), (2092, 457)),
        (
            (551, 260),
            (893, 294),
            (1039, 113),
            (1388, 129),
            (1884, 145),
            (1922, 168),
            (2198, 303),
        ),
        ((-23, -14), (-25, -77)),
        33,
    )
    _fin(
        p,
        ((1050, 943), (1945, 1086)),
        ((710, 1340), (1088, 1365), (1475, 1519), (1790, 1419)),
        (-24, 74),
        23,
        clear=True,
    )

    body = _Profile(
        (
            (961, 738),
            (1367, 707),
            (1480, 204),
            (2079, 251),
            (2534, 277),
            (2693, 639),
            (2970, 771),
        ),
        (
            (961, 951),
            (1319, 918),
            (1592, 1364),
            (2112, 1291),
            (2673, 1212),
            (2708, 923),
            (2970, 771),
        ),
    )
    _tint(p, body)
    _engrave(p, body)
    _scales(p, body, 2310, 23, 47)
    _cheek(p, (2487, 454), (2217, 714), (2279, 947), (2501, 1140))
    _cheek(p, (2540, 537), (2427, 683), (2365, 928), (2618, 987))
    _mouth(p, ((2754, 842), (2835, 829), (2925, 759), (2969, 771)), 13)
    p.dot(2842, 742, 12, INK, 202, 0.44)
    _eye(p, 2648, 707, 84)
    _fin(
        p,
        ((2291, 749), (2275, 883)),
        ((1666, 982), (1732, 1134), (1930, 1094), (2087, 997)),
        ((-19, -6), (-16, 21)),
        19,
        clear=True,
    )
    p.groove(_curve((2291, 749), (2265, 794), (2262, 842), (2275, 883)), 3.1)


def _inscription(p):
    directory = Path("/System/Library/Fonts/Supplemental")

    def typeface(name, size):
        path = directory / name
        if not path.is_file():
            path = Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf")
        if not path.is_file():
            return ImageFont.load_default(size=size * SCALE)
        return ImageFont.truetype(path, size * SCALE)

    name = NAMES[p.kind].upper()
    font = typeface("Bodoni 72 OS.ttc", 87)
    widths = [font.getlength(glyph) / SCALE for glyph in name]
    advance = 20
    width = sum(widths) + advance * (len(name) - 1)
    left = 1600 - width / 2
    for glyph, w in zip(name, widths, strict=True):
        p.pen.text(
            (round(left * SCALE), 1628 * SCALE), glyph, font=font, fill=INK, anchor="lm"
        )
        left += w + advance
    for side in (-1, 1):
        x = 1600 + side * (width / 2 + 57)
        p.line(((x, 1630), (x + side * 154, 1630)), INK, 1.3, 210)
        p.dot(x, 1630, 4.2, INK)
        p.shape(
            (
                (x + side * 127, 1630),
                (x + side * 150, 1626),
                (x + side * 163, 1630),
                (x + side * 150, 1634),
            ),
            INK,
        )
    number = ("I", "II", "III", "IV", "V")[p.kind]
    p.pen.text(
        (3020 * SCALE, 107 * SCALE),
        f"Pl.  {number}.",
        font=typeface("Baskerville.ttc", 50),
        anchor="rm",
        fill=INK,
    )


def _impression(kind, canvas):
    """Simulate the minute registration shifts of a damp printed sheet."""
    x, y = np.meshgrid(np.arange(0, 3201, 32), np.arange(0, 1825, 32))
    noise = np.random.default_rng(42 + kind)
    u = x + noise.normal(0, 0.52, x.shape) + 1.55 * np.sin(0.018 * x + 0.043 * y)
    v = y + noise.normal(0, 0.56, y.shape) + 1.42 * np.cos(0.008 * x - 0.035 * y)
    mesh = []
    for i in range(len(x) - 1):
        for j in range(len(x[0]) - 1):
            box = (
                int(x[i, j]),
                int(y[i, j]),
                int(x[i + 1, j + 1]),
                int(y[i + 1, j + 1]),
            )
            source = tuple(
                value
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                for value in (u[a, b], v[a, b])
            )
            mesh.append((box, source))
    return canvas.transform(
        SIZE,
        Image.Transform.MESH,
        mesh,
        resample=Image.Resampling.BICUBIC,
        fillcolor=PAPER,
    )


def _paper(kind, printout):
    canvas = _impression(kind, printout)
    bits = ImageDraw.Draw(canvas, "RGBA")
    rng = Random(1700 + kind)
    for _ in range(12000):
        x = rng.random() * 3200
        y = rng.random() * 1800
        bits.line(
            (x, y, x + rng.uniform(-6, 6), y + rng.uniform(-2, 2)),
            (80, 61, 23, rng.randrange(5, 35)),
        )
    for _ in range(1800):
        x = rng.random() * 3200
        y = rng.random() * 1800
        r = min(7, rng.expovariate(0.9))
        bits.ellipse((x - r, y - r, x + r, y + r), (139, 74, 25, rng.randrange(11, 63)))
    noise = np.random.default_rng(216 + kind)
    sheet = np.array(canvas)
    y, x = np.ogrid[-1:1:1800j, -1:1:3200j]
    grain = (-4 * x**6 - 10 * x**34).astype(np.float32) + (
        -5 * y**6 - 10 * y**34
    ).astype(np.float32)
    for size, amplitude in (
        ((10, 16), 2.3),
        ((36, 64), 1.9),
        ((150, 256), 1.8),
        ((780, 960), 2.7),
        ((1800, 3200), 4.3),
    ):
        field = noise.standard_normal(size, dtype=np.float32)
        if size != grain.shape:
            field = np.asarray(
                Image.fromarray(field).resize(SIZE, Image.Resampling.BICUBIC)
            )
        grain += amplitude * field
    cloud = Image.fromarray(noise.standard_normal((84, 142), dtype=np.float32))
    mottling = np.asarray(cloud.resize(SIZE, Image.Resampling.BICUBIC))
    for row in range(0, SIZE[1], 144):
        band = slice(row, row + 144)
        pigment = 1 - np.asarray(sheet[band, :, 2], dtype=np.float32) / 255
        grain[band] += pigment * mottling[band] * 6.2
        for channel, tint in enumerate((0.85, 1, 1.24)):
            sheet[band, :, channel] = np.clip(
                sheet[band, :, channel] + grain[band] * tint, 0, 255
            )
    return Image.fromarray(sheet)


def _engraving(kind):
    press = _Press(kind)
    (_shoal, _lance, _baleen, _oracle, _ember)[kind](press)
    if kind in (1, 4):
        press.sheet = press.sheet.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        press.pen = ImageDraw.Draw(press.sheet, "RGBA")
    _inscription(press)
    return press.sheet.resize(SIZE, Image.Resampling.LANCZOS)


def plate(kind: int) -> Image.Image:
    """Render a 3200 by 1800 RGB specimen plate for one reef species."""
    if not 0 <= kind < len(NAMES):
        raise ValueError(f"Unknown specimen {kind}")
    return _paper(kind, _engraving(kind))
