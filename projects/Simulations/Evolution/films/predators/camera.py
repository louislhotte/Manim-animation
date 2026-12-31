"""Camera, focus and time interpolation for recorded reef events."""

from dataclasses import replace
from functools import lru_cache
from math import cos, exp, sin, tau

import pygame
from evolution import constants as c
from evolution.aquarium import Aquarium
from evolution.ecology import REEFS
from evolution.simulation import World
from evolution.swimmers import draw_swimmer
from films.foreground import Foreground
from films.kit import SIZE
from films.ocean_fx import OceanFX


def mix(a, b, amount):
    return a + (b - a) * amount


def ramp(t, keys):
    """Continuous time remap, with a different playback rate between each beat."""
    for (a, lo), (b, hi) in zip(keys, keys[1:], strict=False):
        if t < b:
            return mix(lo, hi, max(0, (t - a) / (b - a)))
    return keys[-1][1]


def blur(frame, width=480):
    small = pygame.transform.smoothscale(frame, (width, width * 9 // 16))
    pygame.transform.smoothscale(small, SIZE, frame)


def dim(surface, factor):
    if factor <= 0:
        return
    value = max(0, 255 - round(factor * 255))
    surface.fill((value, value, value), special_flags=pygame.BLEND_RGB_MULT)


@lru_cache(maxsize=32)
def face(size, title):
    pygame.font.init()
    family = (
        "baskerville,georgia,dejavuserif"
        if title
        else "avenirnext,helveticaneue,dejavusans"
    )
    return pygame.font.SysFont(family, size, bold=not title)


def ink(frame, words, center, size, alpha=1, color="#fff4dd", *, title=False):
    if alpha <= 0:
        return
    glyph = face(size, title).render(str(words), True, color)
    shade = face(size, title).render(str(words), True, "#021923")
    glyph.set_alpha(round(255 * min(1, alpha)))
    shade.set_alpha(round(174 * min(1, alpha)))
    rect = glyph.get_rect(center=center)
    frame.blit(shade, rect.move(0, 3))
    frame.blit(glyph, rect)


def meter(frame, fraction, alpha, center=(960, 850)):
    if alpha <= 0:
        return
    layer = pygame.Surface((500, 115), pygame.SRCALPHA)
    width = 370
    left = (500 - width) // 2
    length = round(width * fraction)
    color = "#ffc27f" if fraction > 0.15 else "#ff6d68"
    pygame.draw.rect(
        layer, (1, 25, 40, 215), (left - 4, 83, width + 8, 15), border_radius=8
    )
    pygame.draw.rect(layer, (105, 158, 165, 155), (left, 87, width, 7), border_radius=4)
    if length:
        pygame.draw.rect(layer, color, (left, 87, length, 7), border_radius=4)
        pygame.draw.aacircle(layer, "#fff8df", (left + length, 90), 6)
    ink(layer, f"{round(fraction * 100)}%", (250, 44), 52, color=color)
    layer.set_alpha(round(255 * alpha))
    frame.blit(layer, layer.get_rect(center=center))


def icon(frame, kind, pos, length, angle, stroke, genes=None):
    genes = genes or c.ARCHETYPES[kind]
    draw_swimmer(frame, kind, pos, angle, length, genes.streamline, stroke, genes=genes)


class Camera:
    def __init__(self, reef, seed):
        self.world = World(replace(REEFS[reef], seed=seed))
        self.tank = Aquarium(SIZE, self.world.settings.map_scale)
        self.focus = None
        self.visible = self.world.fish
        self.before = {}
        self.amount = 1

    def seek(self, seconds):
        instant = round(seconds * c.HZ, 8)
        if instant < self.world.tick - 1:
            raise ValueError("Replays move forward in simulation time")
        while self.world.tick + 1 < instant:
            self.world.step()
        if self.world.tick < instant:
            self.visible = self.world.fish.copy()
            self.before = {f.uid: f.reserve for f in self.visible}
            self.tank.advance(self.world)
        self.amount = 1 + instant - self.world.tick

    def pos(self, uid):
        return self.tank.pose(self.world.pedigree[uid], self.amount)[0]

    def energy(self, uid):
        current = self.world.pedigree[uid].reserve
        before = self.before.get(uid, current)
        if current - before > 0.1 and self.amount < 1:
            return before
        return mix(before, current, self.amount)

    def follow(self, target, zoom, smoothing=0.18):
        self.focus = (
            target if self.focus is None else mix(self.focus, target, smoothing)
        )
        self.tank.camera.frame(self.focus, zoom)

    def draw(self, frame, t, subjects=(), shade=0.14):
        tank = self.tank
        tank.water.draw(frame, t, window=tank.camera.window)
        tank.draw_food(frame, self.world, self.amount)
        cast = []
        bodies = self.visible if self.amount < 1 else self.world.fish
        for fish in bodies:
            pos, angle, stroke = tank.pose(fish, self.amount)
            if not tank.camera.visible(pos, fish.genes.length):
                continue
            args = (
                fish.kind,
                tank.screen(pos),
                fish.genes.length * tank.scale,
                angle,
                stroke,
                fish.genes,
            )
            if fish.uid in subjects:
                cast.append(args)
            else:
                icon(frame, *args)
        if subjects:
            blur(frame, 540)
        dim(frame, shade)
        for args in cast:
            icon(frame, *args)


class Lens:
    def __init__(self):
        self.fx = OceanFX(SIZE)
        self.front = Foreground(SIZE)

    def finish(self, frame, t, shot, power=1):
        camera = shot.tank.camera
        self.fx.draw(frame, t, camera=camera, intensity=power)
        self.front.draw(frame, t, camera=camera, intensity=power)

    def scatter(self, frame, center, age):
        if not 0 <= age < 2.6:
            return
        for i in range(120):
            a = i * 2.39996
            speed = (1 - exp(-1.9 * age)) * (40 + 147 * (i % 9) / 9)
            x = center[0] + (80 + speed) * cos(a) + 25 * age * sin(i)
            y = center[1] + (20 + speed) * sin(a) - age * (31 + 40 * (i % 7) / 7)
            r = (1 - age / 2.6) ** 1.4 * (3 + i % 6)
            if r > 0.75:
                pygame.draw.aacircle(
                    frame, ("#f58665", "#fbc57c", "#f87363")[i % 3], (x, y), r
                )


def arc(frame, amount, alpha):
    if alpha <= 0:
        return
    layer = pygame.Surface((518, 518), pygame.SRCALPHA)
    for count, color in ((1, "#335b72"), (amount, "#ffbd81")):
        n = max(1, round(count * 420))
        points = [
            (259 + 232 * sin(tau * count * i / n), 259 - 232 * cos(tau * count * i / n))
            for i in range(n + 1)
        ]
        pygame.draw.lines(layer, color, False, points, 11)
    layer.set_alpha(round(255 * alpha))
    frame.blit(layer, layer.get_rect(center=(960, 532)))
    ink(frame, f"{round(amount * 100)}%", (960, 532), 136, alpha)
