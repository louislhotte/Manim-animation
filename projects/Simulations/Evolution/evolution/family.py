from pathlib import Path

import pygame

from . import constants as c
from .aquarium import Aquarium
from .footage import FPS, SIZE
from .graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label, veil
from .record import encode
from .simulation import World
from .swimmers import draw_swimmer

TRAITS = ("Length", "Streamlining", "Muscle", "Sociability", "Cognition")
GOLD = "#ffca72"
SLOWDOWN = 3
DURATION = 12


def find_birth():
    world = World()
    for _ in range(120 * c.HZ):
        world.step()
        for f in reversed(world.fish):
            if f.age > 0:
                break
            if (
                f.generation >= 2
                and len(f.changes) >= 2
                and 220 < f.pos.real < c.WIDTH - 220
                and 220 < f.pos.imag < c.HEIGHT - 220
            ):
                return world.tick, f
    raise RuntimeError("No matching birth in the replay")


def draw_family(surface, cohort, newborn, visible, time):
    pygame.draw.rect(surface, DARK, (1080, 0, 840, 1080))
    left = 1153
    label(surface, "03    /    INHERITANCE", left, 96, 23, MINT, bold=True, mono=True)
    label(surface, f"{c.NAMES[newborn.kind]} family", left, 172, 54, WHITE, bold=True)
    label(
        surface,
        f"Seed 17    /    {time:.2f} s    /    3x slow motion",
        left,
        238,
        23,
        DIM,
        mono=True,
    )
    for i, trait in enumerate(TRAITS):
        y = 521 + i * 76
        pygame.draw.line(surface, RULE, (left, y - 38), (1847, y - 38))
        label(surface, trait, left, y, 25)
    for i, fish in enumerate(cohort):
        x = 1450 + 157 * i
        show = i != 2 or visible
        color = MINT if i == 2 else WHITE
        role = "Young" if i == 2 else "Parent"
        if show:
            draw_swimmer(
                surface,
                fish.kind,
                (x, 355),
                -0.2,
                111,
                fish.genes.streamline,
                time * 6 + i,
            )
        name = f"{role} {fish.uid}" if show else role
        label(
            surface,
            name,
            x,
            441,
            21,
            color if show else DIM,
            anchor="center",
            bold=True,
        )
        for j, value in enumerate(fish.genes):
            mutated = i == 2 and c.Traits._fields[j] in fish.changes
            label(
                surface,
                f"{value:.2f}" if show else "–",
                x,
                521 + j * 76,
                25,
                GOLD if show and mutated else color,
                anchor="center",
                mono=True,
            )
    pygame.draw.rect(surface, PANEL, (left, 905, 695, 84), border_radius=18)
    message = (
        f"Generation {newborn.generation}    /    {len(newborn.changes)} traits mutated"
        if visible
        else "Both parents need 73% energy"
    )
    label(
        surface,
        message,
        left + 348,
        947,
        26,
        GOLD if visible else WHITE,
        anchor="center",
        bold=True,
    )


def frames():
    tick, child = find_birth()
    print(
        "Birth", tick, child.uid, child.parents, child.genes, child.changes, flush=True
    )
    start = tick - DURATION * c.HZ // (2 * SLOWDOWN)
    world = World()
    for _ in range(start):
        world.step()
    tank = Aquarium((3200, 1800))
    view = pygame.Surface(tank.size)
    surface = pygame.Surface(SIZE)
    crop = pygame.Rect(0, 0, 1080, 1080)
    crop.center = tank.screen(child.pos)
    parents = [next(f for f in world.fish if f.uid == uid) for uid in child.parents]
    for frame in range(FPS * DURATION):
        t = start + frame * c.HZ / (FPS * SLOWDOWN)
        while world.tick < t:
            tank.advance(world)
        fraction = t - world.tick + 1
        tank.draw(view, world, fraction)
        surface.blit(view, (0, 0), crop)
        area = surface.subsurface((0, 0, 1080, 1080))
        veil(area, 132)
        members = {fish.uid: fish for fish in world.fish}
        for i, subject in enumerate((*parents, child)):
            fish = members.get(subject.uid)
            if fish is None:
                continue
            prev, angle, stroke = tank.before.get(
                fish.uid, (fish.pos, fish.angle, fish.stroke)
            )
            sx, sy = tank.screen(prev + (fish.pos - prev) * fraction)
            x, y = sx - crop.left, sy - crop.top
            color = GOLD if i == 2 else MINT
            length = fish.genes.length * tank.scale
            radius = round(length * 0.63)
            draw_swimmer(
                area,
                fish.kind,
                (x, y),
                fish.angle,
                length,
                fish.genes.streamline,
                stroke + (fish.stroke - stroke) * fraction,
            )
            pygame.draw.aacircle(area, color, (x, y), radius, 2)
            dx, dy = [(-1, -1), (1, -1), (0, 1)][i]
            tag = pygame.Rect(0, 0, 122, 42)
            tag.center = x + dx * 122, y + dy * (radius + 76)
            tag.clamp_ip(area.get_rect().inflate(-18, -18))
            pygame.draw.aaline(
                area,
                color,
                (x + dx * radius * 0.65, y + dy * radius * (0.75 if dx else 1)),
                tag.center,
            )
            pygame.draw.rect(area, DARK, tag, border_radius=10)
            label(
                area,
                f"{'Young' if i == 2 else 'Parent'} {fish.uid}",
                *tag.center,
                20,
                color,
                bold=True,
                anchor="center",
            )
        draw_family(surface, (*parents, child), child, world.tick >= tick, t / c.HZ)
        yield surface


if __name__ == "__main__":
    encode(Path("shots/03-inheritance.mp4"), frames(), FPS, SIZE)
