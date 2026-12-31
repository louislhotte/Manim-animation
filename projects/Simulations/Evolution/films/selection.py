"""Follow a particular inherited tail, then test shape changes across reefs."""

from collections import Counter
from math import sin

import pygame
from evolution import constants as c
from evolution import selection
from evolution.analysis import RESULTS, difference, estimate, series, shape_groups
from evolution.graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label
from evolution.lineage import TRAITS, draw_portrait
from evolution.simulation import World

from .kit import BLUE, FPS, GOLD, SIZE, footnote, heading, record, smooth

SEED = 3001


def cohorts():
    world = World(selection.condition(SEED, True))
    while world.tick < selection.TIMES[-1] * c.HZ:
        world.step()
    groups = []
    for end in selection.TIMES:
        start = end - selection.WINDOW
        groups.append(
            [
                f
                for f in world.pedigree.values()
                if start * c.HZ < f.born_at <= end * c.HZ
            ]
        )
    tail = Counter(f.genes.tail for f in groups[-1]).most_common(1)[0][0]
    origins = [f for f in groups[0] if f.genes.tail == tail]
    if len(origins) != 1 or any(f.changes for group in groups for f in group):
        raise RuntimeError("The chosen tail must be traceable to one founder")
    return origins[0], groups


def inheritance(frame, founder, members, end, t):
    same = [f for f in members if f.genes.tail == founder.genes.tail]
    title = (
        "Can shapes change without new mutations?"
        if not end
        else f"Founder #{founder.uid}’s tail spreads through the reef"
    )
    heading(frame, 11, "EXISTING VARIATION", title, f"SEED {SEED}    /    NO MUTATION")
    pygame.draw.rect(frame, PANEL, (96, 237, 615, 633), border_radius=21)
    fish = same[0]
    draw_portrait(frame, fish, 405, 464 + 6 * sin(3 * t), 359, 4 * t)
    name = "Founder" if not end else f"Generation {fish.generation}"
    label(
        frame,
        f"{name}    /    #{fish.uid}",
        404,
        690,
        31,
        WHITE,
        bold=True,
        anchor="center",
    )
    label(
        frame,
        f"Tail   {fish.genes.tail:.4f}",
        404,
        764,
        30,
        GOLD,
        mono=True,
        anchor="center",
    )
    period = f"Births from {end - selection.WINDOW} to {end} s" if end else "Founders"
    label(frame, period, 814, 299, 35, WHITE, bold=True)
    label(
        frame,
        f"{len(same)} / {len(members)}",
        1814,
        299,
        35,
        GOLD,
        bold=True,
        mono=True,
        anchor="midright",
    )
    for i, member in enumerate(members):
        x = 838 + i % 15 * 68
        y = 407 + i // 15 * 45
        carrier = member.genes.tail == founder.genes.tail
        radius = round(
            13 * smooth(t, 0.69 * i / len(members), 0.31 + 0.69 * i / len(members))
        )
        if radius:
            pygame.draw.aacircle(frame, GOLD if carrier else "#345b6a", (x, y), radius)
    footnote(
        frame,
        f"Gold tracks founder #{founder.uid}’s tail value, chosen because it was most common at the end.",
        "ONE DOT PER FISH",
    )


def effects(groups):
    return {
        (mode, name): estimate(
            difference(series(groups[mode, 450], name), series(groups[mode, 0], name))
        )
        for mode in (0, 1)
        for name in c.SHAPE
    }


def comparison(frame, stats, t):
    n = stats[1, "depth"].n
    heading(
        frame,
        11,
        "CHANGE FROM FOUNDERS",
        "Which shapes spread across many reefs?",
        f"{n} SEEDS    /    NO MUTATION",
    )
    label(frame, "Mean trait change in births from 300 to 450 s", 96, 258, 28, DIM)
    for i, name in enumerate(c.SHAPE):
        label(frame, TRAITS[name], 96, 519 + i * 151, 30, WHITE, bold=True)
    for mode, x, color in ((1, 363, MINT), (0, 1110, BLUE)):
        label(
            frame,
            "Schooling on" if mode else "Schooling off",
            x,
            346,
            32,
            color,
            bold=True,
        )
        for v in (-0.3, 0, 0.3):
            xx = round(x + 247 + v * 820)
            label(
                frame,
                f"{v:+.1f}" if v else "0",
                xx,
                416,
                24,
                DIM,
                mono=True,
                anchor="center",
            )
            pygame.draw.line(
                frame, "#658793" if v == 0 else RULE, (xx, 451), (xx, 873), 2
            )
        for i, name in enumerate(c.SHAPE):
            stat = stats[mode, name]
            y = 519 + i * 151
            origin = x + 247
            length = round(stat.mean * 820 * smooth(t, i * 0.5, 2.4 + i * 0.5))
            pygame.draw.line(frame, color, (origin, y), (origin + length, y), 14)
            if t > 2.4 + i * 0.5:
                lo = round(origin + stat.low * 820)
                hi = round(origin + stat.high * 820)
                pygame.draw.line(frame, DARK, (lo, y), (hi, y), 9)
                pygame.draw.line(frame, WHITE, (lo, y), (hi, y), 4)
                pygame.draw.aacircle(frame, DARK, (origin + length, y), 12)
                pygame.draw.aacircle(frame, WHITE, (origin + length, y), 7)
            label(
                frame,
                f"{stat.mean:+.3f}",
                x + 649,
                y,
                28,
                color,
                bold=True,
                mono=True,
                anchor="midright",
            )
    footnote(
        frame,
        "Bodies grew slimmer in both groups. Mean tail size rose with schooling and fell without it.",
        "WHITE    /    95% INTERVAL",
    )


def frames(folder=RESULTS):
    groups = shape_groups(folder)
    founder, batches = cohorts()
    frame = pygame.Surface(SIZE)
    for end, batch in zip(selection.TIMES, batches, strict=True):
        if len(batch) != groups[1, end][SEED]["cohort"]:
            raise RuntimeError("Replay and saved birth count disagree")
        for i in range(4 * FPS):
            inheritance(frame, founder, batch, end, i / FPS)
            yield frame
    stats = effects(groups)
    for i in range(8 * FPS):
        comparison(frame, stats, i / FPS)
        yield frame


if __name__ == "__main__":
    record("11-selection", frames())
