"""Portraits and traits of actual members of a pedigree."""

from math import dist

import pygame

from . import constants as c
from .graphics import DIM, MINT, PANEL, RULE, WHITE, label, veil
from .physics import top_speed
from .swimmers import draw_swimmer

GOLD = "#ffca72"
TRAITS = {
    "depth": "Body depth",
    "fins": "Fin span",
    "tail": "Tail",
    "length": "Length",
    "streamline": "Streamlining",
    "muscle": "Muscle",
    "social": "Sociability",
    "cognition": "Cognition",
    "longevity": "Lifespan",
}
BOX = pygame.Rect(211, 43, 1178, 814)
CLOSE = pygame.Rect(1255, 69, 100, 42)


def anatomy(fish):
    return tuple(getattr(fish.genes, name) for name in c.SHAPE)


def contrast(members):
    """Show the two most distinct silhouettes and a representative near their centre."""
    if len(members) < 3:
        return members
    shapes = [anatomy(fish) for fish in members]
    i, j = max(
        ((i, j) for i in range(len(members)) for j in range(i)),
        key=lambda pair: dist(shapes[pair[0]], shapes[pair[1]]),
    )
    mean = tuple((a + b) / 2 for a, b in zip(shapes[i], shapes[j], strict=True))
    middle = min(
        (k for k in range(len(shapes)) if k not in (i, j)),
        key=lambda k: dist(shapes[k], mean),
    )
    return [members[i], members[middle], members[j]]


def trait_value(fish, name):
    if name == "longevity":
        return f"{fish.lifespan} s"
    value = getattr(fish.genes, name)
    return f"{value:.1f}" if name == "length" else f"{value:.2f}"


def draw_portrait(surface, fish, x, y, size, stroke):
    draw_swimmer(
        surface,
        fish.kind,
        (x, y),
        -0.08,
        size,
        fish.genes.streamline,
        stroke,
        genes=fish.genes,
    )


class Gallery:
    def __init__(self, world, selected, focus):
        if selected:
            fish = world.pedigree[selected]
            self.members = [world.pedigree[uid] for uid in fish.parents] + [fish]
            self.roles = ("Parent", "Parent", "Young")
            self.title = f"{c.NAMES[fish.kind]} family"
            self.subtitle = (
                "Gold marks a mutation in the young. Portraits use equal lengths."
            )
        else:
            self.members = contrast([f for f in world.fish if f.kind == focus])
            self.roles = ("", "", "")
            self.title = f"{c.NAMES[focus]} at {world.tick / c.HZ:.1f} s"
            self.subtitle = "Living individuals chosen for contrasting shapes. Portraits use equal lengths."

    def draw(self, surface, mouse):
        veil(surface, 192)
        pygame.draw.rect(surface, PANEL, BOX, border_radius=20)
        pygame.draw.rect(surface, RULE, BOX, 1, border_radius=20)
        label(surface, self.title, 258, 94, 32, bold=True)
        label(surface, self.subtitle, 258, 139, 19, DIM)
        pygame.draw.rect(
            surface,
            "#345360" if CLOSE.collidepoint(mouse) else RULE,
            CLOSE,
            border_radius=9,
        )
        label(surface, "Close", *CLOSE.center, 18, WHITE, anchor="center")
        row_names = [*TRAITS.values(), "Top speed"]
        for j, name in enumerate(row_names):
            y = 408 + 43 * j
            pygame.draw.line(surface, RULE, (258, y - 22), (1343, y - 22))
            label(surface, name, 258, y, 18, DIM)
        for i, fish in enumerate(self.members):
            x = 904 + (i - (len(self.members) - 1) / 2) * 302
            draw_portrait(surface, fish, x, 250, 156, 1.9)
            role = self.roles[i]
            name = f"{role} #{fish.uid}   /   Gen {fish.generation}".strip()
            label(
                surface,
                name,
                x,
                353,
                19,
                c.COLORS[fish.kind],
                anchor="center",
                bold=True,
            )
            for j, field in enumerate(TRAITS):
                color = GOLD if role == "Young" and field in fish.changes else WHITE
                label(
                    surface,
                    trait_value(fish, field),
                    x,
                    408 + 43 * j,
                    19,
                    color,
                    mono=True,
                    anchor="center",
                )
            label(
                surface,
                f"{top_speed(fish.genes):.1f}",
                x,
                795,
                19,
                MINT,
                mono=True,
                anchor="center",
            )
