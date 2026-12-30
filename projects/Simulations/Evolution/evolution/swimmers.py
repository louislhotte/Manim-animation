"""Anatomical drawings assembled at the tail and pectoral joints."""

from cmath import rect
from dataclasses import dataclass
from functools import lru_cache
from math import ceil, degrees, sin

import pygame
from PIL import Image, ImageDraw, ImageFilter

from . import constants as c


@dataclass(frozen=True, slots=True)
class _Palette:
    rim: str
    flank: str
    back: str
    stripe: str
    light: str
    fin: str


_PALETTES = (
    _Palette("#37bbaa", "#90f9c5", "#30d8a4", "#07877e", "#d0ffda", "#23beaadf"),
    _Palette("#ee4a58", "#ffa07a", "#f85855", "#ad2842", "#ffda99", "#e84454ee"),
    _Palette("#2f74ce", "#7ad0ff", "#328ce8", "#2361b1", "#c5f8ff", "#327dd5f0"),
    _Palette("#9866e4", "#dfb7ff", "#ae75fe", "#7243bb", "#ffdbff", "#9d64eae8"),
    _Palette("#d36e28", "#ffdb78", "#ffa52e", "#9d4226", "#fff4b1", "#f3882be0"),
)


@dataclass(frozen=True, slots=True)
class _Anatomy:
    kind: int
    streamline: float
    depth: float
    fins: float
    tail: float

    @property
    def palette(self):
        return _PALETTES[self.kind]

    @property
    def joint(self):
        return (10, 10, 11, 24, 13)[self.kind] + 21 * self.tail

    @property
    def shoulder(self):
        return (64, 66, 72, 76, 62)[self.kind] + 7 * self.streamline - 5 * self.depth

    @property
    def breadth(self):
        build = (1, 0.95, 1.07, 0.81, 1.14)[self.kind]
        return (6.4 + 22 * self.depth) * build * (1.13 - 0.26 * self.streamline)

    def radius(self, x):
        """Half breadth at a station along the spine, from tail socket to nose."""
        if x < self.shoulder:
            u = max(0, (x - self.joint) / (self.shoulder - self.joint))
            taper = 1.25 + 1.85 * self.streamline + 0.65 * (1 - self.depth)
            stern = 1.5 + 2.3 * self.depth
            return stern + (self.breadth - stern) * u**taper * (1 + taper * (1 - u))
        u = (x - self.shoulder) / (100 - self.shoulder)
        bluntness = (2, 1.45, 2.65, 1.85, 2.25)[self.kind] - 0.42 * self.streamline
        return self.breadth * max(0, 1 - u**bluntness) ** (
            0.42 + 0.46 * self.streamline
        )

    def station(self, along, across):
        x = self.joint + (100 - self.joint) * along
        return x, across * self.radius(x)


_STEPS = tuple((i / 16, 1 - i / 16) for i in range(17))


def _curve(start, a, b, end):
    return [
        (
            u**3 * start[0]
            + 3 * u * u * t * a[0]
            + 3 * u * t * t * b[0]
            + t**3 * end[0],
            u**3 * start[1]
            + 3 * u * u * t * a[1]
            + 3 * u * t * t * b[1]
            + t**3 * end[1],
        )
        for t, u in _STEPS
    ]


def _mirror(points):
    return [(x, -y) for x, y in reversed(points)]


@dataclass(slots=True)
class _Part:
    image: pygame.Surface
    pivot: complex
    offset: complex

    def reflect(self):
        return _Part(
            pygame.transform.flip(self.image, False, True),
            self.pivot.conjugate(),
            self.offset.conjugate(),
        )

    def draw(self, surface, origin, axis, heading, scale, flex=0, spread=1):
        center = origin + axis * (self.pivot + self.offset * rect(spread, flex))
        layer = pygame.transform.rotozoom(
            self.image, -degrees(heading + flex), scale * spread
        )
        bounds = layer.get_rect(center=(round(center.real), round(center.imag)))
        surface.blit(layer, bounds, special_flags=pygame.BLEND_PREMULTIPLIED)


