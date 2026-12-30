"""Live comparison of two inherited age limits."""

import pygame

from . import constants as c
from .graphics import DARK, DIM, MINT, RULE, WHITE, label
from .lifespan import COHORT_WINDOW, cohort

COLORS = ("#8ad6ff", "#ffcb75")
TOGGLE = pygame.Rect(657, 23, 194, 47)


def count(members):
    return len(members), sum(f.genes.longevity == 1 for f in members)


def counts(world):
    founders = [f for f in world.pedigree.values() if not f.parents]
    return (
        count(founders),
        count(world.fish),
        cohort(world, world.tick, COHORT_WINDOW * c.HZ),
    )


def markers(surface, tank, world, fraction):
    for fish in world.fish:
        position = tank.pose(fish, fraction)[0]
        if tank.camera.visible(position, fish.genes.length):
            x, y = tank.screen(position)
            point = x, y - round(tank.scale * fish.genes.length * 0.55) - 5
            color = COLORS[int(fish.genes.longevity)]
            pygame.draw.aacircle(surface, DARK, point, 6)
            pygame.draw.aacircle(surface, color, point, 4)


def split_bar(surface, y, title, total, n):
    label(surface, title, 1256, y, 18, WHITE, bold=True)
    label(surface, total, 1548, y, 19, DIM, mono=True, anchor="midright")
    box = pygame.Rect(1256, y + 26, 292, 11)
    pygame.draw.rect(surface, RULE, box, border_radius=4)
    if total:
        split = round(box.width * (total - n) / total)
        for width, start, color in (
            (split, 0, COLORS[0]),
            (box.width - split, split, COLORS[1]),
        ):
            if width:
                pygame.draw.rect(
                    surface,
                    color,
                    (box.x + start, box.y, width, box.height),
                    border_radius=3,
                )
        label(
            surface,
            f"{total - n}  /  {(total - n) / total:.0%}",
            1256,
            y + 66,
            17,
            COLORS[0],
            mono=True,
        )
        label(
            surface,
            f"{n}  /  {n / total:.0%}",
            1548,
            y + 66,
            17,
            COLORS[1],
            mono=True,
            anchor="midright",
        )
    else:
        label(surface, "No fish in this group", 1256, y + 66, 17, DIM)


def draw(surface, world):
    settings = world.settings
    label(surface, "Age limits", 1256, 144, 26, WHITE, bold=True)
    for i, limit in enumerate((settings.lifespan_min, settings.lifespan_max)):
        x = 1262 + i * 152
        pygame.draw.aacircle(surface, COLORS[i], (x, 201), 6)
        label(surface, f"{'AB'[i]}   {limit} s", x + 16, 201, 19, COLORS[i], bold=True)
    groups = counts(world)
    span = min(COHORT_WINDOW, world.tick / c.HZ)
    titles = ("Founders", "Living now", f"Born in last {span:g} s")
    for j, (title, (total, n)) in enumerate(zip(titles, groups, strict=True)):
        split_bar(surface, 267 + j * 128, title, total, n)
    label(surface, "Births include young that died.", 1256, 632, 16, DIM)
    pygame.draw.line(surface, RULE, (1256, 662), (1548, 662))
    bites = sum(f.retired_bites for f in world.pedigree.values())
    for i, (name, value) in enumerate(
        (
            ("Limit per parent", settings.brood_limit or "∞"),
            ("Living at the limit", sum(f.retired for f in world.fish)),
            ("Bites after limit", bites),
            ("After-limit food", "External" if settings.subsidy else "Shared"),
        )
    ):
        y = 702 + i * 43
        label(surface, name, 1256, y, 17, DIM)
        label(surface, value, 1548, y, 18, MINT, mono=True, anchor="midright")
