from pathlib import Path

import pygame

from .aquarium import Aquarium
from .constants import HZ
from .graphics import DARK, DIM, MINT, WHITE, label
from .record import encode
from .simulation import Settings, World

SIZE = (1920, 1080)
FPS = 30


def banner(surface, title, stats):
    panel = pygame.Surface((1640, 88), pygame.SRCALPHA)
    pygame.draw.rect(
        panel, (*pygame.Color(DARK)[:3], 228), panel.get_rect(), border_radius=22
    )
    label(panel, title, 38, 44, 26, MINT, bold=True, mono=True)
    for i, (name, value, color) in enumerate(stats):
        x = 660 + 320 * i
        pygame.draw.line(panel, "#34505a", (x - 27, 24), (x - 27, 64))
        label(panel, name, x, 44, 25, DIM)
        label(
            panel,
            value,
            x + 250,
            44,
            29,
            color,
            mono=True,
            anchor="midright",
            bold=True,
        )
    surface.blit(panel, (140, 945))


def reef_frames(world, seconds, size=SIZE, fps=FPS, overlay=None, energy=False):
    surface = pygame.Surface(size)
    tank = Aquarium(size)
    for frame in range(seconds * fps):
        t = frame * HZ / fps
        while world.tick < t:
            tank.advance(world)
        fraction = t - world.tick + 1
        tank.draw(surface, world, fraction, energy=energy)
        if overlay:
            overlay(surface, world)
        yield surface


def food_web(surface, world):
    banner(
        surface,
        "02    /    THE FOOD WEB",
        [
            ("Alive", len(world.fish), WHITE),
            ("Algae", len(world.algae), "#c9ef81"),
            ("Caught", sum(world.eaten), "#ff786b"),
        ],
    )


if __name__ == "__main__":
    world = World(Settings(digestion=7), breeding=False)
    encode(
        Path("shots/02-food-web.mp4"),
        reef_frames(world, 18, overlay=food_web),
        FPS,
        SIZE,
    )
    print(world.tick, world.population(), world.eaten)