class _Canvas:
    def __init__(self, size):
        self.size = size
        self.resolution = 2 if size <= 100 else 3 if size <= 164 else 5
        if size > 320:
            self.resolution = ceil(size / 50)
        self.image = Image.new("RGBA", (120 * self.resolution, 130 * self.resolution))
        self.ink = ImageDraw.Draw(self.image)

    def point(self, x, y):
        return (10 + x) * self.resolution, (65 + y) * self.resolution

    def shape(self, path, color):
        self.ink.polygon([self.point(x, y) for x, y in path], color)

    def stroke(self, path, color, width=1):
        self.ink.line(
            [self.point(x, y) for x, y in path],
            color,
            max(1, round(width * self.resolution)),
            joint="curve",
        )

    def spot(self, x, y, r, color):
        x, y = self.point(x, y)
        r *= self.resolution
        self.ink.ellipse((x - r, y - r, x + r, y + r), color)

    def part(self, pivot):
        margin = 6 * self.resolution
        x0, y0, x1, y1 = self.image.getbbox()
        layer = self.image.crop((x0 - margin, y0 - margin, x1 + margin, y1 + margin))
        shadow = Image.new("RGBA", layer.size, (1, 13, 30))
        shadow.putalpha(
            layer.getchannel("A")
            .filter(ImageFilter.GaussianBlur(1.7 * self.resolution))
            .point(lambda a: a * 0.38)
        )
        image = Image.new("RGBA", layer.size)
        image.paste(shadow, (0, 2 * self.resolution))
        image.alpha_composite(layer)
        raw = pygame.image.frombytes(image.tobytes("raw", "BGRA"), image.size, "BGRA")
        scale = self.size / (100 * self.resolution)
        dims = round(image.width * scale), round(image.height * scale)
        sprite = pygame.transform.smoothscale(raw.premul_alpha(), dims)
        center = complex(x0 + x1, y0 + y1) / (2 * self.resolution) - complex(10, 65)
        return _Part(sprite, pivot - 50, center - pivot)


def _tail(fish, size):
    p = _Canvas(size)
    colors = fish.palette
    t = fish.tail
    root = fish.joint
    span = (
        5.6
        + (32, 34, 33, 24, 32)[fish.kind] * t ** (1.47, 1.52, 1, 1.78, 0.92)[fish.kind]
    )
    reach = (0.45, 0.47, 0.45, 0.7, 0.33)[fish.kind] * root * (1 - t)
    fork = (0.65, 0.71, 0.55, 0.4, 0.30)[fish.kind] * root * t
    if fish.kind == 3:
        fork += 0.46 * root
    origin = (root + 2.5, 0)
    tip = (reach, span)
    leading = _curve(
        origin,
        (root * 0.76, span * 0.42),
        (reach + root * (0.3 - 0.1 * t), span * (1.16 - 0.35 * t)),
        tip,
    )
    scoop = (0.21, 0.29, -0.09, 0.3, -0.14)[fish.kind]
    trailing = _curve(
        tip,
        (0.1 * root * t + scoop * root * t, span * (0.98 - 0.48 * t)),
        (fork * (0.84 + scoop), span * (0.64 - 0.58 * t)),
        (fork, 0),
    )
    if fish.kind == 4:
        trailing = [
            (x + root * t * 0.045 * sin(i * 0.88) ** 2, y)
            for i, (x, y) in enumerate(trailing)
        ]
    arc = leading + trailing
    p.shape(arc + _mirror(arc), colors.fin)
    mask = p.image.getchannel("A")
    for side in (-1, 1):
        if fish.kind in (0, 3, 4):
            for i in (3, 7, 11, 14):
                x, y = trailing[i]
                p.stroke(
                    _curve(
                        (root, 0),
                        (0.7 * root, side * 0.32 * y),
                        (0.35 * root + x * 0.55, side * 0.84 * y),
                        (x, side * y),
                    ),
                    colors.flank,
                    0.7 + 0.45 * t,
                )
        if fish.kind == 2:
            for i in (5, 8, 11):
                x, y = leading[i]
                p.spot(x, side * y * 0.80, 0.4 + 0.75 * t, colors.light)
        if fish.kind == 1:
            p.shape(
                [(x, side * y) for x, y in leading[10:] + trailing[:4]], colors.stripe
            )
            p.stroke([(x, side * y * 0.75) for x, y in leading[:12]], colors.rim, 1.6)
        p.stroke([(x, y * side) for x, y in trailing[:13]], colors.flank, 1.35)
    p.image.putalpha(mask)
    for side in (-1, 1):
        p.stroke([(x, y * side) for x, y in leading], colors.light, 1.3)
    if fish.kind == 3:
        p.stroke(((0, 0), (root, 0)), colors.rim, 2.4)
        p.stroke(((0, 0), (root, 0)), colors.light, 0.85)
        p.spot(0.2, 0, 1.35, colors.light)
    return p.part(complex(root, 0))


