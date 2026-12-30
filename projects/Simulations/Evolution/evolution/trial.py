from pathlib import Path

import pygame

from . import constants as c
from .graphics import DIM, MINT, label, veil
from .physics import Body
from .record import encode
from .swimmers import draw_swimmer
from .water import Water

SIZE = (1920, 1080)
FPS = 30
SECONDS = 10


def frames():
    surface = pygame.Surface(SIZE)
    water = Water(SIZE)
    bodies = [Body(g, 0j) for g in c.ARCHETYPES]
    for frame in range(FPS * SECONDS):
        seconds = frame / FPS
        water.draw(surface, seconds)
        veil(surface, 76)
        label(surface, "01    /    MOVEMENT", 124, 96, 23, MINT, mono=True, bold=True)
        label(surface, "Equal effort, different bodies", 122, 161, 52, bold=True)
        label(
            surface, f"{seconds:05.2f} s", 1792, 158, 34, mono=True, anchor="midright"
        )
        for index in range(5):
            x = 432 + 300 * index
            pygame.draw.line(surface, "#245361", (x, 257), (x, 931))
            label(
                surface, str(250 * index), x, 965, 22, DIM, anchor="center", mono=True
            )
        label(surface, "Distance", 124, 965, 22, DIM)
        for i, body in enumerate(bodies):
            if frame % 3 == 0:
                body.swim(1, 1)
            offset = (2 - frame % 3) / FPS
            x = 432 + (body.pos.real - body.speed * offset) * 1.2
            y = 321 + i * 135
            color = c.COLORS[i]
            label(surface, c.NAMES[i], 124, y - 18, 30, color, bold=True)
            label(
                surface, f"{body.speed:5.1f} units/s", 124, y + 23, 21, DIM, mono=True
            )
            pygame.draw.line(surface, "#244653", (432, y), (1754, y))
            pygame.draw.line(surface, color, (432, y), (x, y), 3)
            draw_swimmer(
                surface,
                i,
                (x, y),
                0,
                body.genes.length * 2.45,
                body.genes.streamline,
                body.stroke - offset * (3 + 3.4 * body.speed / body.genes.length),
            )
        yield surface


if __name__ == "__main__":
    encode(Path("shots/01-movement.mp4"), frames(), FPS, SIZE)
