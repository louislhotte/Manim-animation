"""Articulated, top-down swimming forms."""

from functools import lru_cache
from math import cos, degrees, sin, tanh, tau

import pygame
from PIL import Image, ImageDraw, ImageFilter

_RESOLUTION = 3
_FRAMES = 24
_WIDTH = 120
_HEIGHT = 96


@lru_cache(maxsize=256)
def _curve(start, *segments):
    points = [start]
    for i in range(0, len(segments), 3):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = points[-1], *segments[i : i + 3]
        for j in range(1, 13):
            t = j / 12
            u = 1 - t
            points.append(
                (
                    u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3,
                    u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3,
                )
            )
    return tuple(points)


class _Painter:
    def __init__(self, kind, phase):
        self.image = Image.new("RGBA", (_WIDTH * _RESOLUTION, _HEIGHT * _RESOLUTION))
        self.ink = ImageDraw.Draw(self.image)
        self.spine = []
        self.flap = 0.9 + 0.13 * cos(phase)
        for x in range(105):
            u = (100 - x) / 100
            amplitude = (13, 14, 9, 8, 11)[kind]
            wave = phase - 4.5 * u
            bend = amplitude * u**2 * sin(wave)
            slope = amplitude * (4.5 * u**2 * cos(wave) - 2 * u * sin(wave)) / 100
            self.spine.append((bend, 0.4 * tanh(slope / 0.4)))

    def point(self, x, y):
        bend, slope = self.spine[round(x)]
        return (
            (10 + x - y * slope) * _RESOLUTION,
            (_HEIGHT / 2 + bend + y) * _RESOLUTION,
        )

    def shape(self, path, color, side=1):
        self.ink.polygon([self.point(x, side * y) for x, y in path], color)

    def stroke(self, path, color, width, side=1):
        self.ink.line(
            [self.point(x, side * y) for x, y in path],
            color,
            round(width * _RESOLUTION),
        )

    def spot(self, x, y, radius, color):
        x, y = self.point(x, y)
        r = _RESOLUTION * radius
        self.ink.ellipse((x - r, y - r, x + r, y + r), color)

    def eyes(self, x, y, r, rim):
        for side in (-1, 1):
            self.spot(x, y * side, r * 1.28, rim)
            self.spot(x, y * side, r, "#092239")
            self.spot(x + 0.28 * r, y * side - 0.28 * r, r * 0.34, "#ffffff")

    def body(self, contour, colors):
        for width, color in zip((1, 0.93, 0.78, 0.54, 0.24), colors, strict=False):
            upper = [(x, -y * width) for x, y in contour]
            lower = [(x, y * width) for x, y in reversed(contour)]
            self.shape(upper + lower, color)

    def fin(self, contour, color, edge, hinge):
        path = [(x, hinge + (y - hinge) * self.flap) for x, y in contour]
        for side in (-1, 1):
            self.shape(path, color, side)
            self.stroke(path[:13], edge, 1.3, side)

    def fork(self, contour, color, edge):
        for side in (-1, 1):
            self.shape(contour, color, side)
            self.stroke(contour[:13], edge, 1.6, side)

    def surface(self):
        shadow = Image.new("RGBA", self.image.size, (1, 13, 30))
        shadow.putalpha(
            self.image.getchannel("A")
            .filter(ImageFilter.GaussianBlur(2.5 * _RESOLUTION))
            .point(lambda a: a * 0.50)
        )
        result = Image.new("RGBA", self.image.size)
        result.paste(shadow, (0, 3 * _RESOLUTION))
        result.alpha_composite(self.image)
        return pygame.image.frombytes(
            result.tobytes("raw", "BGRA"), result.size, "BGRA"
        ).premul_alpha()


