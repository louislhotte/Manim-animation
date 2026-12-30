"""A matched-school experiment, its paired contrasts, and the surviving tail value."""

from math import cos, isclose, pi, sin
from statistics import fmean

import pygame
from evolution import constants as c
from evolution.selection import TIMES, condition
from evolution.simulation import World
from films.demo.layout import (
    arc,
    circle,
    color,
    ease,
    fish,
    linger,
    mix,
    ripple,
    swoop,
    word,
)
from films.demo.selection import SEEDS, cohorts

from .design import canvas, cue_label

MINT = "#76f3cd"
PEACH = "#ffb580"
WHITE = "#f4fbff"
STEEL = "#abbdcd"
GOLD = "#ffda8a"
BASE = "#172a3b"
TINTS = (MINT, PEACH)
MODES = ("Schooling on", "Schooling off")
ORIGIN = (240, 592)
END_X = 1356
STOPS = (196, 202, 209, 216, 222, 228)


def _line(out, a, b, tint, width=1):
    if width > 1:
        pygame.draw.line(out, tint, a, b, width)
    pygame.draw.aaline(out, tint, a, b)


def _heading(out, t):
    start, end = next(
        (a, b) for a, b in zip(STOPS, STOPS[1:], strict=False) if a <= t < b
    )
    enter = ease(t, start, start + 0.51)
    leave = ease(t, end - 0.49, end) if end < 228 else ease(t, 226.93, 227.76)
    word(
        out,
        cue_label(t),
        960,
        111 + 19 * (1 - enter) - 9 * leave,
        84 if start == 196 else 94,
        "display",
        WHITE,
        enter * (1 - leave),
    )


def _family(expected):
    world = World(condition(SEEDS[0], True))
    control = World(condition(SEEDS[0], False))
    if [f.genes for f in world.fish] != [f.genes for f in control.fish]:
        raise ValueError("Both schools must start with the same founders.")
    originals = sorted((f.genes for f in world.fish), key=lambda g: g.tail)
    while world.tick < TIMES[-1] * c.HZ:
        world.step()
    young = [
        f.genes
        for f in world.pedigree.values()
        if TIMES[-2] * c.HZ < f.born_at <= world.tick
    ]
    if len(young) != 123 or any(f.changes for f in world.pedigree.values()):
        raise ValueError(
            "Expected 123 newborns in the last cohort of this mutation-free school."
        )
    tails = {g.tail for g in young}
    if len(originals) != 48 or len(tails) != 1:
        raise ValueError(
            "This shot requires a single inherited tail value among the final newborns."
        )
    matches = [i for i, g in enumerate(originals) if g.tail in tails]
    if len(matches) != 1 or not isclose(young[0].tail, expected):
        raise ValueError(
            "The replay and recorded cohort must identify one founder tail."
        )
    return originals, matches[0], young


def _ring(out, x, y, length, alpha, t):
    if alpha <= 0:
        return
    radius = length * (0.372 + 0.005 * sin(2.4 * t))
    center = (x - 0.37 * length, y)
    tint = color(BASE, GOLD, alpha * 0.8)
    arc(out, center, radius, alpha, tint, 2, -pi / 2)
    for side in (-1, 1):
        arc(out, center, radius + 8, 0.036 * alpha, tint, 3, side * pi / 2 - 0.113)
    if alpha > 0.98:
        ripple(out, center, t - 197.25, round(radius * 1.14), GOLD, 1.42)


