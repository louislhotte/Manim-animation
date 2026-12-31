"""One species, identical founders, two mutation rates."""

from dataclasses import replace
from math import sin
from statistics import pstdev

import pygame
from evolution import constants as c
from evolution.aquarium import Aquarium
from evolution.graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label
from evolution.lineage import TRAITS, contrast, draw_portrait
from evolution.physics import top_speed
from evolution.settings import Settings
from evolution.simulation import World

from .kit import (
    BLUE,
    FPS,
    GOLD,
    SIZE,
    advance,
    caption,
    footnote,
    heading,
    record,
    smooth,
)

BASE = Settings(
    seed=17,
    founders=(48, 0, 0, 0, 0),
    map_scale=1,
    habitats=False,
    variation=0,
    algae_rate=10,
    mutation=0,
)
END = 240


def distribution(surface, world, offset, color):
    x = offset + 36
    pygame.draw.rect(surface, PANEL, (offset, 245, 840, 628), border_radius=22)
    rate = world.settings.mutation
    title = f"{rate:.0%} mutation per trait" if rate else "Mutation off"
    label(surface, title, x, 305, 34, color, bold=True)
    label(
        surface,
        f"{len(world.fish)} living",
        offset + 799,
        305,
        25,
        DIM,
        mono=True,
        anchor="midright",
    )
    for j, key in enumerate(c.SHAPE):
        y = 416 + j * 164
        label(surface, TRAITS[key], x, y - 41, 25, WHITE, bold=True)
        values = [getattr(f.genes, key) for f in world.fish]
        label(
            surface,
            f"Spread  {pstdev(values):.2f}",
            offset + 799,
            y - 41,
            22,
            DIM,
            anchor="midright",
            mono=True,
        )
        pygame.draw.line(surface, RULE, (x, y + 21), (x + 760, y + 21), 3)
        founder = x + 760 * getattr(c.ARCHETYPES[0], key)
        pygame.draw.line(surface, WHITE, (founder, y - 3), (founder, y + 46), 2)
        for f, value in zip(world.fish, values, strict=True):
            point = round(x + 760 * value), y + 21 + (f.uid % 5 - 2) * 7
            pygame.draw.aacircle(surface, DARK, point, 8)
            pygame.draw.aacircle(surface, color, point, 6)
        for v in (0, 1):
            label(surface, v, x + 760 * v, y + 68, 18, DIM, anchor="center", mono=True)


def compare(surface, worlds, seconds):
    heading(
        surface,
        7,
        "INHERITANCE",
        "Can one body plan split into many?",
        f"SEED 17    /    {seconds:03d} s",
    )
    for world, offset, color in zip(worlds, (96, 984), (BLUE, MINT), strict=True):
        while world.tick < seconds * c.HZ:
            world.step()
        distribution(surface, world, offset, color)
    footnote(
        surface,
        "Each dot is a living fish. White ticks mark the founder shape.",
        "SPREAD = STANDARD DEVIATION",
    )


def portraits(surface, fish, roles, age, family):
    for i, (member, role) in enumerate(zip(fish, roles, strict=True)):
        x = 562 + 492 * i
        color = GOLD if role == "Offspring" else MINT
        label(
            surface,
            f"{role}  #{member.uid}",
            x,
            266,
            29,
            color,
            bold=True,
            anchor="center",
        )
        label(
            surface,
            f"Generation {member.generation}",
            x,
            309,
            21,
            DIM,
            anchor="center",
            mono=True,
        )
        draw_portrait(surface, member, x, 478 + 6 * sin(2 * age + i), 302, 5 * age + i)
        for row, key in enumerate(c.SHAPE):
            y = 699 + row * 58
            value = getattr(member.genes, key)
            changed = family and role == "Offspring" and key in member.changes
            if i == 0:
                label(surface, TRAITS[key], 96, y, 26, DIM)
            pygame.draw.rect(surface, RULE, (x - 154, y - 5, 215, 10), border_radius=5)
            pygame.draw.rect(
                surface,
                GOLD if changed else MINT,
                (x - 154, y - 5, round(215 * value), 10),
                border_radius=5,
            )
            label(
                surface,
                f"{value:.2f}",
                x + 162,
                y,
                25,
                GOLD if changed else WHITE,
                mono=True,
                anchor="midright",
            )
        if i == 0:
            label(surface, "Top speed", 96, 879, 26, DIM)
        label(
            surface,
            f"{top_speed(member.genes):.1f} units/s",
            x,
            879,
            27,
            BLUE,
            anchor="center",
            mono=True,
        )


def frames():
    worlds = World(BASE), World(replace(BASE, mutation=0.40))
    tank = Aquarium(SIZE, BASE.map_scale)
    intro = World(worlds[1].settings)
    frame = pygame.Surface(SIZE)
    for n in range(4 * FPS):
        t = n / FPS
        fraction = advance(intro, tank, t)
        school = intro.fish[7:21]
        center = sum(tank.pose(f, fraction)[0] for f in school) / len(school) + 16j
        tank.camera.frame(center, 5.3 - 2.6 * smooth(t, 0, 4))
        tank.draw(frame, intro, fraction)
        caption(
            frame,
            "07    /    INHERITANCE",
            "48 founders with the same shape",
            "SHOAL    /    SEED 17",
        )
        yield frame
    for n in range(9 * FPS):
        instant = round(END * smooth(n / FPS, 0.2, 7.8))
        compare(frame, worlds, instant)
        yield frame
    world = worlds[1]
    trio = contrast(world.fish)
    child = trio[-1]
    family = [world.pedigree[uid] for uid in child.parents] + [child]
    for n in range(7 * FPS):
        heading(
            frame,
            7,
            "AT BIRTH",
            "A deep body and a change in fin span",
            f"BORN AT {child.born_at / c.HZ:.1f} s",
        )
        portraits(frame, family, ("Parent", "Parent", "Offspring"), n / FPS, True)
        footnote(
            frame,
            "Gold marks a new mutation. The other two shape traits came from the parents.",
            "EQUAL DISPLAY LENGTHS",
        )
        yield frame
    for n in range(6 * FPS):
        heading(
            frame,
            7,
            "WITHIN ONE SPECIES",
            "One species, three distinct shapes",
            f"{len(world.fish)} LIVING    /    {END} s",
        )
        portraits(frame, trio, ("Shoal",) * 3, n / FPS, False)
        footnote(
            frame,
            "These individuals show the range of shapes still alive at four minutes.",
            "EQUAL DISPLAY LENGTHS",
        )
        yield frame


if __name__ == "__main__":
    record("07-shapes", frames())
