"""Connect the energy budget to the inheritance of swimming speed."""

from math import cos, pi, sin, tau

import pygame
from evolution import constants as c
from evolution.physics import top_speed
from films.demo.inheritance import CHILD, PARENTS, path
from films.demo.layout import (
    GOLD,
    PEARL,
    arc,
    circle,
    ease,
    fish,
    gradient,
    linger,
    mix,
    ripple,
    swoop,
    word,
)
from films.demo.pursuit import streamlines
from films.demo.reef import Reef, heading_line
from films.predators.camera import ramp

from .design import canvas, cue_label
from .opening import family

MINT = "#77f2cc"
WATER = "#9dc9dd"


def title(out, t, start, end):
    a = linger(t, start, end, 0.39)
    word(out, cue_label(t), 960, 122 + 16 * (1 - a), 76, "display", PEARL, a)


def cost(t, swimmer):
    out = canvas(t)
    upper = ease(t, 70.99, 72.07)
    speed = ease(t, 72.04, 73.72)
    x = 1030 + 31 * sin(1.7 * t) - upper * 30
    y = 565 - 196 * upper
    length = 791 - 320 * upper
    streamlines(out, t, x, y)
    fish(out, c.HUNTER, x, y, length, t, 0, swimmer.genes, phase=t * 5.2)
    if t < 72:
        title(out, t, 68, 72)
        for label, start, origin, target, tint in (
            ("Thrust", 68.28, (465, 829), (x - 310, y + 10), GOLD),
            ("Drag", 69.77, (1514, 327), (x + 114, y - 73), WATER),
        ):
            a = linger(t, start, 71.91, 0.54)
            if a:
                heading_line(out, origin, target, a, tint)
                word(out, label, origin[0], origin[1] - 48, 59, "italic", tint, a)
    else:
        title(out, t, 72, 76)
    if upper:
        u = 1000 + 278 * speed
        fish(
            out,
            c.HUNTER,
            u,
            778,
            471 * upper,
            t,
            0,
            swimmer.genes,
            phase=t * 5.2 + 5.2 * (t - 72) * speed,
        )
        for k, (yy, scale) in enumerate(((y, 1), (778, 1 + speed))):
            start = 375
            tint = GOLD if k else MINT
            word(out, "Swim cost", start, yy - 64, 45, "book", tint, upper, "midleft")
            pygame.draw.line(out, "#3d626e", (start, yy), (start + 352, yy), 7)
            pygame.draw.line(
                out, tint, (start, yy), (round(start + 88 * scale**2 * upper), yy), 7
            )
    return out


class Family:
    def __init__(self):
        self.adults = Reef()
        self.members = family()

    def pair(self, t):
        cam = self.adults
        instant = ramp(t, [(76, 3.85), (81, 4.7), (86, 5.25), (88.4, 5.4), (90, 6.18)])
        cam.seek(instant)
        follow = ease(t, 88.4, 90)
        p = (cam.pos(77) + cam.pos(73)) / 2
        if follow:
            p = mix(p, cam.pos(CHILD), follow)
        cam.focus_on(p, 3 + 3.45 * ease(t, 76.8, 84) + 4.8 * follow)
        out = cam.image(t, (*PARENTS, CHILD), 0.48)
        gradient(out, "top", 0.81)
        start, end = (76, 81) if t < 81 else (81, 86) if t < 86 else (86, 90)
        title(out, t, start, end)
        if t >= 88.4:
            cam.flash(cam.pos(CHILD), t, 88.4, 290, CHILD)
        for j, uid in enumerate(PARENTS):
            x, y = 384 + j * 1152, 545
            a = linger(t, 78.53, 89.94, 0.83)
            if not a:
                continue
            r = 145 * a
            transfer = ease(t, 88.4, 88.93)
            value = cam.energy(uid)
            if instant >= 5.4:
                value = cam.world.pedigree[uid].reserve + c.DONATION * (1 - transfer)
            circle(out, (x, y), r, "#527580", 6)
            arc(out, (x, y), r, value * a, GOLD, 9)
            theta = c.COURTSHIP_RESERVE * tau - pi / 2
            if t >= 80.77:
                pygame.draw.line(
                    out,
                    PEARL,
                    (x + cos(theta) * (r - 16), y + sin(theta) * (r - 16)),
                    (x + cos(theta) * (r + 16), y + sin(theta) * (r + 16)),
                    5,
                )
            word(out, "Parent", x, y, 45, "italic", PEARL, a)
            origin = (x + (-1 if j else 1) * 160, y)
            heading_line(out, origin, cam.xy(uid), a, WATER)
            if t >= 86:
                for i in range(19):
                    v = ease(t, 86.84 + i * 0.036, 88.38 + i * 0.036)
                    if 0 < v < 1:
                        point = swoop(
                            origin,
                            cam.xy(CHILD if t >= 88.4 else uid),
                            v,
                            (0, 7 * (i - 9)),
                        )
                        circle(out, point, 6 * sin(pi * v), GOLD)
        return out

    def diagram(self, t):
        out = canvas(t)
        a, b, child = self.members
        title(out, t, 90 if t < 95 else 95, 95 if t < 95 else 100)
        mutate = ease(t, 95.3, 96.7)
        focus = ease(t, 94.82, 97.3)
        birth = ease(t, 90.34, 91.76)
        depth = mix(b.genes.depth, child.genes.depth, mutate)
        genes = child.genes._replace(depth=depth)
        px = 360 - 720 * ease(t, 94.76, 96.5) - 203 * (1 - ease(t, 90.19, 91.14))
        for j, (f, text, tint) in enumerate(
            ((a, "Fins and tail", MINT), (b, "Body depth", GOLD))
        ):
            py = 365 + j * 426
            fish(out, f.kind, px, py, 397, t, 0, f.genes)
            label = linger(t, 90.79 + 0.86 * j, 95.31, 0.45)
            word(out, text, 766, py + (-29 if not j else 38), 49, "italic", tint, label)
            path(
                out,
                (522, py),
                (1232, 555),
                t,
                90.62 + j * 0.72,
                ease(t, 94.38, 95.32),
                tint,
            )
        x = mix(960, 1360, birth) - 140 * focus
        size = mix(698, 491, birth) + 231 * focus
        fish(out, child.kind, x, 555, size, t, 0, genes, phase=t * 5.2 + 2)
        ripple(out, (x, 555), t - 96.2, 356, GOLD, 1.28)
        alpha = linger(t, 96.38, 100, 0.60)
        if alpha:
            layer = pygame.Surface(out.get_size(), pygame.SRCALPHA)
            initial = child.genes._replace(depth=b.genes.depth)
            faster = top_speed(genes) / top_speed(initial)
            reserve = (1 + c.DEPTH_STORAGE * (depth - 0.5)) / (
                1 + c.DEPTH_STORAGE * (initial.depth - 0.5)
            )
            for j, (text, value, tint) in enumerate(
                (("Top speed", faster, MINT), ("Storage", reserve, GOLD))
            ):
                y = 405 + j * 287
                word(layer, text, 173, y - 61, 53, "book", tint, 1, "midleft")
                pygame.draw.line(layer, "#455f73", (174, y), (643, y), 5)
                pygame.draw.line(
                    layer, tint, (174, y), (174 + round(379 * value * alpha), y), 8
                )
                pygame.draw.line(layer, PEARL, (553, y - 16), (553, y + 16), 3)
            layer.set_alpha(round(255 * alpha))
            out.blit(layer, (0, 0))
        return out

    def __call__(self, t):
        if t < 76:
            return cost(t, self.members[0])
        if t < 90:
            return self.pair(t)
        return self.diagram(t)