def _shoal(p):
    p.fork(
        _curve((28, 1), (17, 8), (9, 17), (0, 17), (4, 12), (9, 9), (10, -1)),
        "#40e6b4db",
        "#c3ffdc",
    )
    p.fin(
        _curve((71, 8), (69, 17), (58, 23), (46, 22), (54, 18), (53, 12), (52, 7)),
        "#29bdafca",
        "#8effd2",
        12,
    )
    p.body(
        _curve((13, 2), (39, 3), (49, 16), (72, 16), (88, 16), (99, 7), (100, 0)),
        ("#249f94", "#abffcb", "#61efb3", "#3edcac", "#6cfec6"),
    )
    for x, y in ((35, 6), (50, 11), (65, 14)):
        p.shape(
            _curve(
                (x, -y),
                (x - 9, -1),
                (x - 5, y * 0.5),
                (x, y),
                (x - 1, y * 0.5),
                (x - 2, -3),
                (x + 6, -y),
            ),
            "#138b83",
        )
    p.stroke(_curve((24, 0), (43, -1), (66, -4), (86, -2)), "#e2ffcf", 2.3)
    p.eyes(85, 8, 3.6, "#d4ffdd")


def _lance(p):
    p.fork(
        _curve((23, 1), (16, 5), (7, 21), (0, 22), (3, 12), (9, 6), (9, -1)),
        "#d94a59",
        "#ffae85",
    )
    p.fin(
        _curve((76, 8), (69, 22), (57, 26), (46, 30), (55, 22), (53, 13), (55, 8)),
        "#e34c53",
        "#ffb48e",
        10,
    )
    p.fin(
        _curve((39, 4), (35, 10), (32, 12), (27, 13), (30, 9), (31, 7), (30, 4)),
        "#e85e57",
        "#ff995e",
        5,
    )
    p.body(
        _curve((12, 1.5), (28, 3), (50, 13), (69, 13), (86, 13), (96, 4), (100, 0)),
        ("#f75668", "#ffd2a8", "#ff786b", "#fa5656", "#ff8e69"),
    )
    for side in (-1, 1):
        for x in (70, 74, 78):
            p.stroke(
                _curve((x, 4), (x - 1, 6), (x - 1, 8), (x + 1, 10)),
                "#ab374e",
                1.2,
                side,
            )
    p.shape(
        _curve((67, 1), (63, -3), (53, -7), (40, -7), (48, -5), (46, 1), (48, 2)),
        "#bf334d",
    )
    p.stroke(_curve((40, -7), (50, -6), (62, -3), (67, 0)), "#ffca81", 1.2)
    p.stroke(_curve((69, 0), (80, -1), (89, -2), (98, 0)), "#ffcb98", 1.5)
    p.eyes(86, 6.7, 2.35, "#ffcb98")


def _baleen(p):
    p.fork(
        _curve((24, 0), (20, 10), (9, 21), (0, 22), (6, 11), (2, 5), (8, -1)),
        "#3577ca",
        "#88dfff",
    )
    p.fin(
        _curve((76, 9), (70, 25), (50, 32), (43, 30), (50, 24), (52, 17), (51, 10)),
        "#3385da",
        "#94ddff",
        13,
    )
    p.body(
        _curve((12, 2), (38, 4.5), (48, 18), (78, 18), (93, 18), (100, 13), (100, 0)),
        ("#246abe", "#b1f5ff", "#61bdff", "#439eee", "#358edf"),
    )
    for side in (-1, 1):
        p.stroke(_curve((24, 2), (49, 7), (55, 17), (80, 14)), "#368dda", 1, side)
        p.stroke(_curve((82, 16), (93, 15), (99, 9), (99, 0)), "#2d79c7", 1, side)
        for x, y, radius in (
            (30, 2, 0.8),
            (39, 4, 1),
            (47, 6, 1.2),
            (54, 8, 1.4),
            (62, 10, 1.65),
            (68, 11, 1.5),
            (74, 12, 1.2),
            (81, 11, 1.4),
            (88, 9, 1.1),
            (51, 3, 1),
            (58, 4, 1.3),
            (65, 5, 1.1),
            (72, 6, 1.5),
            (79, 6, 1),
            (86, 4, 0.9),
        ):
            p.spot(x, y * side, radius, "#c2faff")
    p.stroke(_curve((17, 0), (35, -1), (51, -2), (75, 0)), "#80d9ff", 1.5)
    p.eyes(86, 13.4, 1.9, "#cdfaff")


