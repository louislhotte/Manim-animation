"""Synchronized, full-census replays of the digestion and schooling trials."""

import argparse
from functools import cache
from math import tau
from time import perf_counter

import numpy as np
import pygame
from evolution import constants as c
from evolution.ecology import REEFS
from evolution.record import encode
from evolution.water import Water
from films.demo import ROOT, SIZE
from films.demo.layout import GOLD, PEARL, circle, color, fish, word
from films.recut.design import canvas
from PIL import Image, ImageDraw

from .capture import END, FPS, SEEDS, SPEED, frame_at, load
from .delta import header, stroke

OUT = ROOT / "output/feature"
STEEL = "#b4cbd7"
MINT = "#7aefcb"
CORAL = "#ff907f"
AMBER = "#ffd086"
ANGLES = 32
ICON = 16
TREATMENTS = ("fast", "cove", "slow")


def _small_fish(kind, hue, span, breadth):
    scale = 10
    tile = Image.new("RGBA", (ICON * scale, ICON * scale))
    draw = ImageDraw.Draw(tile)
    center = ICON * scale // 2

    def shape(points, fill):
        draw.polygon(
            [
                (center + x * span * scale, center + y * breadth * scale)
                for x, y in points
            ],
            fill,
        )

    shape(
        [
            (-0.48, -1.23),
            (-0.19, -0.3),
            (0.11, -1.12),
            (0.6, 0),
            (0.11, 1.12),
            (-0.19, 0.3),
            (-0.48, 1.23),
            (-0.39, 0),
        ],
        "#081421d0",
    )
    shape(
        [
            (-0.53, -1.17),
            (-0.18, -0.23),
            (0.18, -0.92),
            (0.5, 0),
            (0.18, 0.92),
            (-0.18, 0.23),
            (-0.53, 1.17),
            (-0.41, 0),
        ],
        hue,
    )
    if kind == 1:
        shape([(-0.07, -1.5), (0.30, 0), (-0.07, 1.5), (0.03, 0)], hue)
    shape(
        [(-0.12, 0), (0.23, -0.52), (0.44, 0), (0.22, 0.38)],
        "#ffc4a4" if kind == 1 else "#fffdea",
    )
    return tile


@cache
def _minnows():
    target = pygame.Surface((1, 1), pygame.SRCALPHA, 32)
    sprites = np.empty(ANGLES * len(c.NAMES), dtype=object)
    for kind, hue, span, breadth in (
        (0, "#88ffd2", 6.4, 1.42),
        (1, "#ff604c", 10.6, 2.13),
        (4, "#ffcc6d", 5.5, 1.38),
    ):
        tile = _small_fish(kind, hue, span, breadth)
        for angle in range(ANGLES):
            image = tile.rotate(-360 * angle / ANGLES, Image.Resampling.BICUBIC)
            image = image.resize((ICON, ICON), Image.Resampling.LANCZOS)
            sprites[kind * ANGLES + angle] = pygame.image.frombytes(
                image.tobytes(), image.size, "RGBA"
            ).convert(target)
    return sprites


@cache
def _sea(size):
    picture = pygame.Surface(size)
    Water(size).draw(picture, 0)
    return picture


def _bed(size, index):
    width, height = size
    sea = pygame.surfarray.array3d(_sea(size)).astype(np.float32)
    x, y = np.indices(size, dtype=np.float32)
    x = x / width - 0.5
    y = y / height - 0.5
    glow = np.exp(-5 * (x + 0.12 + 0.35 * y) ** 2 - 3 * (y + 0.17) ** 2)
    rays = np.sin(21 * x + 9 * y + index * 2.7) + 0.62 * np.cos(38 * x + 17 * y + index)
    light = (0.63 + 0.28 * glow + 0.064 * rays) * (1 - 0.71 * (x * x + y * y))
    values = np.clip(sea * light[:, :, None] + (2, 7, 13), 0, 255).astype(np.uint8)
    return pygame.surfarray.make_surface(values)


