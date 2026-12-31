"""One paired replay followed by all reef outcomes."""

from statistics import fmean

import pygame
from evolution import constants as c
from evolution import habitat
from evolution.analysis import DEFAULT_REEF, REEFS, RESULTS, reef_groups
from evolution.aquarium import Aquarium
from evolution.graphics import DIM, MINT, PANEL, RULE, WHITE, label
from evolution.simulation import World
from evolution.swimmers import draw_swimmer

from .kit import BLUE, FPS, GOLD, SIZE, advance, footnote, heading, record, smooth
from .paired import VIEW, population

CUTS = (4, 60, 300, 900)
SEED = 2001


def pair(frame, groups):
    worlds = [World(habitat.condition(SEED, 2, varied)) for varied in (False, True)]
    tanks = [Aquarium(VIEW, 2) for _ in worlds]
    for cut in CUTS:
        for i in range(4 * FPS):
            seconds = cut - 4 + i * 4 / (4 * FPS - 1)
            heading(
                frame,
                10,
                "COMPETITION",
                "Same food budget, different rules",
                f"SEED {SEED}    /    {seconds:05.1f} s",
            )
            for j, (world, tank) in enumerate(zip(worlds, tanks, strict=True)):
                x = 96 + j * 880
                fraction = advance(world, tank, seconds)
                label(
                    frame,
                    "Shared algae" if j == 0 else "Algae, plankton and kelp shelter",
                    x,
                    246,
                    30,
                    WHITE,
                    bold=True,
                )
                label(
                    frame,
                    f"{len(world.fish)} living",
                    x + 848,
                    246,
                    23,
                    DIM,
                    mono=True,
                    anchor="midright",
                )
                tank.draw(frame.subsurface((x, 291, *VIEW)), world, fraction)
                counts = world.population()
                population(frame, x, world)
                if i == 4 * FPS - 1 and cut in habitat.TIMES:
                    stored = groups[2, j, 32, 13, cut][SEED]
                    if counts != tuple(stored[name] for name in c.NAMES):
                        raise RuntimeError(
                            f"Mismatch in the paired replay at {cut} seconds"
                        )
            footnote(
                frame,
                "Both reefs start with the same 176 fish. Each receives 32 food particles per second.",
                "4× AREA    /    13 s DIGESTION",
            )
            yield frame


def outcomes(groups):
    summaries = []
    for condition in REEFS:
        group = groups[(*condition, 900)]
        rows = list(group.values())
        if not all(r["alive"] for r in rows):
            raise ValueError(
                "An extinct reef needs an explicit treatment for the largest share"
            )
        summaries.append(
            {
                "present": [sum(r[name] > 0 for r in rows) for name in c.NAMES],
                "species": fmean(r["species"] for r in rows),
                "share": fmean(r["largest_share"] for r in rows),
                "n": len(rows),
            }
        )
    return summaries


def row_title(frame, condition, y):
    scale, varied, food, gap = condition
    label(frame, f"{scale**2}×", 99, y, 27, WHITE, bold=True, mono=True)
    label(
        frame,
        "Varied" if varied else "Shared",
        221,
        y,
        27,
        MINT if varied else DIM,
        bold=True,
    )
    label(frame, f"{food}/s", 475, y, 25, WHITE, anchor="center", mono=True)
    label(frame, f"{gap} s", 640, y, 25, WHITE, anchor="center", mono=True)


def columns(frame):
    for x, title in ((118, "Area"), (265, "Reef"), (475, "Food"), (640, "Digestion")):
        label(frame, title, x, 305, 23, DIM, anchor="center")


def survival(frame, rows, t):
    n = rows[0]["n"]
    heading(
        frame,
        10,
        "SURVIVAL",
        "Which species were still there after 15 minutes?",
        f"{n} SEEDS PER ROW",
    )
    columns(frame)
    for k, color in enumerate(c.COLORS):
        x = 849 + 213 * k
        draw_swimmer(
            frame, k, (x, 247), -0.06, 76, c.ARCHETYPES[k].streamline, 4 * t + k
        )
        label(frame, c.NAMES[k], x, 305, 23, color, bold=True, anchor="center")
    for j, (condition, stats) in enumerate(zip(REEFS, rows, strict=True)):
        y = 402 + j * 90
        row_title(frame, condition, y)
        for k, number in enumerate(stats["present"]):
            x = 849 + 213 * k
            rect = pygame.Rect(x - 97, y - 37, 194, 74)
            color = pygame.Color(PANEL).lerp(
                c.COLORS[k], 0.45 * smooth(t, 0.23 * j, 0.23 * j + 2.3) * number / n
            )
            pygame.draw.rect(frame, color, rect, border_radius=10)
            if t > 0.23 * j:
                label(
                    frame,
                    f"{number} / {n}",
                    x,
                    y,
                    26,
                    WHITE if number else DIM,
                    bold=True,
                    mono=True,
                    anchor="center",
                )
    predators = sum(row["present"][c.HUNTER] for row in rows)
    footnote(
        frame,
        "A species counts as present with one or more living fish.",
        f"LANCE PRESENT IN {predators} OF {n * len(rows)} REEFS",
    )