def _pectoral(fish, size):
    p = _Canvas(size)
    f = fish.fins
    colors = fish.palette
    start_x = (74, 76, 78, 93, 79)[fish.kind]
    start = (start_x, fish.radius(start_x) * 0.54)
    stop_x = max(fish.joint + 1, 60 - (12, 6, 8, 16, 20)[fish.kind] * f)
    stop = (stop_x, fish.radius(stop_x) * 0.35)
    span = (fish.breadth + 4) * (1 - f) + (45, 49, 45, 54, 46)[fish.kind] * f
    sweep = (37, 45, 37, 40, 50)[fish.kind]
    tip_x = start_x - 8 - sweep * f
    tip = (tip_x, span)
    if fish.kind == 1:
        leading = _curve(
            start, (start_x - 4, span * 0.7), (tip_x + 12, span * 0.84), tip
        )
        trailing = _curve(
            tip, (tip_x + 6 + 24 * f, span * 0.52), (stop_x + 1, span * 0.44), stop
        )
    elif fish.kind == 2:
        leading = _curve(
            start, (start_x - 5, span * 0.87), (tip_x + 3, span * 1.14), tip
        )
        trailing = _curve(tip, (tip_x - 6, span * 0.91), (stop_x - 6, span * 0.5), stop)
    elif fish.kind == 3:
        leading = _curve(
            start, (start_x - 1, span * 0.5), (tip_x + 12 + 10 * f, span * 0.78), tip
        )
        trailing = _curve(tip, (tip_x + 5, span * 0.65), (stop_x, span * 0.15), stop)
    elif fish.kind == 4:
        leading = _curve(
            start, (start_x - 2, span * 0.96), (tip_x + 7 + 14 * f, span * 1.22), tip
        )
        trailing = _curve(
            tip, (tip_x + 8 + 13 * f, span * 0.87), (stop_x - 19 * f, span * 0.53), stop
        )
    else:
        leading = _curve(
            start, (start_x - 4, span * 0.85), (tip_x + 6 + 9 * f, span * 0.98), tip
        )
        trailing = _curve(
            tip, (tip_x + 8 + 15 * f, span * 0.65), (stop_x - 1, span * 0.38), stop
        )
    p.shape(leading + trailing, colors.fin)
    mask = p.image.getchannel("A")
    origin = (start_x - 6, start[1] * 0.8)
    if fish.kind in (0, 4):
        for i in (2, 5, 8, 11):
            x, y = trailing[i]
            p.stroke(
                _curve(origin, (start_x - 8, y * 0.7), (x + 5, y * 0.92), (x, y)),
                colors.flank,
                0.85,
            )
    if fish.kind == 1:
        p.shape(leading[10:] + trailing[:4], colors.stripe)
        p.stroke([(x, y * 0.78) for x, y in leading], colors.rim, 1.45)
    if fish.kind == 2:
        for i in (6, 8, 10, 12):
            x, y = leading[i]
            p.spot(x, y * 0.88, 0.45 + f * 0.65, colors.light)
    if fish.kind == 3:
        interior = [(x, y * 0.66) for x, y in leading]
        p.shape(interior + trailing[7:], colors.stripe)
        p.stroke(interior, colors.flank, 1)
        for i in (4, 6, 9, 12):
            x, y = leading[i]
            p.spot(
                x, y * 0.82, 0.45 + f * (0.85 if i in (4, 12) else 1.4), colors.light
            )
    if fish.kind == 4:
        p.stroke([(x, y * 0.8) for x, y in leading], colors.stripe, 1.65)
    p.image.putalpha(mask)
    p.stroke(leading, colors.light, 1.3)
    return p.part(complex(start_x - 6, start[1] * 0.85))


