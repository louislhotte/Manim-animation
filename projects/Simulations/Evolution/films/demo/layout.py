"""Light, typesetting and motion shared by the laboratory and the reef."""

from functools import lru_cache
from math import cos, exp, pi, sin, tau
from pathlib import Path

import numpy as np
import pygame
from evolution import constants as c
from evolution.swimmers import draw_swimmer
from PIL import Image, ImageDraw, ImageFont

from . import HEIGHT, SIZE, WIDTH

INK = "#142635"
MUTE = "#50646c"
PAPER = "#f6f5ee"
PEARL = "#f8f6ec"
NIGHT = "#090f17"
GOLD = "#ffca81"
TEAL = "#006c68"
DARK = ("#007a69", "#ba3e2e", "#165db1", "#7848aa", "#ad561a")
FONTS = {
    "display": ("Supplemental/Didot.ttc", 0),
    "book": ("Supplemental/Iowan Old Style.ttc", 0),
    "italic": ("Supplemental/Baskerville.ttc", 2),
    "sans": ("Avenir Next.ttc", 5),
    "heavy": ("Avenir Next.ttc", 2),
    "mono": ("Menlo.ttc", 0),
}


def ease(t, start=0, end=1):
    x = min(1.0, max(0.0, (t - start) / (end - start)))
    return x * x * x * (x * (6 * x - 15) + 10)


def linger(t, a, b, d=0.45):
    return ease(t, a, a + d) * (1 - ease(t, b - d, b))


def mix(a, b, f):
    return a + (b - a) * f


def color(a, b, f):
    return tuple(
        round(mix(x, y, f))
        for x, y in zip(pygame.Color(a)[:3], pygame.Color(b)[:3], strict=True)
    )


@lru_cache(maxsize=64)
def font(style, size):
    filename, index = FONTS[style]
    face = Path("/System/Library/Fonts") / filename
    if face.is_file():
        return ImageFont.truetype(str(face), size, index=index)
    family = {
        "display": "dejavuserif",
        "book": "dejavuserif",
        "italic": "dejavuserif",
        "mono": "dejavusansmono",
    }.get(style, "dejavusans")
    pygame.font.init()
    local = pygame.font.match_font(
        family, bold=style == "heavy", italic=style == "italic"
    )
    if local:
        return ImageFont.truetype(local, size)
    return ImageFont.load_default(size=size)


def bitmap(image):
    return pygame.image.frombytes(image.tobytes(), image.size, image.mode)


@lru_cache(maxsize=384)
def lettering(text, size, style, tint, tracking):
    scale = 2
    face = font(style, round(scale * size))
    left, top, right, bottom = face.getbbox(text)
    if tracking:
        right = left + round(
            sum(face.getlength(ch) for ch in text) + scale * tracking * (len(text) - 1)
        )
    w, h = (
        max(1, round((right - left) / scale) + 6),
        max(1, round((bottom - top) / scale) + 6),
    )
    im = Image.new("RGBA", (w * scale, h * scale))
    draw = ImageDraw.Draw(im)
    x, y = 3 * scale - left, 3 * scale - top
    if tracking:
        for ch in text:
            draw.text((x, y), ch, font=face, fill=tint)
            x += face.getlength(ch) + tracking * scale
    else:
        draw.text((x, y), text, font=face, fill=tint)
    return bitmap(im.resize((w, h), Image.Resampling.LANCZOS))


def word(
    frame,
    text,
    x,
    y,
    size,
    style="sans",
    tint=INK,
    opacity=1,
    anchor="center",
    tracking=0,
    zoom=1,
):
    if opacity <= 0.002 or zoom <= 0 or not str(text):
        return
    surface = lettering(str(text), size, style, tint, tracking)
    if zoom != 1:
        dims = (
            max(1, round(surface.get_width() * zoom)),
            max(1, round(surface.get_height() * zoom)),
        )
        surface = pygame.transform.smoothscale(surface, dims)
    surface.set_alpha(min(255, round(255 * opacity)))
    bounds = surface.get_rect()
    setattr(bounds, anchor, (round(x), round(y)))
    frame.blit(surface, bounds)
    return bounds