def diversity(frame, rows, t):
    n = rows[0]["n"]
    heading(
        frame,
        10,
        "DOMINANCE",
        "More room alone does not ensure diversity",
        f"{n} SEEDS    /    900 s",
    )
    columns(frame)
    label(frame, "Mean species left", 780, 304, 27, BLUE, bold=True)
    label(frame, "Largest species’ mean share", 1315, 304, 27, GOLD, bold=True)
    for j, (condition, stats) in enumerate(zip(REEFS, rows, strict=True)):
        y = 402 + j * 90
        row_title(frame, condition, y)
        if j in (2, 4):
            pygame.draw.line(frame, RULE, (96, y - 45), (1824, y - 45), 2)
        for x, share, text, color in (
            (780, stats["species"] / 5, f"{stats['species']:.2f}", BLUE),
            (1315, stats["share"], f"{stats['share']:.1%}", GOLD),
        ):
            pygame.draw.rect(frame, PANEL, (x, y - 14, 339, 28), border_radius=5)
            width = round(339 * share * smooth(t, 0.2 * j, 2.4 + 0.2 * j))
            pygame.draw.rect(frame, color, (x, y - 14, width, 28), border_radius=5)
            label(
                frame,
                text,
                x + 477,
                y,
                28,
                WHITE,
                anchor="midright",
                mono=True,
                bold=True,
            )
    footnote(
        frame,
        "With four times the area, extra food reduced the largest species’ share in varied reefs.",
        "32 TO 48 FOOD / s",
    )


def follow_up(frame, groups, t):
    n = len(groups[(*DEFAULT_REEF, habitat.FOLLOW_UP)])
    heading(
        frame,
        10,
        "THE SAME REEFS",
        "How many species last another 15 minutes?",
        f"{n} SEEDS    /    DEFAULT SETTINGS",
    )
    for j, end in enumerate((habitat.TIMES[-1], habitat.FOLLOW_UP)):
        rows = list(groups[(*DEFAULT_REEF, end)].values())
        x = 96 + j * 880
        pygame.draw.rect(frame, PANEL, (x, 242, 848, 625), border_radius=22)
        label(frame, f"{end // 60} minutes", x + 44, 325, 37, WHITE, bold=True)
        label(
            frame,
            f"{fmean(r['species'] for r in rows):.2f} species on average",
            x + 803,
            325,
            24,
            MINT,
            anchor="midright",
        )
        for i, k in enumerate(c.NAMES):
            y = 433 + i * 87
            draw_swimmer(
                frame, i, (x + 83, y), -0.1, 70, c.ARCHETYPES[i].streamline, 4 * t + i
            )
            label(frame, k, x + 150, y, 25, c.COLORS[i], bold=True)
            count = sum(r[k] > 0 for r in rows)
            pygame.draw.rect(frame, RULE, (x + 294, y - 10, 352, 20), border_radius=5)
            bar = round(352 * count / n * smooth(t, 0.3 * i, 2 + 0.3 * i))
            pygame.draw.rect(
                frame, c.COLORS[i], (x + 294, y - 10, bar, 20), border_radius=5
            )
            label(
                frame,
                f"{count} / {n}",
                x + 803,
                y,
                25,
                WHITE,
                mono=True,
                anchor="midright",
            )
    footnote(
        frame,
        "Each bar counts reefs where the species survived. No animals were reintroduced.",
        "4× AREA    /    48 FOOD PER SECOND",
    )


def frames(folder=RESULTS):
    groups = reef_groups(folder)
    frame = pygame.Surface(SIZE)
    yield from pair(frame, groups)
    rows = outcomes(groups)
    for scene in (survival, diversity):
        for i in range(9 * FPS):
            scene(frame, rows, i / FPS)
            yield frame
    for i in range(7 * FPS):
        follow_up(frame, groups, i / FPS)
        yield frame


if __name__ == "__main__":
    record("10-diversity", frames())