def _stripes(p, fish):
    color = fish.palette
    for x in (0.25, 0.48, 0.72):
        p.shape(
            _curve(
                fish.station(x, -0.84),
                fish.station(x - 0.16, -0.28),
                fish.station(x - 0.14, 0.39),
                fish.station(x, 0.86),
            )
            + _curve(
                fish.station(x, 0.86),
                fish.station(x - 0.04, 0.32),
                fish.station(x + 0.03, -0.35),
                fish.station(x + 0.085, -0.84),
            ),
            color.stripe,
        )
        if fish.kind == 4:
            p.stroke(
                _curve(
                    fish.station(x + 0.03, -0.83),
                    fish.station(x - 0.1, -0.28),
                    fish.station(x - 0.09, 0.4),
                    fish.station(x, 0.84),
                ),
                color.light,
                1.7,
            )
    if fish.kind == 0:
        p.stroke(
            _curve(
                fish.station(0.05, 0),
                fish.station(0.28, -0.04),
                fish.station(0.65, -0.3),
                fish.station(0.85, -0.13),
            ),
            color.light,
            1.85,
        )
    else:
        p.spot(*fish.station(0.54, -0.22), 1.8 + 1.6 * fish.depth, color.light)


def _shark(p, fish):
    color = fish.palette
    for side in (-1, 1):
        for x in (0.64, 0.69, 0.74):
            p.stroke(
                _curve(
                    fish.station(x, 0.28 * side),
                    fish.station(x - 0.015, 0.45 * side),
                    fish.station(x - 0.015, 0.65 * side),
                    fish.station(x + 0.015, 0.8 * side),
                ),
                color.stripe,
                1.2,
            )
    blade = _curve(
        fish.station(0.61, 0.1),
        fish.station(0.55, -0.25),
        fish.station(0.43, -0.54),
        fish.station(0.27, -0.67),
    )
    p.shape(
        blade
        + _curve(
            blade[-1],
            fish.station(0.4, -0.33),
            fish.station(0.37, 0.2),
            fish.station(0.4, 0.21),
        ),
        color.stripe,
    )
    p.stroke(blade, color.light, 1.1)
    p.stroke((fish.station(0.65, -0.1), fish.station(0.96, 0)), color.light, 1.3)


def _spots(p, fish):
    colors = fish.palette
    for side in (-1, 1):
        for i in range(11):
            x = 0.15 + i * 0.067
            r = min(1.88, (0.045 + 0.018 * (i % 3)) * fish.station(x, 1)[1])
            p.spot(*fish.station(x, 0.63 * side), r, colors.light)
            if i >= 3:
                p.spot(*fish.station(x - 0.033, 0.31 * side), r * 0.81, colors.light)
        p.stroke(
            [fish.station(0.8 + i * 0.012, side * 0.88) for i in range(17)],
            colors.stripe,
            0.94,
        )
    p.stroke([fish.station(0.04, 0), fish.station(0.66, 0)], colors.flank, 1.6)


def _ray(p, fish):
    for start, rad, color in (
        (0.05, 0.51, fish.palette.stripe),
        (0.34, 0.21, fish.palette.light),
    ):
        p.shape(
            [
                fish.station(start, 0),
                fish.station(0.57, -rad),
                fish.station(0.75, 0),
                fish.station(0.57, rad),
            ],
            color,
        )


