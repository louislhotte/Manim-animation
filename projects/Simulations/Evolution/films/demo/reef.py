"""Direct a moving camera without changing a swimmer's decisions."""

from math import atan2, cos, sin, tau

import pygame
from evolution import constants as c
from evolution.aquarium import plankton, rosette
from films.predators.camera import Camera, Lens, blur

from . import SIZE, WIDTH
from .layout import (
    GOLD,
    PEARL,
    arc,
    circle,
    ease,
    fish,
    gradient,
    lay,
    mix,
    ripple,
    word,
)


def nameplate(frame, kind, t, until, diet, *, right=False):
    reveal = ease(t, 0.06, 0.79)
    alpha = reveal * (1 - ease(t, until - 0.56, until))
    if alpha <= 0:
        return
    gradient(frame, "right" if right else "left", alpha)
    x = 1764 - 40 * (reveal - 1) if right else 156 + 40 * (reveal - 1)
    anchor = "midright" if right else "midleft"
    word(frame, c.NAMES[kind], x, 485, 141, "display", PEARL, alpha, anchor)
    second = alpha * ease(t, 0.41, 1.14)
    origin = x - 25 if right else x + 25
    if kind == c.HUNTER:
        if second > 0:
            fish(frame, 0, origin, 626, 57 * second, t, 0.04)
    else:
        sprite = (plankton if kind == c.FILTER else rosette)(20)
        lay(frame, sprite, second, sprite.get_rect(center=(origin, 626)))
    word(
        frame,
        diet,
        x + (-74 if right else 74),
        626,
        41,
        "book",
        c.COLORS[kind],
        second,
        anchor,
    )


def heading_line(frame, p, q, progress, tint, *, solid=False):
    span = abs(complex(*p) - complex(*q))
    if span < 8 or progress <= 0:
        return
    u = atan2(q[1] - p[1], q[0] - p[0])

    def at(f):
        return mix(p[0], q[0], f), mix(p[1], q[1], f)

    if solid:
        pygame.draw.line(frame, tint, p, at(progress), 2)
        pygame.draw.aaline(frame, tint, p, at(progress))
    else:
        n = max(1, round(span / 19))
        for i in range(n):
            if (i + 0.5) / n <= progress:
                pygame.draw.aaline(frame, tint, at(i / n), at((i + 0.5) / n))
    if progress > 0.98 and solid:
        pygame.draw.polygon(
            frame,
            tint,
            [q]
            + [(q[0] - 17 * cos(u + a), q[1] - 17 * sin(u + a)) for a in (-0.38, 0.38)],
        )


class Reef(Camera):
    """Render a recorded event through a lens centred in screen coordinates."""

    def __init__(self, reef="baseline", seed=17):
        super().__init__(reef, seed)
        self.lens = Lens()
        self.frame = pygame.Surface(SIZE)
        self.history = {}

    def focus_on(self, pos, zoom, x=960, y=540):
        scale = zoom * WIDTH / self.world.width
        self.tank.camera.zoom = zoom
        self.tank.camera.frame(pos - complex(x - 960, y - 540) / scale)

    def xy(self, uid):
        return self.tank.screen(self.pos(uid))

    def trail(self, uid, now):
        points = self.history.setdefault(uid, [])
        points.append((now, self.pos(uid)))
        while points and now - points[0][0] > 0.82:
            points.pop(0)
        if len(points) < 4:
            return
        tone = self.world.pedigree[uid].kind
        for sample in points[::3]:
            age = now - sample[0]
            x, y = self.tank.screen(sample[1])
            r = (1 - age / 0.83) * 3.2
            if r > 0 and 0 < x < 1920 and 0 < y < 1080:
                circle(self.frame, (x, y), r, c.COLORS[tone])

    def image(
        self, t, subjects=(), shade=0.23, *, targets=(), haze=500, front=0.85, wakes=()
    ):
        tank = self.tank
        frame = self.frame
        tank.water.draw(frame, t, window=tank.camera.window)
        tank.draw_food(frame, self.world, self.amount)
        cast = []
        bodies = self.visible if self.amount < 1 else self.world.fish
        for swimmer in bodies:
            pos, angle, stroke = tank.pose(swimmer, self.amount)
            if not tank.camera.visible(pos, swimmer.genes.length):
                continue
            args = (
                swimmer.kind,
                *tank.screen(pos),
                swimmer.genes.length * tank.scale,
                t,
                angle,
                swimmer.genes,
                stroke,
            )
            if swimmer.uid in subjects:
                cast.append(args)
            else:
                fish(frame, *args, detailed=not subjects)
        if subjects and haze:
            blur(frame, haze)
        frame.fill((round(255 * (1 - shade)),) * 3, special_flags=pygame.BLEND_RGB_MULT)
        for pos, resource in targets:
            px = tank.screen(pos)
            sprite = (plankton if resource == "plankton" else rosette)(
                round(3.55 * tank.scale)
            )
            sprite.set_alpha(255)
            frame.blit(sprite, sprite.get_rect(center=px))
        for uid in wakes:
            self.trail(uid, t)
        for args in cast:
            fish(frame, *args)
        self.lens.finish(frame, t, self, front)
        return frame

    def flash(self, world_point, t, when, radius, seed=1):
        age = t - when
        center = self.tank.screen(world_point)
        self.lens.fx.burst(self.frame, center, radius, age, seed=seed)
        ripple(self.frame, center, age, round(radius * 0.64), seconds=0.72)

    def feed(self, t, who, at, food, what, zoom, x, y=540):
        self.focus_on(self.pos(who), zoom, x, y)
        focus = (food, what)
        frame = self.image(t, (who,), targets=(focus,) if t < at else (), shade=0.25)
        if t < at and t > at - 1.6:
            px = self.tank.screen(food)
            arc(frame, px, round(zoom * 4 + 10), ease(t, at - 1.6, at - 0.14), PEARL, 1)
        if t >= at:
            self.flash(food, t, at, 148, who)
        return frame


def ticks(frame, pos, r, opacity, tint=GOLD):
    if opacity < 0.01:
        return
    radius = round(r + 12)
    layer = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for i in range(60):
        length = 16 if i % 5 == 0 else 6
        a = i * tau / 60
        pygame.draw.aaline(
            layer,
            tint,
            (radius + r * cos(a), radius + r * sin(a)),
            (radius + (r - length) * cos(a), radius + (r - length) * sin(a)),
        )
    lay(frame, layer, opacity, layer.get_rect(center=pos))
