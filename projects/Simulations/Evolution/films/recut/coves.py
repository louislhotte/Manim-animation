"""A matched cove stays in the same porthole across all three feeding rules."""

from functools import cache
from math import cos, pi, sin, tau

import pygame
from evolution import constants as c
from evolution.ecology import REEFS, WINDOW
from films.demo.hunters import SEEDS, census, glass, window
from films.demo.layout import (
    GOLD,
    PEARL,
    circle,
    color,
    ease,
    fish,
    lay,
    linger,
    mix,
    ripple,
    word,
)

from .design import canvas, cue_label

ICE = "#adcad9"
CORAL = "#ff9885"
PANEL_X = 305
WAITS = ("fast", "slow", "cove")
LANCE, EMBER = c.HUNTER, c.NAMES.index("Ember")
FOUNDERS = REEFS["cove"].founders
EMPTY = (False, False, False)


def slot(i):
    row, col = divmod(i, 6)
    return 690 + col * 211, 199 + row * 217


def dial(out, t, x, y, radius):
    if radius < 3:
        return
    scale = radius / 200
    circle(out, (x, y), radius, GOLD, max(1, round(4 * scale)))
    circle(out, (x, y), radius * 0.94, "#977e60", 1)
    for k in range(60):
        if radius < 100 and k % 5:
            continue
        a = tau * k / 60
        u, v = cos(a) * radius, sin(a) * radius
        inner = 0.79 if k % 5 == 0 else 0.88
        pygame.draw.aaline(
            out, GOLD, (x + inner * u, y + inner * v), (x + 0.92 * u, y + 0.92 * v)
        )
    for angle, length, width in ((-2.66 + 0.047 * t, 0.47, 10), (0.56 * t, 0.76, 7)):
        dx, dy = radius * length * cos(angle), radius * length * sin(angle)
        end = x + dx, y + dy
        pygame.draw.line(out, GOLD, (x, y), end, max(1, round(width * scale)))
        circle(out, end, width * scale / 2, GOLD)
    circle(out, (x, y), 14 * scale, GOLD)
    circle(out, (x, y), 6 * scale, "#223449")


def introduction(out, t):
    opening = ease(t, 152, 153.63)
    leaving = ease(t, 158.45, 159.92)
    clock = ease(t, 152.62, 153.82) * (1 - ease(t, 158.55, 159.6))
    dial(out, t - 152, mix(960, 744, leaving), 568, 203 * clock)
    if t < 159:
        word(
            out,
            cue_label(t),
            960,
            186 - 19 * opening,
            94,
            "display",
            PEARL,
            linger(t, 152.3, 159, 0.54),
        )
    for kind, x, n, anchor in ((LANCE, 405, 480, 4), (EMBER, 1510, 360, 62)):
        entering = opening if kind == LANCE else ease(t, 152.24, 153.94)
        u = mix(960 if kind == LANCE else 2160, x + 24 * sin(t * 1.1 + kind), entering)
        v = mix(540, 569 + 21 * sin(t * 1.46 + kind), entering)
        angle = pi * (kind == EMBER) + 0.065 * sin(t * 1.72 + kind) * entering
        a, b, length, tilt = founder(kind, anchor, t)
        fish(
            out,
            kind,
            mix(u, a, leaving),
            mix(v, b, leaving),
            mix(n, length, leaving),
            t,
            mix(angle, tilt, leaving),
            phase=4.7 * t + pi * (kind == EMBER),
        )


def founder(kind, i, t):
    hunter = kind == LANCE
    cols, x, dx, dy = (3, 384, 193, 161) if hunter else (14, 1296, 74, 70)
    row, col = divmod(i, cols)
    u = x + dx * (col - (cols - 1) / 2) + 4 * sin(t * 2 + i)
    v = 590 + dy * (row - (FOUNDERS[kind] / cols - 1) / 2) + 4 * cos(t * 1.7 + i)
    return u, v, 161 if hunter else 63, pi * (not hunter) + 0.045 * sin(t * 2 + i)


def school(out, t):
    if 159 <= t < 166:
        left, right = cue_label(t).split("·")
        for label, x, tint in ((left, 384, CORAL), (right, 1296, GOLD)):
            word(
                out,
                label.strip(),
                x,
                134,
                85,
                "display",
                tint,
                linger(t, 159, 166, 0.55),
            )
    rule = linger(t, 159, 166.4, 0.79)
    if rule:
        pygame.draw.line(
            out, "#738794", (744, 533 - 415 * rule), (744, 533 + 415 * rule), 1
        )
    for kind, anchor in ((LANCE, 4), (EMBER, 62)):
        for i in range(FOUNDERS[kind]):
            if i == anchor and t < 160:
                continue
            x, y, length, angle = founder(kind, i, t)
            delay = 159.17 + 0.32 * (kind == EMBER) + 0.5 * (y / 920) + 0.15 * sin(i)
            f = 1 if i == anchor else ease(t, delay, delay + 0.88)
            exit_at = 165.47 + x / 3400 + 0.235 * (kind == EMBER)
            leave = ease(t, exit_at, exit_at + 0.62)
            size = length * f * (1 - leave)
            if size > 1:
                side = 1 if kind == LANCE else -1
                x += side * (-95 * (1 - f) + 72 * leave)
                phase = (0 if side == 1 else pi) if i == anchor else 0.81 * i
                fish(out, kind, x, y, size, t, angle, phase=4.7 * t + phase)


def readings(t):
    if t < 171:
        return "fast", 0, 0, 0
    if t < 177:
        return "fast", 0, 300, ease(t, 172.0, 174.65)
    if t < 182:
        return "slow", 0, 900, ease(t, 177.98, 180.03)
    if t < 189:
        return "cove", 0, 900, ease(t, 182.74, 185.87)
    return "cove", 900, 1800, ease(t, 189, 190.16)