def _torso(fish, size):
    p = _Canvas(size)
    colors = fish.palette
    if fish.kind == 1:
        x, r = fish.station(0.28, 1)
        reach = 3 + 9 * fish.fins
        blade = _curve(
            (x + 3, 0.6 * r),
            (x + 2, r + 2),
            (x - reach * 0.6, r + reach * 0.86),
            (x - reach, r + reach),
        )
        blade += _curve(
            blade[-1],
            (x - reach * 0.6, r + reach * 0.55),
            (x - 4, r * 0.56),
            (x - 5, 0),
        )
        for side in (-1, 1):
            p.shape([(a, side * b) for a, b in blade], colors.fin)
            p.stroke([(a, side * b) for a, b in blade[:17]], colors.light, 0.9)
    p.spot(fish.joint, 0, fish.radius(fish.joint), colors.rim)
    outline = [fish.station(i / 72, 1) for i in range(73)]
    for width, color in (
        (1, colors.rim),
        (0.94, colors.light),
        (0.83, colors.flank),
        (0.58, colors.back),
        (0.25, c.COLORS[fish.kind]),
    ):
        band = [(x, width * y) for x, y in outline]
        p.shape(band + _mirror(band), color)
    (_stripes, _shark, _spots, _ray, _stripes)[fish.kind](p, fish)
    eye = (0.83, 0.84, 0.86, 0.82, 0.84)[fish.kind]
    x, y = fish.station(eye, 0.63)
    r = min((3.45, 2.4, 2.2, 2.9, 3.3)[fish.kind], 0.47 * y)
    for side in (-1, 1):
        p.spot(x, side * y, 1.27 * r, colors.light)
        p.spot(x, side * y, r, "#092239")
        p.spot(x + 0.28 * r, side * y - 0.28 * r, 0.34 * r, "#ffffff")
    return p.part(complex(50, 0))


def _assemble(fish, size):
    fin = _pectoral(fish, size)
    return _tail(fish, size), fin, fin.reflect(), _torso(fish, size)


_aquarium_parts = lru_cache(maxsize=512)(_assemble)
_portrait_parts = lru_cache(maxsize=72)(_assemble)


def draw_swimmer(
    surface: pygame.Surface,
    kind: int,
    center: tuple[float, float],
    heading: float,
    length: float,
    streamlining: float,
    phase: float,
    *,
    genes: c.Traits | None = None,
    detailed: bool = False,
) -> None:
    """Draw the inherited silhouette at a screen-space heading and phase in radians."""
    if length <= 0:
        return
    if genes is None:
        genes = c.ARCHETYPES[kind]
    fish = _Anatomy(kind, streamlining, genes.depth, genes.fins, genes.tail)
    target = surface
    magnification = 3 if length < 16 else 2 if length < 30 else 1
    if magnification > 1:
        diameter = 2 * ceil(0.8 * length)
        side = diameter * magnification
        target = pygame.Surface((side, side), pygame.SRCALPHA)
        origin = complex(side / 2, side / 2)
        length *= magnification
    else:
        origin = complex(*center)
    size = next((s for s in (32, 48, 72, 96, 124, 192) if length <= s), 320)
    if detailed and length > 320:
        size = 640 if length <= 640 else 1088
    parts = _aquarium_parts if size <= 124 else _portrait_parts
    tail, left, right, body = parts(fish, size)
    heading += 0.044 * sin(phase)
    axis = rect(length / 100, heading)
    scale = length / size
    wag = (0.48 - 0.24 * fish.tail) * sin(phase - 1.6)
    flap = (0.07 + 0.1 * fish.fins) * sin(phase - 0.45)
    spread = 1 + 0.068 * sin(phase + 0.4)
    tail.draw(target, origin, axis, heading, scale, wag)
    left.draw(target, origin, axis, heading, scale, flap, spread)
    right.draw(target, origin, axis, heading, scale, -flap, spread)
    body.draw(target, origin, axis, heading, scale)
    if magnification > 1:
        layer = pygame.transform.smoothscale(target, (diameter, diameter))
        surface.blit(
            layer,
            layer.get_rect(center=(round(center[0]), round(center[1]))),
            special_flags=pygame.BLEND_PREMULTIPLIED,
        )
