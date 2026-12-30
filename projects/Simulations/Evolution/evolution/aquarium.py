from cmath import phase, rect
from functools import lru_cache
from math import cos, sin

import pygame

from . import constants as c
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


class Aquarium:
    def __init__(self, size):
        self.size = size
        self.scale = size[0] / c.WIDTH
        self.water = Water(size)
        self.before = {}

    def advance(self, world):
        self.before = {f.uid: (f.pos, f.angle, f.stroke) for f in world.fish}
        world.step()

    def screen(self, pos):
        return round(pos.real * self.scale), round(pos.imag * self.scale)

    def draw(self, surface, world, fraction=1, selected=None, energy=False, focus=None):
        time = max(0, world.tick - 1 + fraction) / c.HZ
        self.water.draw(surface, time)
        for pos, tick in world.algae.items():
            factor = 1 if not tick else min(1, (world.tick - tick + fraction) * 0.28)
            r = round(self.scale * (3.45 + 0.85 * sin(pos.real)) * factor)
            leaf = rosette(r)
            surface.blit(leaf, leaf.get_rect(center=self.screen(pos)))
        for event in reversed(world.events):
            age = time - event.tick / c.HZ
            if age > 1:
                break
            if age < 0:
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
            pos, angle, stroke = self.before.get(f.uid, (f.pos, f.angle, f.stroke))
            pos += (f.pos - pos) * fraction
            angle += phase(rect(1, f.angle - angle)) * fraction
            stroke += (f.stroke - stroke) * fraction
            length = f.genes.length * self.scale
            x, y = self.screen(pos)
            if selected == f.uid or focus == f.kind:
                pygame.draw.aacircle(
                    surface,
                    WHITE if selected == f.uid else c.COLORS[f.kind],
                    (x, y),
                    round(length * 0.63 + 4),
                    1,
                )
            draw_swimmer(
                surface, f.kind, (x, y), angle, length, f.genes.streamline, stroke
            )
            if energy or selected == f.uid:
                width = round(24 * self.scale)
                track = pygame.Rect(
                    x - width // 2,
                    y + length * 0.52 + 6,
                    width,
                    max(3, round(3 * self.scale)),
                )
                pygame.draw.rect(surface, "#11242e", track, border_radius=2)
                track.width = round(width * f.reserve)
                pygame.draw.rect(
                    surface,
                    MINT if f.reserve > 0.28 else "#ff8b74",
                    track,
                    border_radius=2,
                )