class _Tank:
    def __init__(self, track, rect, bed):
        self.rect = rect
        self.bed = bed
        self.shade = bed.copy()
        self.shade.fill((128, 129, 160), special_flags=pygame.BLEND_RGB_MULT)
        self.counts = track.counts
        self.tail = track.tail
        self.offsets = track.offsets
        x, y, a, kind = track.frames.T
        self.swimmers = np.empty((len(x), 3), dtype=np.int16)
        scale = min((rect.w - 6) / c.WIDTH, (rect.h - 6) / c.HEIGHT)
        self.swimmers[:, 0] = (
            np.rint((x - c.WIDTH / 2) * scale) + rect.centerx - ICON // 2
        )
        self.swimmers[:, 1] = (
            np.rint((y - c.HEIGHT / 2) * scale) + rect.centery - ICON // 2
        )
        self.swimmers[:, 2] = np.rint(a * (ANGLES / tau)) % ANGLES + kind * ANGLES

    def show(self, out, index, coexistence):
        begin, end = self.offsets[index : index + 2]
        out.blit(self.bed if end > begin else self.shade, self.rect)
        if coexistence:
            edge = (
                "#8f8767"
                if self.counts[index, 1] and self.counts[index, 4]
                else "#203748"
            )
        else:
            edge = "#315360"
        pygame.draw.rect(out, edge, self.rect, 1)
        return self.swimmers[begin:end]


def _school(out, schools, index, coexistence):
    poses = np.concatenate(
        [tank.show(out, index, coexistence) for tanks in schools for tank in tanks]
    )
    if not len(poses):
        return
    if coexistence:
        hunters = poses[:, 2] // ANGLES == 1
        poses = np.concatenate((poses[~hunters], poses[hunters]))
    images = _minnows()[poses[:, 2]]
    out.fblits(zip(images, poses[:, :2].tolist(), strict=True))


def _grid(names, columns, size, step, origins, reader):
    beds = [_bed(size, i) for i in range(len(SEEDS[names[0]]))]
    groups = []
    for name, (left, top) in zip(names, origins, strict=True):
        tanks = []
        for i, seed in enumerate(SEEDS[name]):
            row, col = divmod(i, columns)
            rect = pygame.Rect((left + col * step[0], top + row * step[1]), size)
            tanks.append(_Tank(reader(name, seed), rect, beds[i]))
        groups.append(tanks)
    return groups


def _count(out, x, y, value, hue, size):
    word(out, str(value), x, y, size, "mono", hue, anchor="midright")
    word(out, "/24", x + 5, y + 2, size - 7, "mono", STEEL, anchor="midleft")


class Coves:
    duration = END["cove"]
    frames = frame_at(duration)
    left = (52, 672, 1292)
    times = tuple(f"{REEFS[name].digestion:g} s" for name in TREATMENTS)

    def __init__(self, reader=load):
        self.groups = _grid(
            TREATMENTS, 3, (184, 86), (196, 93), [(x, 224) for x in self.left], reader
        )
        self.figures = []
        for group in self.groups:
            alive = np.stack([tank.counts for tank in group]) > 0
            lance, ember = alive[:, :, 1], alive[:, :, 4]
            self.figures.append(
                np.stack([v.sum(axis=0) for v in (lance & ember, lance, ember)], axis=1)
            )

    def __call__(self, index):
        out = canvas(index / FPS)
        header(out, 2, "Coexistence", index * SPEED / FPS, self.duration)
        _school(out, self.groups, index, True)
        for x, timing, data, group in zip(
            self.left, self.times, self.figures, self.groups, strict=True
        ):
            both, hunters, grazers = data[index]
            if 0 < both <= 4:
                for tank in group:
                    if tank.counts[index, 1] and tank.counts[index, 4]:
                        stroke(out, tank.rect, GOLD, 1 - 0.08 * (both - 1))
            bounds = word(out, timing, x, 176, 50, "display", PEARL, anchor="midleft")
            word(
                out,
                "digestion",
                bounds.right + 10,
                181,
                27,
                "book",
                STEEL,
                anchor="midleft",
            )
            word(out, "Both species", x + 290, 181, 26, "book", STEEL, anchor="midleft")
            _count(out, x + 508, 180, both, GOLD, 37)
            for k, dx, value, hue in [(1, 0, hunters, CORAL), (4, 300, grazers, AMBER)]:
                fish(
                    out,
                    k,
                    x + dx + 38,
                    1009,
                    75 if k == 1 else 64,
                    index / FPS,
                    phase=index * 0.09 + 0.35 * k,
                )
                word(
                    out,
                    c.NAMES[k],
                    x + dx + 84,
                    1010,
                    27,
                    "book",
                    hue,
                    anchor="midleft",
                )
                _count(out, x + dx + 218, 1009, value, PEARL, 30)
        return out


