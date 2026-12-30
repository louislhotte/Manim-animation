from functools import lru_cache
from pathlib import Path

import pygame
from evolution import constants as c
from evolution.graphics import DARK, DIM, MINT, WHITE, label
from evolution.record import encode

FPS = 30
SIZE = 1920, 1080
GOLD = "#ffca72"
BLUE = "#80d9ff"
GREEN = "#d3f67c"
OUTPUT = Path(__file__).resolve().parents[1] / "shots"


def smooth(t, start, end):
    u = min(1, max(0, (t - start) / (end - start)))
    return u * u * (3 - 2 * u)


def advance(world, tank, seconds):
    instant = seconds * c.HZ
    while world.tick < instant:
        tank.advance(world)
    return 1 + instant - world.tick


@lru_cache(maxsize=1)
def fade():
    layer = pygame.Surface((1920, 280), pygame.SRCALPHA)
    for y in range(280):
        pygame.draw.line(
            layer,
            (*pygame.Color(DARK)[:3], round(smooth(y, 0, 254) * 243)),
            (0, y),
            (1919, y),
        )
    return layer


def caption(surface, chapter, title, detail):
    surface.blit(fade(), (0, 800))
    label(surface, chapter, 96, 939, 23, MINT, bold=True, mono=True)
    label(surface, title, 94, 1000, 45, WHITE, bold=True)
    label(surface, detail, 1824, 1001, 25, DIM, mono=True, anchor="midright")


def record(name, frames):
    encode(OUTPUT / f"{name}.mp4", frames, FPS, SIZE)


def heading(surface, number, section, title, detail):
    surface.fill(DARK)
    label(
        surface,
        f"{number:02}    /    {section}",
        96,
        72,
        23,
        MINT,
        bold=True,
        mono=True,
    )
    label(surface, detail, 1824, 72, 24, DIM, mono=True, anchor="midright")
    label(surface, title, 94, 152, 55, WHITE, bold=True)


def footnote(surface, message, detail=""):
    pygame.draw.line(surface, "#29434a", (96, 940), (1824, 940), 2)
    label(surface, message, 96, 992, 28, WHITE)
    label(surface, detail, 1824, 993, 23, DIM, mono=True, anchor="midright")