def _schools(out, t, members, hero):
    release = ease(t, 201.05, 202.87)
    split = ease(t, 202.95, 204.57)
    gather = ease(t, 207.61, 209.58)
    headings = ease(t, 204.96, 206.72) * (1 - gather)
    focus = linger(t, 196.61, 201.46, 0.75)
    a = linger(t, 203.56, 208.65, 0.71)
    if a > 0:
        _line(
            out,
            (960, 607 - 323 * a),
            (960, 607 + 323 * a),
            color(BASE, "#506d80", a),
            2,
        )
    for j in (1, 0):
        if j == 1 and not split:
            continue
        cx = 960 + (2 * j - 1) * split * 447
        word(out, MODES[j], cx, 232, 44, "book", TINTS[j], a)
        for i, genes in enumerate(members):
            row, col = divmod(i, 8)
            dx = (col - 3.5) * 103
            dy = (row - 2.5) * 111
            x = cx + dx + headings * 9 * sin(i * 1.84 + t * (1 if j else 0.4))
            y = (
                605
                + dy
                + headings * (13 * sin(i * 4.07 + t) if j else 19 * sin(t + col * 0.57))
            )
            angle = headings * (
                2.5 * sin(i * 2.39) + 0.3 * cos(i + t)
                if j
                else 0.18 * cos(t + col * 0.57)
            )
            stroke = (t - 196) * 4.7 + (i - hero) * 0.63
            if i == hero:
                length = mix(1030 + 59 * sin((t - 196) * 0.86), 87, release)
                x = mix(1040 + 29 * sin(t * 1.7), x, release)
                y = mix(611 + 15 * cos(t * 1.6), y, release)
                _ring(out, x, y, length, focus, t)
            else:
                start = 201.61 + 0.00064 * (abs(dx) + abs(dy))
                enter = ease(t, start, start + 1.02)
                if not enter:
                    continue
                length = 87 * enter
                x += dx * 0.43 * (1 - enter)
                y += dy * 0.43 * (1 - enter)
            collapse = ease(
                t, 207.66 + 0.12 * j + 0.042 * col, 209.15 + 0.04 * row + 0.12 * j
            )
            u, v = swoop((x, y), ORIGIN, collapse, (0, (2 * j - 1) * 130))
            if collapse < 0.99:
                fish(
                    out, 0, u, v, length * (1 - collapse), t, angle, genes, phase=stroke
                )
            if collapse > 0.24:
                circle(out, (u, v), 6 * ease(collapse, 0.24, 0.86), TINTS[j])
    if gather:
        circle(out, ORIGIN, gather * 17, WHITE)


def _founder_position(index):
    row, col = divmod(index, 8)
    return 137 + 93 * col, 340 + 106 * row


def _baseline(out, t, chosen):
    reveal = ease(t, 209.05, 209.85)
    sweep = ease(t, 215.57, 217.02)
    retract = ease(t, 222.36, 223.16)
    fx, fy = _founder_position(chosen)
    gather = ease(t, 221.75, 222.48)
    tone = color("#587889", GOLD, gather)
    y = mix(ORIGIN[1], 647, sweep)
    span = mix(END_X - ORIGIN[0], 1575, sweep) * reveal
    x = mix(ORIGIN[0], 172, sweep)
    for i in range(64):
        pos = mix(x + span * i / 63, fx - 30, retract)
        yy = mix(y, fy, retract)
        circle(out, (pos, yy), (2.6 + 2.6 * gather) * (1 - retract), tone)
    return y


def _means(out, t, means):
    fade = ease(t, 215.52, 216.94)
    visible = ease(t, 208.82, 209.39) * (1 - fade)
    baseline = mix(ORIGIN[1], 647, fade)
    word(out, "Founders", ORIGIN[0], baseline + 69, 38, "book", STEEL, visible)
    word(
        out,
        "Last newborns",
        END_X,
        baseline + 69,
        38,
        "book",
        STEEL,
        linger(t, 212.85, 216.31, 0.66),
    )
    for j, series in enumerate(means):
        u = min(1, max(0, (t - 209.35 - j * 0.14) / 4.92))
        progress = 3 * (0.68 * u + 0.32 * ease(u))
        tint = TINTS[j]
        path = []
        for i in range(4):
            position = min(i, progress)
            k = min(int(position), 2)
            score = mix(series[k], series[k + 1], position - k)
            x = mix(ORIGIN[0], END_X, position / 3)
            y = baseline - (score - series[0]) * 5040 * (1 - fade)
            path.append((x, y))
            if position >= progress:
                break
        if len(path) > 1:
            for width, power in ((20, 0.12), (12, 0.27), (6, 1)):
                shade = color(BASE, tint, power * visible)
                if visible > 0:
                    pygame.draw.lines(out, shade, False, path, width)
                    pygame.draw.aalines(out, shade, False, path)
            for x, y in path[1:-1]:
                circle(out, (x, y), 10 * visible, tint)
                circle(out, (x, y), 5 * visible, BASE)
            x, y = path[-1]
            circle(out, (x, y), 15 * visible, tint)
            circle(out, (x, y), 7 * visible, BASE)
            pulse = linger(t, 209.42 + j * 0.23, 216.14, 0.65)
            if pulse > 0:
                genes = c.ARCHETYPES[0]._replace(tail=series[-1])
                tag_y = ORIGIN[1] - (series[-1] - series[0]) * 5040
                fish(out, 0, 1583, tag_y - 17, 204 * pulse, t, 0, genes)
                word(out, MODES[j], 1583, tag_y + 77, 41, "book", tint, pulse)
                ripple(out, (x, y), t - 214.27 - j * 0.14, 62, tint, 0.97)
    circle(out, (ORIGIN[0], baseline), 17 * visible, WHITE)
    circle(out, (ORIGIN[0], baseline), 8 * visible, BASE)