def samples(t):
    if 177 <= t < 177.91:
        return ("fast", 300), ("slow", 0), ease(t, 177, 177.91)
    if 182 <= t < 182.69:
        return ("slow", 900), ("cove", 0), ease(t, 182, 182.69)
    name, low, high, amount = readings(t)
    point = mix(low, high, amount) / WINDOW
    step = int(point)
    second = step * WINDOW
    return (name, second), (name, min(high, second + WINDOW)), point - step


@cache
def small_glass():
    return pygame.transform.smoothscale(glass(), (62, 62))


def comparison(out, t, x, y, i, final, amount):
    for j, present in enumerate(final):
        u, v = x, round(y + (j - 1) * 58 * amount)
        lay(out, small_glass(), amount, (u - 31, v - 31))
        if present:
            retained = j == 2
            size = mix(87 if retained else 0, 47, amount)
            u -= sin(i + t * 2) * mix(10, 3, amount)
            v += cos(i + t * 2) * 4 * (1 - amount)
            if size > 2:
                fish(
                    out,
                    EMBER,
                    u,
                    v,
                    size,
                    t,
                    pi + 0.08 * cos(4 * t + i),
                    phase=5 * t + i + j * amount,
                )
        elif amount > 0.1:
            w = round(9 * amount)
            pygame.draw.line(out, "#86a7b9", (x - w, v), (x + w, v), 2)


def guide(out, t):
    f = ease(t, 190.36, 191.14)
    for j, text in enumerate(("Short wait", "Long wait", "Middle wait")):
        y = 677 + 86 * j
        for slot_number in range(3):
            circle(
                out,
                (151, y + 16 * (slot_number - 1)),
                5.1 * f,
                GOLD if slot_number == j else "#527489",
            )
        word(out, text, 191, y, 41, "book", PEARL, f, "midleft")


def heading(out, t):
    start, end = next(
        (a, b)
        for a, b in ((166, 171), (171, 177), (177, 182), (182, 189), (189, 196))
        if a <= t < b
    )
    alpha = linger(t, start, end, 0.42)
    x = PANEL_X
    dial(out, t - 152, x, 197, 72 * ease(t, 166.22, 167.24))
    label = cue_label(t)
    if t < 171:
        alpha *= ease(t, 166.24, 166.88)
        count, noun = label.split()
        word(out, count, x, 438, 189, "display", GOLD, alpha)
        word(out, noun, x, 608, 88, "book", PEARL, alpha)
        return
    first, last = (part.strip() for part in label.split("·"))
    word(out, first, x, 387, 109 if t >= 189 else 127, "display", GOLD, alpha)
    if t >= 189:
        word(out, "Across all waits", x, 503, 45, "italic", ICE, alpha)
        word(out, last, x, 583, 67, "book", PEARL, alpha * ease(t, 189.55, 190.56))
        guide(out, t)
        return
    word(out, "Minimum wait", x, 505, 49, "italic", ICE, alpha)
    when = 173.86 if t < 177 else 179.42 if t < 182 else 185.26
    f = alpha * ease(t, when, when + 0.66)
    width = round(132 * f)
    if width:
        pygame.draw.line(out, "#698697", (x - width, 579), (x + width, 579), 1)
    word(out, last, x, 680, 91, "book", PEARL, f)
    if 182 <= t < 189:
        for i, (text, tint, at) in enumerate(
            (("Both breeding", GOLD, 185.88), ("Lone hunter", CORAL, 186.72))
        ):
            a = alpha * ease(t, at, at + 0.45)
            y = 802 + 66 * i
            circle(out, (119, y), 14 * a, tint, 3)
            word(out, text, 155, y, 42, "book", tint, a, "midleft")


class Coves:
    def __init__(self):
        self.data = census()
        self.final = {}
        for seed in SEEDS:
            self.final[seed] = tuple(self.data[name, 1800][seed][1] for name in WAITS)
        if any(self.data[name, 1800][seed][0] for name in WAITS for seed in SEEDS):
            raise ValueError("A hunter survived the last census")
        if any(REEFS[name].founders != FOUNDERS for name in WAITS):
            raise ValueError("Founder counts differ across paired waits")

    def __call__(self, t):
        out = canvas(t)
        if t < 160:
            introduction(out, t)
        if 159 <= t < 166.9:
            school(out, t)
        if t < 166:
            return out
        heading(out, t)
        low, high, phase = samples(t)
        strength = linger(t, 185.88, 189, 0.45)
        reveal = ease(t, 190.16, 191.24)
        for i, seed in enumerate(SEEDS):
            x, y = slot(i)
            row, col = divmod(i, 6)
            enter = 166.22 + 0.088 * col + 0.052 * row
            appear = ease(t, enter, enter + 0.78)
            if t >= 190.16:
                orb = glass()
                out.blit(orb, orb.get_rect(center=(x, y)))
                comparison(out, t, x, y, i, self.final[seed], reveal)
                continue
            before, after = self.data[low][seed], self.data[high][seed]
            if appear < 1:
                window(
                    out, x, y, i, t, EMPTY, after, ease(appear, 0.43, 0.98), appear, 0
                )
                continue
            window(out, x, y, i, t, before, after, phase, appear, strength)
            if 185.88 < t < 189 and after[0] and after[1]:
                pair = after[2]
                at = 185.97 if pair else 186.72
                power = linger(t, at, 189, 0.45)
                hue = GOLD if pair else CORAL
                if power and not pair:
                    circle(out, (x, y), 98, color("#163747", hue, power), 4)
                ripple(out, (x, y), t - at, 106, hue, 0.97)
        return out
