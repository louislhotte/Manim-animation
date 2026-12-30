"""Follow a single parent through its final offspring and its remaining meals."""

import pygame
from evolution import constants as c
from evolution.aquarium import Aquarium
from evolution.graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label
from evolution.lineage import draw_portrait
from evolution.settings import lifespan_trial
from evolution.simulation import World

from .kit import (
    BLUE,
    FPS,
    GOLD,
    GREEN,
    SIZE,
    advance,
    footnote,
    heading,
    record,
    smooth,
)

INDIVIDUAL = 17
VIEW = pygame.Rect(96, 232, 1184, 666)


def timeline(settings):
    world = World(settings)
    fish = world.pedigree[INDIVIDUAL]
    energy = [fish.reserve]
    births = []
    meals = []
    while fish.died_at is None:
        before = fish.broods, fish.retired_bites
        world.step()
        if fish.broods > before[0]:
            births.append(world.tick)
        if fish.retired_bites > before[1]:
            meals.append(world.tick)
        energy.append(fish.reserve)
    if len(births) != settings.brood_limit or not meals or fish.cause != "starved":
        raise RuntimeError("The subject no longer matches the recorded sequence")
    return fish, energy, births, meals


def counter(surface, fish):
    x = 1564
    pygame.draw.rect(surface, PANEL, (1312, 232, 512, 666), border_radius=22)
    draw_portrait(surface, fish, x, 355, 187, fish.stroke)
    label(surface, f"Shoal  #{fish.uid}", x, 459, 34, WHITE, bold=True, anchor="center")
    label(
        surface,
        f"Age  {fish.age:4.1f}  /  {fish.lifespan} s",
        x,
        517,
        25,
        DIM,
        mono=True,
        anchor="center",
    )
    pygame.draw.line(surface, RULE, (1360, 565), (1776, 565), 2)
    label(surface, "Offspring", 1360, 624, 26, WHITE)
    label(
        surface,
        f"{fish.broods} / {fish.brood_limit}",
        1776,
        624,
        31,
        GOLD if fish.retired else MINT,
        mono=True,
        anchor="midright",
    )
    for slot in range(fish.brood_limit):
        color = GOLD if fish.retired else MINT
        pygame.draw.rect(
            surface,
            color if slot < fish.broods else RULE,
            (1360 + slot * 107, 666, 95, 12),
            border_radius=6,
        )
    label(surface, "Bites after the limit", 1360, 754, 26, WHITE)
    label(
        surface, fish.retired_bites, 1776, 754, 32, GREEN, mono=True, anchor="midright"
    )
    label(surface, "Energy", 1360, 828, 26, WHITE)
    label(
        surface,
        f"{fish.reserve:.0%}",
        1776,
        828,
        32,
        BLUE,
        mono=True,
        anchor="midright",
    )


def life_curve(surface, fish, energy, births, meals, t):
    end = fish.died_at
    current = round(end * smooth(t, 0, 6.6))

    def point(tick):
        return 226 + round(1540 * tick / end), round(773 - 416 * energy[tick])

    x = point(births[-1])[0]
    heading(
        surface,
        8,
        "LIFE HISTORY",
        f"{(end - births[-1]) / c.HZ:.1f} more seconds after the last birth",
        f"SHOAL #{fish.uid}    /    {current / c.HZ:5.1f} s",
    )
    pygame.draw.rect(surface, PANEL, (x, 305, 1766 - x, 468), border_radius=6)
    label(surface, "Energy reserve", 96, 258, 26, DIM, bold=True)
    label(surface, "Breeding limit reached", x + 22, 271, 24, GOLD)
    pygame.draw.line(surface, GOLD, (x, 305), (x, 773), 2)
    for k in (0, 25, 50, 75, 100):
        y = round(773 - k * 4.16)
        pygame.draw.line(surface, RULE, (226, y), (1766, y), 2)
        label(surface, f"{k}%", 186, y, 24, DIM, mono=True, anchor="midright")
    for tick in (0, 200, 400, 600, 800, 1000, end):
        label(
            surface,
            f"{tick / c.HZ:g} s",
            point(tick)[0],
            827,
            24,
            DIM,
            anchor="center",
            mono=True,
        )
    if current:
        pygame.draw.lines(
            surface, BLUE, False, [point(j) for j in range(current + 1)], 4
        )
    for series, color in ((births, GOLD), (meals, GREEN)):
        for tick in series:
            if tick <= current:
                pygame.draw.aacircle(surface, DARK, point(tick), 12)
                pygame.draw.aacircle(surface, color, point(tick), 9)
    for j, (color, series, word) in enumerate(
        ((GOLD, births, "births"), (GREEN, meals, "bites after the limit"))
    ):
        start = 1100 + j * 270
        pygame.draw.aacircle(surface, color, (start, 254), 9)
        count = sum(tick <= current for tick in series)
        label(surface, f"{count:>2} {word}", start + 23, 254, 25, WHITE)
    if current == end:
        pygame.draw.aacircle(surface, "#ff927b", point(end), 11)
        label(
            surface,
            "Starvation",
            1757,
            583,
            26,
            "#ff927b",
            bold=True,
            anchor="midright",
        )
        footnote(
            surface,
            f"This fish ran out of energy at age {fish.age:.1f} s, before its {fish.lifespan} s age limit.",
            "ONE LIFE    /    SEED 17",
        )
    else:
        pygame.draw.aacircle(surface, WHITE, point(current), 6)
        footnote(
            surface,
            "Both parents pay energy at each birth. The fourth closes the breeding window.",
            "ONE LIFE    /    SEED 17",
        )


def frames():
    settings = lifespan_trial()
    life = timeline(settings)
    end_birth = life[2][-1] / c.HZ
    world = World(settings)
    tank = Aquarium(VIEW.size, settings.map_scale)
    animal = world.pedigree[INDIVIDUAL]
    frame = pygame.Surface(SIZE)
    for n in range(11 * FPS):
        seconds = end_birth - 4 + n / FPS
        fraction = advance(world, tank, seconds)
        heading(
            frame,
            8,
            "LIFE HISTORY",
            "What happens after the last birth?",
            f"SEED 17    /    {seconds:4.1f} s",
        )
        tank.camera.frame(tank.pose(animal, fraction)[0] + 14j, 5.6)
        tank.draw(frame.subsurface(VIEW), world, fraction, animal.uid)
        counter(frame, animal)
        if animal.retired_bites:
            caption = "The first bite since the fourth birth replenishes this parent's reserves."
        elif animal.retired:
            caption = "The fourth offspring has arrived. This parent can still eat."
        else:
            caption = (
                "The white ring follows a parent with one breeding opportunity left."
            )
        footnote(frame, caption, "REAL TIME")
        yield frame
    for n in range(10 * FPS):
        life_curve(frame, *life, n / FPS)
        yield frame


if __name__ == "__main__":
    record("08-last-birth", frames())