def _trend(out, x, index, series, hue):
    origin = (x + 459, 902)
    extent = 412
    y = origin[1]
    end_x = origin[0] + extent
    for px in range(origin[0], end_x, 12):
        pygame.draw.line(out, "#638294", (px, y), (px + 4, y), 2)
    pts = [
        (origin[0] + extent * i / (len(series) - 1), y - (v - series[0]) * 1230)
        for i, v in enumerate(series[: index + 1])
    ]
    if len(pts) > 1:
        pygame.draw.lines(out, color("#112437", hue, 0.25), False, pts, 10)
        pygame.draw.lines(out, hue, False, pts, 4)
        pygame.draw.aalines(out, hue, False, pts)
    circle(out, pts[-1], 8, hue)
    circle(out, pts[-1], 3, PEARL)
    word(out, "Founders", origin[0], 1001, 24, "book", STEEL, anchor="midleft")
    word(
        out,
        f"{END['on'] // 60:02}:{END['on'] % 60:02}",
        end_x,
        1001,
        23,
        "mono",
        STEEL,
        anchor="midright",
    )


class Tails:
    duration = END["on"]
    frames = frame_at(duration)
    left = (52, 990)

    def __init__(self, reader=load):
        self.groups = _grid(
            ("on", "off"),
            8,
            (104, 59),
            (111, 66),
            [(x, 226) for x in self.left],
            reader,
        )
        self.means = [
            np.mean([tank.tail for tank in group], axis=0) for group in self.groups
        ]
        if self.means[0][0] != self.means[1][0]:
            raise ValueError("The two groups must have matching founders.")

    def __call__(self, index):
        out = canvas(index / FPS)
        header(out, 3, "Inheritance", index * SPEED / FPS, self.duration)
        _school(out, self.groups, index, False)
        for x, label, hue, series in zip(
            self.left,
            ("Schooling on", "Schooling off"),
            (MINT, GOLD),
            self.means,
            strict=True,
        ):
            value = series[index]
            word(out, label, x, 178, 48, "display", hue, anchor="midleft")
            word(out, "64 reefs", x + 879, 180, 28, "book", STEEL, anchor="midright")
            genes = c.ARCHETYPES[0]._replace(tail=value)
            fish(out, 0, x + 121, 901, 232, index / FPS, genes=genes)
            word(out, "Living Shoal", x + 259, 849, 27, "book", STEEL, anchor="midleft")
            word(out, f"{value:.3f}", x + 255, 906, 52, "mono", hue, anchor="midleft")
            word(
                out, "Mean tail size", x + 259, 960, 27, "book", PEARL, anchor="midleft"
            )
            _trend(out, x, index, series, hue)
        return out


def render(name):
    start = perf_counter()
    scene = {"coves": Coves, "tails": Tails}[name]()
    for key, index in (("first", 0), ("last", scene.frames)):
        pygame.image.save(scene(index), OUT / f"{name}-{key}.png")

    def frames():
        for i in range(scene.frames):
            if i % 360 == 0:
                print(name, i, round(perf_counter() - start, 1), flush=True)
            yield scene(i)

    encode(OUT / f"{name}.mp4", frames(), FPS, SIZE)
    print(name, scene.frames, round(perf_counter() - start, 1), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shots", nargs="+", choices=("coves", "tails"))
    for name in parser.parse_args().shots:
        render(name)


if __name__ == "__main__":
    main()
