"""Follow the fastest offspring and then pull back to the reef."""

from math import atan2, cos, sin

import pygame
from evolution.physics import top_speed
from films.demo.inheritance import CHILD, PARENTS
from films.demo.layout import (
    GOLD,
    PEARL,
    ease,
    fish,
    lay,
    linger,
    mix,
    ripple,
    swoop,
    word,
)
from films.demo.opening import Overture, formation
from films.demo.reef import Reef

from .design import canvas, cue_label


def family():
    reef = Reef()
    reef.seek(5.4)
    members = [reef.world.pedigree[uid] for uid in (*PARENTS, CHILD)]
    a, b, child = members
    if child.parents != PARENTS or child.changes != ("depth",):
        raise ValueError("The opening family changed")
    if min(
        top_speed(child.genes) - top_speed(f.genes) for f in (a, b)
    ) <= 0 or child.capacity >= min(a.capacity, b.capacity):
        raise ValueError("Check speed and reserves against the pedigree")
    return members


def race(out, t, members):
    push = ease(t, 0.4, 4.25)
    follow = ease(t, 3.42, 5.86)
    pull = ease(t, 7.24, 8.86)
    title = linger(t, 5.12, 8.0, 0.72)
    word(
        out, "Evolution Lab", 960, 223 + 32 * (1 - title), 149, "display", PEARL, title
    )
    for i, member in enumerate(members):
        young = i == 2
        y = (213, 869, 541)[i] + 8 * sin(t * 2 + i)
        velocity = top_speed(member.genes)
        x = (646 if not young else 449) + (velocity - 116) * 21 * push
        x -= follow * (360 if young else 0)
        if young:
            y += 86 * follow
        else:
            y += (1 if i else -1) * 668 * follow
        size = mix(420, 794 if young else 715, follow)
        if young:
            size *= 1 - pull
            x = mix(x, 960, pull)
            y = mix(y, 500, pull)
        if size < 2:
            continue
        if not pull:
            for j in range(5):
                offset = 48 * (j - 2)
                u = x - size * 0.47
                w = 119 + 86 * sin(t * 6 - j)
                v = y + offset + sin(j + t * 5) * 13
                pygame.draw.aaline(
                    out, "#3d687d", (u - w, v), (u, v + 12 * sin(t * 6 - j))
                )
        fish(
            out,
            member.kind,
            x,
            y,
            size,
            t,
            0.033 * sin(t * 2 + i),
            member.genes,
            phase=t * 5.2 + i,
        )
        if t < 4.2:
            word(
                out,
                "Offspring" if young else "Parent",
                x + 280,
                y - 10,
                47,
                "italic",
                GOLD if young else PEARL,
                1 - ease(t, 2.45, 3.35),
                "midleft",
            )
        if young:
            ripple(out, (x, y), t - 3.85, 299, "#ffcca5", 1.24)


class Opening:
    def __init__(self):
        self.opening = Overture()
        self.family = family()

    def __call__(self, t):
        old = self.opening
        if t >= 14.5:
            return old.closeup(mix(13.5, 17.4, (t - 14.5) / 1.5))
        out = canvas(t)
        if t < 8.86:
            race(out, t, self.family)
        if t < 8:
            return out
        dive = ease(t, 12.76, 14.48)
        if dive:
            background = old.cam.frame
            old.cam.tank.water.draw(
                background, 13.5 + t - 14.5, window=old.cam.tank.camera.window
            )
            old.cam.tank.draw_food(background, old.cam.world, 1)
            background.fill((217, 217, 217), special_flags=pygame.BLEND_RGB_MULT)
            lay(out, background, dive)
        word(
            out, cue_label(t), 960, 959, 69, "display", PEARL, linger(t, 8, 12.75, 0.46)
        )
        for f, (_, cluster, target, end, r) in zip(old.members, old.paths, strict=True):
            amount = ease(t, 8.05 + 0.47 * r, 9.55 + 0.47 * r)
            if amount < 0.02:
                continue
            b = ease(t, 9.82 + r * 0.44, 11.67 + r * 0.44)
            d = ease(t, 12.42 + r * 0.32, 14.08 + r * 0.4)
            pulse = formation(target, t - 1.08)
            pos = swoop(
                (960, 500), cluster, amount, (112 * cos(9 * r), 185 * sin(17 * r))
            )
            x, y = swoop(pos, pulse, b, (111 * cos(19 * r), 140 * sin(15 * r)))
            x, y = swoop((x, y), end, d, (99 * sin(r * 15), 162 * cos(r * 10)))
            size = mix((33, 76, 80, 48, 48)[f.kind], 55, b)
            size = mix(size, f.genes.length * old.cam.tank.scale, d)
            angle = mix(
                0.12 * sin(t * 4 + 10 * r), atan2(sin(f.angle), cos(f.angle)), d
            )
            fish(
                out,
                f.kind,
                x,
                y,
                size * amount,
                t,
                angle,
                f.genes,
                phase=mix(4 * t + 12 * r, f.stroke, d),
            )
        return out
