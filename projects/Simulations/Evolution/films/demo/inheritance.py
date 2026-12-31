"""One family, drawn from the actual pedigree of the default reef."""

from math import cos, pi, sin, tau

import pygame
from evolution import constants as c
from evolution.physics import top_speed
from films.predators.camera import ramp

from .layout import (
    GOLD,
    INK,
    MUTE,
    PAPER,
    PEARL,
    TEAL,
    arc,
    circle,
    color,
    ease,
    fade,
    fish,
    ground,
    linger,
    mix,
    ribbon,
    ripple,
    rise,
    swoop,
    word,
)
from .reef import Reef, heading_line

PARENTS = (77, 73)
CHILD = 200
BIRTH = 10.72


def gauge(cam, t, uid, index):
    frame = cam.frame
    opacity = linger(t, 3.54, 12.15, 0.66)
    if not opacity:
        return
    q = cam.world.pedigree[uid]
    value = (
        cam.energy(uid)
        if cam.world.tick < 54 or t > BIRTH + 0.54
        else q.reserve + c.DONATION * (1 - ease(t, BIRTH, BIRTH + 0.54))
    )
    x = 384 + 1152 * index
    y = 540
    opening = opacity
    r = 136 * opening
    circle(frame, (x, y), r, "#355466", 4)
    arc(frame, (x, y), r, value * opening, GOLD, 7)
    a = c.COURTSHIP_RESERVE * tau - pi / 2
    pygame.draw.line(
        frame,
        PEARL,
        (x + cos(a) * (r - 14), y + sin(a) * (r - 14)),
        (x + cos(a) * (r + 14), y + sin(a) * (r + 14)),
        4,
    )
    word(frame, f"{round(value * 100)}%", x, y, 68, "book", PEARL, opacity)
    word(frame, f"Lance {uid}", x, y + 200, 39, "italic", PEARL, opacity)
    origin = (x + (153 if not index else -153), y)
    heading_line(frame, origin, cam.xy(uid), opening, "#9ac2c5")
    if BIRTH - 0.75 <= t < BIRTH + 0.51:
        end = cam.xy(CHILD) if t >= BIRTH else cam.xy(uid)
        for k in range(17):
            progress = ease(t, BIRTH - 0.72 + k * 0.023, BIRTH + 0.07 + k * 0.023)
            if 0 < progress < 1:
                pos = swoop(origin, end, progress, (0, (k - 8) * 6))
                circle(frame, pos, 5 * sin(pi * progress), GOLD)


def path(frame, start, end, t, at, fade_out, tint):
    amount = ease(t, at, at + 1.93)
    if amount <= 0 or fade_out >= 1:
        return
    ribbon(frame, start, end, fade_out, amount, color(PAPER, tint, 0.5), 1)
    for k in range(14):
        progress = ease(t, at + k * 0.09, at + 0.99 + k * 0.09)
        if fade_out < progress < 1:
            point = ribbon(
                frame, start, end, max(fade_out, progress - 0.017), progress, tint, 2
            )
            if point:
                circle(frame, point, 4, tint)


