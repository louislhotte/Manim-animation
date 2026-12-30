from pathlib import Path

import pygame

from . import constants as c
from .aquarium import Aquarium
from .charts import plot
from .experiments import run_experiment
from .footage import FPS, SIZE
from .graphics import DARK, DIM, MINT, WHITE, label
from .record import encode
from .simulation import Settings, World
from .swimmers import draw_swimmer

INTERVALS = (7, 13)
SEEDS = (17, 2, 7)
SECONDS = 300
WINDOW = (864, 486)


def compare(output):
    for seed in SEEDS:
        for period in INTERVALS:
            settings = Settings(seed=seed, digestion=period)
            path = output / f"seed-{seed}-digestion-{period}"
            result = run_experiment(settings, SECONDS, path)
            print(seed, period, result, flush=True)


def frames():
    worlds = [World(Settings(digestion=value)) for value in INTERVALS]
    histories = [[(0, world.population())] for world in worlds]
    views = [Aquarium(WINDOW) for _ in worlds]
    surface = pygame.Surface(SIZE)
    for end in (4, 60, 120, 180, 240, 300):
        for frame in range(FPS * 4):
            seconds = end - 4 + (frame + 1) / FPS
            instant = seconds * c.HZ
            surface.fill(DARK)
            label(
                surface, "04    /    EXPERIMENT", 80, 72, 23, MINT, bold=True, mono=True
            )
            label(surface, "Time between hunts", 78, 136, 50, bold=True)
            label(
                surface,
                f"SEED 17    /    {seconds:05.1f} s",
                1840,
                130,
                30,
                DIM,
                anchor="midright",
                mono=True,
            )
            for i, world in enumerate(worlds):
                tank, history = views[i], histories[i]
                while world.tick < instant:
                    tank.advance(world)
                    if world.tick % c.HZ == 0:
                        history.append((world.tick // c.HZ, world.population()))
                x = 80 + i * 896
                label(surface, f"{INTERVALS[i]} seconds", x, 222, 31, bold=True)
                label(
                    surface,
                    f"{len(world.fish)} alive",
                    x + 864,
                    222,
                    27,
                    WHITE,
                    anchor="midright",
                )
                tank.draw(
                    surface.subsurface((x, 263, *WINDOW)),
                    world,
                    instant - world.tick + 1,
                )
                for j, count in enumerate(world.population()):
                    cursor = x + j * 174
                    draw_swimmer(
                        surface,
                        j,
                        (cursor + 22, 801),
                        0,
                        44,
                        c.ARCHETYPES[j].streamline,
                        seconds * 3,
                    )
                    label(surface, c.NAMES[j], cursor + 53, 801, 20, DIM)
                    label(
                        surface,
                        count,
                        cursor + 158,
                        801,
                        23,
                        c.COLORS[j],
                        anchor="midright",
                        bold=True,
                        mono=True,
                    )
                plot(
                    surface,
                    pygame.Rect(x + 53, 869, 808, 118),
                    history,
                    SECONDS,
                    18,
                    ceiling=100,
                )
            yield surface


if __name__ == "__main__":
    compare(Path("output/comparison"))
    encode(Path("shots/04-experiment.mp4"), frames(), FPS, SIZE)