def _oracle(p):
    tail = _curve((0, 0), (28, 1), (40, 0), (64, 0))
    p.stroke(tail, "#ac83f6", 2.8)
    p.stroke(tail, "#ffdaff", 1)
    p.spot(1, 0, 1.8, "#fcd8ff")
    for color, scale in (("#9e6de9", 1), ("#d5a4ff", 0.89), ("#8755d3", 0.68)):
        wing = _curve(
            (96, 3), (88, 17), (77, 29), (54, 39), (57, 21), (46, 11), (43, 0)
        )
        p.fin([(x, y * scale) for x, y in wing], color, "#f6d2fd", 4)
    for side in (-1, 1):
        for x, y, r in ((64, 23, 1.3), (68, 19, 1.6), (73, 15, 2.2), (78, 12, 1.4)):
            p.spot(x, side * y * p.flap, r, "#f9caff")
    p.body(
        _curve((33, 1), (54, 3), (57, 12), (81, 12), (91, 12), (98, 4), (100, 0)),
        ("#9569db", "#8457c9", "#bd88fa", "#d8b8ff", "#e7d4ff"),
    )
    p.shape(((53, 0), (74, -5), (84, 0), (74, 5)), "#7343bd")
    p.shape(((66, 0), (75, -2), (81, 0), (75, 2)), "#ffd3ff")
    p.eyes(88, 6, 2.8, "#f4d0ff")


def _ember(p):
    p.shape(((3, -6), (27, -2), (27, 2), (3, 6)), "#e69439")
    p.fork(
        _curve((32, 3), (18, 8), (11, 17), (5, 19), (1, 13), (0, 6), (0, -1)),
        "#ff9f3cdb",
        "#ffe394",
    )
    for y in (-10, -5, 0, 5, 10):
        p.stroke(((25, 0), (2, y)), "#ffcc66", 1)
    p.fin(
        _curve((74, 13), (66, 33), (40, 33), (22, 24), (41, 22), (24, 9), (37, 7)),
        "#e97f2acf",
        "#ffe393",
        14,
    )
    p.body(
        _curve((17, 4), (39, 5), (39, 22), (64, 22), (86, 22), (99, 8), (100, 0)),
        ("#ca612c", "#fff2a1", "#ffc36a", "#ffac32", "#ffca54"),
    )
    for x, y in ((33, 9), (55, 19), (76, 19)):
        p.shape(
            _curve(
                (x, -y),
                (x - 12, -6),
                (x - 10, 9),
                (x, y),
                (x - 4, 5),
                (x, -9),
                (x + 7, -y),
            ),
            "#9a482d",
        )
        p.stroke(_curve((x + 2, -y), (x - 8, -6), (x - 8, 9), (x, y)), "#fff49f", 2.6)
    p.spot(61, -6, 3, "#fff5b0")
    p.eyes(87, 9, 3.25, "#ffefaf")


@lru_cache(maxsize=120)
def _pose(kind, frame):
    painter = _Painter(kind, frame * tau / _FRAMES)
    (_shoal, _lance, _baleen, _oracle, _ember)[kind](painter)
    return painter.surface()


@lru_cache(maxsize=320)
def _mip(kind, frame, size):
    pose = _pose(kind, frame)
    if size > 128:
        return pose
    return pygame.transform.smoothscale(
        pose, (round(_WIDTH * size / 100), round(_HEIGHT * size / 80))
    )


@lru_cache(maxsize=512)
def _sprite(kind, frame, trim, size):
    width = round(_WIDTH * size / 100)
    height = round(_HEIGHT * size / 100 * (1.24 - 0.06 * trim))
    return pygame.transform.smoothscale(_mip(kind, frame, size), (width, height))


def draw_swimmer(
    surface: pygame.Surface,
    kind: int,
    center: tuple[float, float],
    heading: float,
    length: float,
    streamlining: float,
    phase: float,
) -> None:
    """Draw a swimmer at a screen-space heading and tail phase in radians."""
    if length <= 0:
        return
    frame = round(phase * _FRAMES / tau) % _FRAMES
    trim = round(max(0, min(1, streamlining)) * 8)
    size = 32 if length <= 32 else 64 if length <= 64 else 128 if length <= 128 else 256
    image = pygame.transform.rotozoom(
        _sprite(kind, frame, trim, size), -degrees(heading), length / size
    )
    bounds = image.get_rect(center=(round(center[0]), round(center[1])))
    surface.blit(image, bounds, special_flags=pygame.BLEND_PREMULTIPLIED)
