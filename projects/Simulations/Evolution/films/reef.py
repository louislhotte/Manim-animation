import pygame
from evolution import constants as c
from evolution.aquarium import Aquarium
from evolution.graphics import DARK, MINT, WHITE, label
from evolution.simulation import World

from .kit import FPS, SIZE, advance, caption, record, smooth


def landmarks():
    sample = World()
    for _ in range(2 * c.HZ):
        sample.step()

    def cluster(kind, low, high, radius):
        candidates = [
            f
            for f in sample.fish
            if f.kind == kind and low < f.pos.real / sample.width < high
        ]
        center = complex((low + high) * sample.width / 2, sample.height / 2)
        return max(
            (f.pos for f in candidates),
            key=lambda p: sum(abs(p - g.pos) < radius for g in candidates),
            default=center,
        )

    west = cluster(0, 0, 0.32, 220)
    for _ in range(8 * c.HZ):
        sample.step()
    return west, cluster(c.FILTER, 0.65, 1, 400)


def original_area(surface):
    box = pygame.Rect(480, 270, 960, 540)
    pygame.draw.rect(surface, MINT, box, 2, border_radius=10)
    plaque = pygame.Rect(510, 297, 355, 50)
    pygame.draw.rect(surface, DARK, plaque, border_radius=11)
    label(
        surface,
        "Original area   1280 × 720",
        *plaque.center,
        22,
        WHITE,
        anchor="center",
    )


def frames():
    world = World()
    west, east = landmarks()
    tank = Aquarium(SIZE)
    frame = pygame.Surface(SIZE)
    for i in range(19 * FPS):
        seconds = i / FPS
        fraction = advance(world, tank, seconds)
        pan = smooth(seconds, 3.8, 10.6)
        widen = smooth(seconds, 12.8, 16.3)
        zoom = 3.1 - 1.6 * smooth(seconds, 3, 7.2) + 1.2 * smooth(seconds, 7.2, 11.3)
        center = west + (east - west) * pan
        tank.camera.frame(
            center + (tank.camera.extent / 2 - center) * widen,
            zoom * (1 - widen) + widen,
        )
        tank.draw(frame, world, fraction)
        if seconds < 5:
            title = "Small bodies fit between the kelp"
            detail = "WEST    /    SHALLOWS"
        elif seconds < 9:
            title = "Shared water, different diets"
            detail = "ALGAE   +   PLANKTON"
        elif seconds < 14:
            title = "Filter feeders follow the plankton"
            detail = "EAST    /    OPEN WATER"
        else:
            title = "Four times the swimming area"
            detail = f"{world.width} × {world.height} UNITS"
        if seconds >= 16.3:
            original_area(frame)
        caption(frame, "06    /    A LARGER REEF", title, detail)
        yield frame


if __name__ == "__main__":
    record("06-reef", frames())
