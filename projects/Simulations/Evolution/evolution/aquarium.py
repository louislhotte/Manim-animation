from cmath import phase, rect
from functools import lru_cache
from math import cos, sin

import pygame

from . import constants as c
from .camera import Camera
from .graphics import MINT, WHITE
from .swimmers import draw_swimmer
from .water import Water


@lru_cache(maxsize=32)
def rosette(radius):
    r = max(2, radius)
    surface = pygame.Surface((8 * r, 8 * r), pygame.SRCALPHA)
    center = (4 * r, 4 * r)
    for k in range(4 * r, r, -1):
        pygame.draw.circle(
            surface, (126, 255, 124, round(46 * (1 - k / (4 * r)) ** 2)), center, k
        )
    for i in range(3):
        angle = i * 2.094
        x, y = center
        pygame.draw.circle(
            surface,
            ("#7bca53", "#c4ef79", "#92db61")[i],
            (x + 0.63 * r * cos(angle), y + 0.63 * r * sin(angle)),
            max(1, r * 0.59),
        )
    pygame.draw.circle(surface, "#e7ffab", center, max(1, r * 0.4))
    return surface


@lru_cache(maxsize=32)
def plankton(radius):
    r = max(2, radius)
    surface = pygame.Surface((8 * r, 8 * r), pygame.SRCALPHA)
    center = (4 * r, 4 * r)
    for k in range(4 * r, r, -1):
        pygame.draw.circle(
            surface, (65, 190, 255, round(56 * (1 - k / (4 * r)) ** 2)), center, k
        )
    pygame.draw.circle(surface, "#47bdde", center, r)
    pygame.draw.circle(surface, "#dcffff", center, max(1, r * 0.48))
    pygame.draw.circle(
        surface, "#a4efff", (round(5.3 * r), round(2.85 * r)), max(1, r * 0.35)
    )
    return surface


class Aquarium:
    def __init__(self, size, map_scale=c.MAP_SCALE):
        self.size = size
        self.camera = Camera(size, map_scale)
        self.water = Water(size)
        self.before = {}

    def advance(self, world):
        self.before = {f.uid: (f.pos, f.angle, f.stroke) for f in world.fish}
        world.step()

    @property
    def scale(self):
        return self.camera.scale

    def screen(self, pos):
        return self.camera.screen(pos)

    def pose(self, fish, fraction):
        pos, angle, stroke = self.before.get(
            fish.uid, (fish.pos, fish.angle, fish.stroke)
        )
        return (
            pos + (fish.pos - pos) * fraction,
            angle + phase(rect(1, fish.angle - angle)) * fraction,
            stroke + (fish.stroke - stroke) * fraction,
        )

    def draw_food(self, surface, world, fraction):
        scale = self.scale
        for items, sprite in ((world.algae, rosette), (world.plankton, plankton)):
            for pos, tick in items.items():
                if self.camera.zoom > 1 and not self.camera.visible(pos, 12):
                    continue
                growth = (
                    min(1, (world.tick - tick + fraction) * 0.28) if tick > 0 else 1
                )
                r = round(scale * (3.45 + 0.85 * sin(pos.real)) * growth)
                leaf = sprite(r)
                surface.blit(leaf, leaf.get_rect(center=self.screen(pos)))

    def draw(self, surface, world, fraction=1, selected=None, energy=False, focus=None):
        time = max(0, world.tick - 1 + fraction) / c.HZ
        self.camera.map_scale = world.settings.map_scale
        self.water.draw(surface, time, window=self.camera.window)
        self.draw_food(surface, world, fraction)
        for event in reversed(world.events):
            age = time - event.tick / c.HZ
            if age > 1:
                break
            if age < 0 or not self.camera.visible(event.pos, 50):
                continue
            color = {"caught": c.COLORS[c.HUNTER], "born": WHITE, "fed": "#ceff84"}.get(
                event.action, "#9cb6cf"
            )
            lifetime = 0.38 if event.action == "fed" else 1
            if age < lifetime:
                t = age / lifetime
                radius = round(
                    self.scale
                    * ((6 + 13 * t) if event.action == "fed" else (12 + 36 * t))
                )
                ring = pygame.Surface((2 * radius + 4,) * 2, pygame.SRCALPHA)
                pygame.draw.circle(
                    ring,
                    (*pygame.Color(color)[:3], round(215 * (1 - t))),
                    (radius + 2,) * 2,
                    radius,
                    max(1, round(self.scale * 1.6)),
                )
                surface.blit(ring, ring.get_rect(center=self.screen(event.pos)))
        for f in world.fish:
            pos, angle, stroke = self.pose(f, fraction)
            if self.camera.zoom > 1 and not self.camera.visible(pos, f.genes.length):
                continue
            length = f.genes.length * self.scale
            x, y = self.screen(pos)
            if selected == f.uid or focus == f.kind:
                pygame.draw.aacircle(
                    surface,
                    WHITE if selected == f.uid else c.COLORS[f.kind],
                    (x, y),
                    round(length * 0.71 + 4),
                    1,
                )
            draw_swimmer(
                surface,
                f.kind,
                (x, y),
                angle,
                length,
                f.genes.streamline,
                stroke,
                genes=f.genes,
            )
            if energy or selected == f.uid:
                width = max(18, min(96, round(24 * self.scale)))
                track = pygame.Rect(
                    x - width // 2,
                    y + length * 0.64 + 6,
                    width,
                    max(3, min(8, round(3 * self.scale))),
                )
                pygame.draw.rect(surface, "#11242e", track, border_radius=2)
                track.width = round(width * f.reserve)
                pygame.draw.rect(
                    surface,
                    MINT if f.reserve > 0.28 else "#ff8b74",
                    track,
                    border_radius=2,
                )