@lru_cache(maxsize=6)
def ground(day):
    y, x = np.mgrid[:HEIGHT, :WIDTH].astype(np.float32)
    u, v = x / WIDTH, y / HEIGHT
    edge = np.clip(1 - 2 * (u - 0.5) ** 2 - 1.6 * (v - 0.5) ** 2, 0, 1)
    if day:
        base = (239, 238, 231)
        rgb = (10, 10, 10)
    else:
        base = (6, 10, 15)
        rgb = (9, 14, 17)
        edge **= 1.5
    noise = np.random.default_rng(814).standard_normal(x.shape, dtype=np.float32) * 0.85
    pixels = np.stack(
        [noise + b + r * edge for b, r in zip(base, rgb, strict=True)], axis=-1
    )
    return bitmap(Image.fromarray(np.uint8(np.clip(pixels, 0, 255)))).convert(32)


@lru_cache(maxsize=12)
def veil(tint):
    layer = pygame.Surface(SIZE)
    layer.fill(tint)
    return layer


def lay(frame, layer, amount=1, pos=(0, 0)):
    if amount > 0.001:
        layer.set_alpha(min(255, round(255 * amount)))
        frame.blit(layer, pos)


def fade(frame, amount, tint=NIGHT):
    if amount > 0.001:
        lay(frame, veil(tint), amount)


@lru_cache(maxsize=12)
def shade(edge):
    y, x = np.mgrid[:180, :320].astype(np.float32)
    val = {
        "left": x / 320,
        "right": 1 - x / 320,
        "top": y / 180,
        "bottom": 1 - y / 180,
    }[edge]
    pixels = np.empty((180, 320, 4), dtype=np.uint8)
    pixels[:, :, :3] = (3, 14, 22)
    pixels[:, :, 3] = np.uint8(255 * np.clip(1 - val * 1.52, 0, 1) ** 1.68)
    return pygame.transform.smoothscale(bitmap(Image.fromarray(pixels)), SIZE)


def gradient(frame, edge, amount):
    lay(frame, shade(edge), amount)


def fish(
    frame, kind, x, y, length, t, angle=0, genes=None, phase=None, *, detailed=True
):
    genes = genes or c.ARCHETYPES[kind]
    draw_swimmer(
        frame,
        kind,
        (x, y),
        angle,
        length,
        genes.streamline,
        4.7 * t if phase is None else phase,
        genes=genes,
        detailed=detailed,
    )


def circle(frame, center, r, tint, width=0):
    if r > 0.55:
        pygame.draw.aacircle(
            frame, tint, (round(center[0]), round(center[1])), r, width
        )


def ripple(frame, pos, age, size=94, tint=PEARL, seconds=0.95):
    if not 0 <= age < seconds:
        return
    frac = age / seconds
    length = 2 * size + 12
    sprite = pygame.Surface((length, length), pygame.SRCALPHA)
    center = length // 2, length // 2
    for lag in (0, 0.16):
        portion = (frac - lag) / (1 - lag)
        if portion > 0:
            radius = size * (1 - (1 - portion) ** 2)
            circle(
                sprite,
                center,
                radius,
                (*pygame.Color(tint)[:3], round(224 * (1 - portion) ** 1.3)),
                2,
            )
    frame.blit(sprite, sprite.get_rect(center=(round(pos[0]), round(pos[1]))))


def arc(frame, pos, radius, v, tint, width=3, start=-pi / 2):
    if v <= 0:
        return
    count = max(2, round(radius * v * 1.3))
    points = [
        (
            pos[0] + radius * cos(start + v * tau * n / count),
            pos[1] + radius * sin(start + v * tau * n / count),
        )
        for n in range(count + 1)
    ]
    if width > 1:
        pygame.draw.lines(frame, tint, False, points, width)
    else:
        pygame.draw.aalines(frame, tint, False, points)


def swoop(p, q, f, bow):
    return (
        mix(p[0], q[0], f) + bow[0] * sin(pi * f),
        mix(p[1], q[1], f) + bow[1] * sin(pi * f),
    )


def ribbon(frame, a, b, start, end, tint, width=2):
    if end <= start:
        return
    points = []
    for i in range(49):
        u = mix(start, end, i / 48)
        points.append((mix(a[0], b[0], u), mix(a[1], b[1], u * u * (3 - 2 * u))))
    if width > 1:
        pygame.draw.lines(frame, tint, False, points, width)
    pygame.draw.aalines(frame, tint, False, points)
    return points[-1]


def rise(frame, text, x, y, size, t, start, end, **kwargs):
    f = ease(t, start, start + 0.64)
    alpha = f * (1 - ease(t, end - 0.4, end))
    return word(frame, text, x, y + 19 * (1 - f), size, opacity=alpha, **kwargs)


def settle(t, duration=1):
    return 1 - exp(-5 * max(0, t) / duration)
