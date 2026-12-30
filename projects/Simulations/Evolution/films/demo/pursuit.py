"""An intercept, digestion and a controlled swimming-cost comparison."""

from math import exp, sin, tau

import pygame
from films.predators.camera import ramp

from .layout import (
    GOLD,
    PEARL,
    arc,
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
from .reef import Reef, heading_line, nameplate, ticks


def predict(hunter, prey):
    d = abs(prey.pos - hunter.pos)
    return prey.pos + prey.velocity * min(0.75, d / 110) * hunter.genes.cognition


def lead(frame, cam, t):
    observer, target = cam.world.pedigree[84], cam.world.pedigree[116]
    lock = cam.tank.screen(predict(observer, target))
    at = cam.xy(116)
    heading_line(frame, at, lock, ease(t, 4.14, 4.99), GOLD, solid=True)
    heading_line(frame, cam.xy(84), lock, ease(t, 4.65, 5.51), PEARL)
    strength = linger(t, 4.38, 6.14, 0.36)
    x, y = lock
    if strength:
        radius = round(34 + 40 * (1 - strength))
        for i in range(4):
            arc(frame, lock, radius, 0.14 * strength, GOLD, 3, tau * i / 4 + 0.17)
        circle(frame, lock, 4 * strength, PEARL)
        word(frame, "Aim point", x + 104, y, 46, "italic", GOLD, strength, "midleft")
        ripple(frame, lock, t - 4.68, 134, GOLD, 1.1)


def clock(frame, t, seconds):
    opacity = linger(t, 8.35, 12.95)
    pos = (394, 551)
    ticks(frame, pos, 245, opacity, "#c9e6de")
    arc(frame, pos, 217, ease(t, 8.35, 9.01) * (1 - seconds / 13), GOLD, 5)
    word(frame, f"{max(0, 13 - int(seconds))} s", *pos, 112, "display", PEARL, opacity)


def streamlines(frame, t, x, y):
    for k in range(-14, 15):
        if not k:
            continue
        row = y + k * 33
        for j in range(3):
            start = (k * 211 + j * 720 - t * (384 + 44 * sin(k + 3))) % 2160 - 146
            path = []
            for n in range(32):
                u = start + 6 * n
                displacement = exp(-(((u - x) / 346) ** 2))
                dy = sin(0.009 * u + t * 1.63 + k * 0.73) * 8
                dy += (1 if k > 0 else -1) * displacement * 127 * exp(-abs(k) * 0.15)
                path.append((u, row + dy))
            pygame.draw.aalines(frame, "#174053", False, path)
            pygame.draw.aalines(frame, "#367384", False, path[:5])
            circle(frame, path[0], 1.3, "#90d7df")


def drag(frame, t, genes):
    frame.blit(ground(False), (0, 0))
    x = 960 + 36 * sin(t * 1.8)
    y = 540 + 17 * sin(t * 2.6)
    leave = ease(t, 15.92, 17.92)
    y -= 232 * leave
    x += 200 * leave
    length = 848 - 306 * leave
    streamlines(frame, t, x, y)
    fish(frame, 1, x, y, length, t, 0, genes, phase=t * 5.2)
    a = linger(t, 13.04, 16.56)
    b = linger(t, 14.56, 16.66)
    if a:
        pole = (x - 331, y - 4)
        heading_line(frame, (x - 609, 780), pole, a, GOLD)
        word(frame, "Thrust", x - 624, 845, 61, "book", GOLD, a)
    if b:
        pole = (x + 133, y - 82)
        heading_line(frame, (x + 331, 242), pole, b, "#8adaff")
        word(frame, "Drag", x + 346, 186, 61, "book", "#8adaff", b)
    if leave:
        factor = ease(t, 17.34, 18.43)
        distance = 2**factor
        fish(
            frame,
            1,
            1130 + 50 * sin(t * 2.13) + 248 * factor,
            771,
            542 * ease(t, 16.91, 17.92),
            t,
            0.015,
            genes,
            phase=5.2 * t + 5.2 * (t - 17.35) * factor,
        )
        for j, (scale, yy) in enumerate(((1, 306), (distance, 771))):
            a = leave * ease(t, 16.51 + 0.43 * j, 17.17 + 0.43 * j)
            word(frame, f"{round(scale * 40)}", 218, yy - 28, 86, "display", PEARL, a)
            word(frame, "units / s", 218, yy + 58, 30, "sans", "#8eb9c4", a)
            word(
                frame,
                f"{scale**2:.1f}×" if 1 < scale < 2 else f"{round(scale**2)}×",
                522,
                yy - 28,
                86,
                "display",
                GOLD,
                a,
            )
            word(frame, "swim cost", 522, yy + 58, 30, "sans", "#d1b598", a)
            if a:
                pygame.draw.line(frame, "#304650", (384, yy + 111), (660, yy + 111), 5)
                pygame.draw.line(
                    frame,
                    GOLD,
                    (384, yy + 111),
                    (384 + round(69 * scale * scale * a), yy + 111),
                    5,
                )
    fade(frame, 1 - ease(t, 13, 13.39) + ease(t, 20.44, 21))


class Pursuit:
    def __init__(self):
        self.cam = Reef()

    def __call__(self, t):
        cam = self.cam
        if t >= 13:
            cam.seek(15.7)
            drag(cam.frame, t, cam.world.pedigree[84].genes)
            return cam.frame
        time = ramp(
            t,
            [
                (0, 0.8),
                (2.8, 1.52),
                (4.13, 1.9),
                (6.16, 1.9),
                (8.14, 2.7),
                (8.8, 2.85),
                (12.47, 15.7),
                (13, 15.7),
            ],
        )
        cam.seek(time)
        opening = 1 - ease(t, 2.2, 4.25)
        split = 1 - ease(t, 6.82, 8.63)
        focus = mix(cam.pos(84), cam.pos(116), (0.49 - 0.5 * opening) * split)
        zoom = 6.9 + 5.9 * opening + 2.42 * ease(t, 6.5, 8.4) - 3.16 * ease(t, 8.5, 10)
        cam.focus_on(
            focus,
            zoom,
            975 + 284 * opening + 266 * ease(t, 8.25, 9.17),
            489 - 45 * opening + 55 * ease(t, 7, 9),
        )
        frame = cam.image(
            t, (84, 116), 0.32 + 0.25 * linger(t, 4, 6.2), wakes=(84,) if t < 4 else ()
        )
        nameplate(frame, 1, t, 3.8, "Smaller fish")
        if 4.13 <= t <= 6.16:
            lead(frame, cam, t)
        if t >= 8.14:
            cam.flash(cam.pos(116), t, 8.14, 299, 84)
        if t > 8.34:
            gradient(frame, "left", 0.88 * ease(t, 8.3, 9))
            clock(frame, t, time - 2.7)
        fade(frame, 1 - ease(t, 0, 0.49) + ease(t, 12.57, 13))
        return frame