def _contrasts(out, t, baseline, deltas):
    opening = ease(t, 215.91, 217.02)
    closing = ease(t, 221.63, 222.49)
    for i, value in enumerate(deltas):
        x = 172 + 25 * i
        start = 216.10 + i * 0.033
        a = ease(t, start, start + 1.32) * (1 - closing)
        if not a:
            continue
        y = baseline - value * 1002 * a
        tint = MINT if value > 0 else PEACH
        pygame.draw.line(
            out, color(BASE, tint, 0.78 * ease(a, 0, 0.24)), (x, baseline), (x, y), 8
        )
        circle(out, (x, y), 7 * a, tint)
    word(
        out,
        "Larger without schooling",
        417,
        919,
        40,
        "book",
        PEACH,
        opening * (1 - closing),
    )
    word(
        out,
        "Larger with schooling",
        1091,
        289,
        46,
        "book",
        MINT,
        ease(t, 217.35, 218.59) * (1 - closing),
    )


def _inheritance(out, t, founders, chosen, young, bridge):
    fade = ease(t, 226.46, 227.76)
    appear = 1 - fade
    spread = ease(t, 222.02, 223.21)
    highlight = ease(t, 223.05, 223.73)
    layer = pygame.Surface(out.get_size(), pygame.SRCALPHA)
    word(layer, "Founders", 463, 223, 42, "book", STEEL, spread)
    word(layer, "Newborns", 1407, 223, 42, "book", MINT, ease(t, 223.57, 224.36))
    others = pygame.Surface((870, 975), pygame.SRCALPHA)
    fx, fy = _founder_position(chosen)
    for i, genes in enumerate(founders):
        row, col = divmod(i, 8)
        start = 222 + 0.025 * col + 0.032 * row
        a = ease(t, start, start + 0.87)
        x, y = _founder_position(i)
        if a:
            fish(
                layer if i == chosen else others,
                0,
                x,
                y,
                79 * a,
                t,
                0,
                genes,
                phase=(t - 196) * 4.7 + (i - chosen) * 0.63,
            )
    others.set_alpha(round(255 - 164 * highlight))
    layer.blit(others, (0, 0))
    if highlight:
        circle(layer, (fx - 30, fy), 34 * highlight, GOLD, 2)
        ripple(layer, (fx - 30, fy), t - 223.11, 101, GOLD, 1.37)
    selected = None
    for i, genes in enumerate(young):
        row, col = divmod(i, 14)
        x = 1031 + 58 * col + (87 if row == 8 else 0)
        y = 330 + 73 * row
        start = 223.62 + 0.087 * col + 0.056 * abs(4 - row)
        p = ease(t, start, start + 1.07)
        if not p:
            continue
        u, v = swoop((fx - 30, fy), (x, y), p, (0, (row - 4) * 14))
        circle(layer, (u, v), 5 * sin(pi * p), GOLD)
        if p > 0.56:
            size = 49 * ease(p, 0.56, 1)
            phase = 4.7 * (t - 228)
            if i == bridge:
                selected = (x, y, size, genes, phase)
            else:
                fish(layer, 0, x, y, size, t, 0, genes, phase=phase)
    layer.set_alpha(round(255 * appear))
    out.blit(layer, (0, 0))
    if selected:
        x, y, length, genes, phase = selected
        p = ease(t, 226.41, 227.94)
        x, y = swoop((x, y), (970, 540), p, (0, -31))
        fish(out, 0, x, y, mix(length, 280, p), t, 0, genes, phase=phase)


class Tails:
    def __init__(self):
        groups = cohorts()
        self.means = [
            [fmean(column) for column in zip(*group, strict=True)] for group in groups
        ]
        self.deltas = sorted(a[-1] - b[-1] for a, b in zip(*groups, strict=True))
        if len(self.deltas) != 64 or sum(x > 0 for x in self.deltas) != 47:
            raise ValueError(
                "The paired data no longer match the film's reported result."
            )
        self.founders, self.chosen, self.young = _family(groups[0][0][-1])
        self.bridge = max(range(43, 82), key=lambda i: self.young[i].depth)

    def __call__(self, t):
        out = canvas(t)
        if t < 209.58:
            _schools(out, t, self.founders, self.chosen)
        if 209.05 <= t < 223.16:
            baseline = _baseline(out, t, self.chosen)
        if 208.82 <= t < 216.94:
            _means(out, t, self.means)
        if 215.91 <= t < 222.49:
            _contrasts(out, t, baseline, self.deltas)
        if t >= 222:
            _inheritance(out, t, self.founders, self.chosen, self.young, self.bridge)
        _heading(out, t)
        return out
