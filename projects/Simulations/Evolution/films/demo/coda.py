"""Revisit the five catches of the fast offspring and the end of its branch."""

from bisect import bisect_right
from math import exp

import numpy as np
import pygame
from evolution import constants as c
from films.predators.camera import ramp

from . import SIZE
from .inheritance import CHILD
from .layout import (
    GOLD,
    PEARL,
    circle,
    ease,
    fade,
    fish,
    gradient,
    ground,
    linger,
    mix,
    ripple,
    word,
)
from .reef import Reef

BITES = (
    (0.60, 74, 42),
    (1.24, 217, 136),
    (1.81, 362, 226),
    (2.31, 498, 212),
    (2.77, 670, 193),
)
EDIT = (0.92, 1.52, 2.06, 2.54)
DEATH = 5.41


def fragments(member, stroke, zoom):
    image = pygame.Surface((800, 800), pygame.SRCALPHA)
    fish(image, 1, 400, 400, zoom, 0, member.angle, member.genes, stroke)
    opacity = pygame.surfarray.pixels_alpha(image)
    points = np.argwhere(opacity > 150)
    rng = np.random.default_rng(200)
    xy = points[rng.choice(len(points), size=1470, replace=False)]
    rgb = pygame.surfarray.pixels3d(image)[xy[:, 0], xy[:, 1]]
    flow = rng.normal(size=xy.shape) * (91, 66) + (50, -81)
    radii = rng.uniform(2, 7, len(xy))
    return xy - 400, rgb.copy(), flow, radii


def drift(out, pos, age, particles):
    xy, rgb, flow, radii = particles
    release = 1 - exp(-age * 1.6)
    points = pos + xy + flow * (release + age * 0.72)
    points[:, 0] += np.sin(0.014 * points[:, 1] + 2.7 * age) * 49 * age
    opacity = np.clip(
        (1 - age / 3.5) * (0.87 + np.sin(radii * 7 + age * 2.7) * 0.13), 0, 1
    )
    tones = np.uint8(
        np.array([8, 17, 25]) + (rgb.astype(float) - [8, 17, 25]) * opacity[:, None]
    )
    for point, tint, size in zip(
        points.tolist(), tones.tolist(), (radii * opacity).tolist(), strict=True
    ):
        if size > 0.71:
            circle(out, point, size, tint)


class Return:
    def __init__(self):
        self.camera = Reef()
        self.frame = pygame.Surface(SIZE)
        self.particles = None

    def strikes(self, t):
        cam = self.camera
        j = bisect_right(EDIT, t)
        impact, tick, victim = BITES[j]
        at = tick / c.HZ + (t - impact) * (0.78 if t < impact else 0.34)
        cam.seek(at)
        p = cam.pos(CHILD)
        prey = cam.pos(victim)
        cam.focus_on(mix(p, prey, 0.28), 8.56 + (t - impact) * 1.85, 1050, 506)
        out = cam.image(t, (CHILD, victim), 0.45, haze=474, front=0.8)
        if t >= impact:
            animal = cam.world.pedigree[victim]
            if (
                animal.cause != "caught"
                or animal.died_at != tick
                or cam.world.pedigree[CHILD].hunt_from != tick + c.HZ * c.DIGEST_SECONDS
            ):
                raise ValueError(f"Missed catch at {tick}")
            cam.flash(prey, t, impact, 217, victim)
        gradient(out, "bottom", 0.94)
        word(out, "Lance 200", 960, 859, 60, "book", PEARL)
        for i, (beat, _, uid) in enumerate(BITES):
            center = (776 + i * 92, 952)
            if t < beat:
                circle(out, center, 14, "#7da1ab", 2)
            else:
                tone = c.COLORS[cam.world.pedigree[uid].kind]
                circle(out, center, 14, tone)
                ripple(out, center, t - beat, 42, tone, 0.52)
        fade(out, 1 - ease(t, 0, 0.24))
        return out

    def last(self, t):
        cam = self.camera
        instant = ramp(t, [(3.63, 75.92), (4.36, 77.66), (DEATH, 78.70), (9, 78.70)])
        cam.seek(instant)
        zoom = 10.76 - 0.87 * ease(t, 3.63, DEATH)
        cam.focus_on(cam.pos(CHILD), zoom, 1284)
        out = cam.image(t, (CHILD,), 0.61 + 0.28 * ease(t, 4.52, 6.45), front=0.49)
        gradient(out, "left", 0.95)
        member = cam.world.pedigree[CHILD]
        if t >= DEATH:
            if (
                member.cause != "starved"
                or member.broods
                or member.died_at != 787
                or member.hunt_from != 800
            ):
                raise ValueError("Check the last hunt of Lance 200")
            if self.particles is None:
                self.particles = fragments(
                    member, member.stroke, cam.tank.scale * member.genes.length
                )
            drift(out, cam.xy(CHILD), t - DEATH, self.particles)
        if t < DEATH + 0.42:
            alpha = linger(t, 3.57, DEATH + 0.42, 0.36)
            reserve = max(0, cam.energy(CHILD))
            word(out, "Energy", 352, 425, 54, "italic", PEARL, alpha)
            word(out, f"{reserve:.1%}", 352, 572, 120, "display", GOLD, alpha)
        a = linger(t, 5.75, 8.94, 0.66)
        word(out, "5 catches", 194, 447, 98, "book", PEARL, a, "midleft")
        word(
            out,
            "0 offspring",
            194,
            616,
            98,
            "book",
            GOLD,
            a * ease(t, 6.34, 6.95),
            "midleft",
        )
        fade(out, ease(t, 8.04, 8.86))
        return out

    def end(self, t):
        out = self.frame
        out.blit(ground(False), (0, 0))
        f = ease(t, 8.86, 9.81)
        word(out, "Evolution Lab", 960, 550 + (1 - f) * 34, 143, "display", PEARL, f)
        fade(out, ease(t, 11.19, 11.99), "#000000")
        return out

    def __call__(self, t):
        if t < 3.63:
            return self.strikes(t)
        if t < 8.86:
            return self.last(t)
        return self.end(t)