def diagram(cam, t):
    frame = cam.frame
    frame.blit(ground(True), (0, 0))
    family = [cam.world.pedigree[uid] for uid in (*PARENTS, CHILD)]
    travel = ease(t, 19.5, 21.5)
    trial = ease(t, 21.4, 24.3)
    split = ease(t, 13, 14.53)
    if not trial:
        leave = ease(t, 19, 20.18)
        path(frame, (556, 298), (1250, 482), t, 13.43, leave, TEAL)
        path(frame, (556, 338), (1250, 522), t, 13.86, leave, TEAL)
        path(frame, (556, 769), (1250, 594), t, 15.15, leave, "#b1502d")
        rise(
            frame,
            "Fins & tail",
            947,
            303,
            46,
            t,
            14.2,
            19.52,
            style="italic",
            tint=TEAL,
        )
        rise(
            frame,
            "Body depth",
            947,
            774,
            46,
            t,
            15.72,
            19.52,
            style="italic",
            tint="#a74931",
        )
        if t >= 16.28:
            depth = mix(
                family[1].genes.depth, family[-1].genes.depth, ease(t, 17.4, 18.42)
            )
            alpha = linger(t, 16.3, 19.68, 0.37)
            word(frame, f"{depth:.3f}", 947, 844, 37, "mono", INK, alpha)
            ripple(frame, (947, 682), t - 17.35, 87, "#c64c39")
    rise(frame, "Top speed", 252, 94, 64, t, 20.62, 25.9, style="display")
    rise(
        frame,
        "units per second",
        1650,
        105,
        34,
        t,
        20.62,
        25.9,
        style="italic",
        tint=MUTE,
    )
    for j, f in enumerate(family):
        child = j == 2
        speed = top_speed(f.genes)
        start = ((345, 322), (345, 804), (1510, 544))[j]
        end = (475 + 5.53 * speed * trial, 304 + j * 292)
        x, y = swoop(start, end, travel, (0, (14, -48, 112)[j]))
        size = mix(398, 283, travel)
        off = 1 if child else split
        if not child:
            x -= 700 * (1 - off)
        else:
            size = mix(747, size, split)
            x = mix(960, x, split)
        if travel > 0.01:
            amount = ease(t, 21.12, 21.88)
            pygame.draw.line(
                frame,
                color(PAPER, "#bac8c5", amount),
                (320, round(y)),
                (1560, round(y)),
                1,
            )
            if trial:
                pygame.draw.line(
                    frame,
                    TEAL if child else "#aac0bd",
                    (320, round(y)),
                    (round(x), round(y)),
                    3,
                )
            word(
                frame, f"Lance {f.uid}", 192, y, 43, "book", INK, ease(t, 21.13, 21.57)
            )
            word(
                frame,
                f"{speed:.1f}",
                1723,
                y,
                60,
                "book",
                TEAL if child else INK,
                trial,
            )
        raw = f.genes
        if child and t < 18.45:
            raw = raw._replace(
                depth=mix(family[1].genes.depth, raw.depth, ease(t, 17.38, 18.42))
            )
        fish(
            frame,
            f.kind,
            x,
            y,
            size,
            t,
            0.014 * sin(t * 1.72 + j),
            raw,
            phase=t * 5.2 + j,
        )
        rise(
            frame,
            "Lance " + str(f.uid),
            x,
            y - 245 if child else y - 227,
            40,
            t,
            14.18,
            19.54,
            style="book",
            tint=INK,
        )
        if child:
            ripple(frame, (round(x), round(y)), t - 18.22, 244, "#c76d4b")
    fade(frame, 1 - ease(t, 12.96, 13.43), PAPER)
    fade(frame, ease(t, 25.48, 26))


class Offspring:
    def __init__(self):
        self.cam = Reef()

    def __call__(self, t):
        cam = self.cam
        if t >= 13:
            cam.seek(6.26)
            child = cam.world.pedigree[CHILD]
            if set(child.parents) != set(PARENTS) or child.changes != ("depth",):
                raise ValueError("Check the inheritance of Lance 200")
            diagram(cam, t)
            return cam.frame
        time = ramp(
            t,
            [
                (0, 3.85),
                (4.5, 4.7),
                (8.6, 5.25),
                (BIRTH, 5.4),
                (11.8, 5.77),
                (13, 6.26),
            ],
        )
        cam.seek(time)
        focus = (cam.pos(77) + cam.pos(73)) / 2
        weight = ease(t, BIRTH, 12.62)
        if t >= BIRTH:
            focus = mix(focus, cam.pos(CHILD), weight)
        zoom = (
            2.95
            + 2.21 * ease(t, 0.35, 6.85)
            + 1.55 * ease(t, 6.6, 10.72)
            + 6.39 * weight
        )
        cam.focus_on(focus, zoom)
        frame = cam.image(t, (77, 73, CHILD), 0.28 + 0.28 * linger(t, 3, 11.8, 0.89))
        for index, parent in enumerate(PARENTS):
            gauge(cam, t, parent, index)
        if t >= BIRTH:
            cam.flash(cam.pos(CHILD), t, BIRTH, 305, CHILD)
        if t > 11.84:
            fade(frame, ease(t, 12.48, 13), PAPER)
        else:
            fade(frame, 1 - ease(t, 0, 0.49))
        return frame
