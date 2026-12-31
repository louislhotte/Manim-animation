"""From one life to matched comparisons of productivity and transmission."""

from math import sin

import pygame
from evolution import constants as c
from evolution.analysis import RESULTS, difference, estimate, life_groups, series
from evolution.graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label
from evolution.lifespan import RATES
from evolution.swimmers import draw_swimmer

from .kit import BLUE, FPS, GOLD, SIZE, footnote, heading, record, smooth

PAGES = (6, 8, 8, 10, 7, 8)
COLUMNS = (96, 984)
LIMITS = (
    ("uncapped", "No limit"),
    ("capped", "4 young"),
    ("three", "3 young"),
    ("two", "2 young"),
)


class Results:
    def __init__(self, folder):
        self.groups = life_groups(folder)
        self.n = len(self.groups[6, "capped"])
        self.shares = {
            k: estimate(series(v, "late_share")) for k, v in self.groups.items()
        }
        self.births = {k: estimate(series(v, "births")) for k, v in self.groups.items()}
        self.parents = {
            (rate, group): (
                estimate(
                    series(self.groups[rate, "capped"], f"limit_fraction_{group}")
                ),
                estimate(series(self.groups[rate, "capped"], f"offspring_per_{group}")),
            )
            for rate in RATES
            for group in ("a", "b")
        }
        self.effects = {}
        for rate in RATES:
            for a, b in (("long_only", "short_only"), ("supplemented", "capped")):
                self.effects[rate, a] = estimate(
                    difference(
                        series(self.groups[rate, a], "births"),
                        series(self.groups[rate, b], "births"),
                    )
                )


def setup(frame, results, t):
    heading(
        frame,
        9,
        "THE LIFESPAN TEST",
        "Would a shorter life help the next generation?",
        f"{results.n} MATCHED SEEDS",
    )
    for x, age, color in zip(COLUMNS, (75, 150), (BLUE, GOLD), strict=True):
        pygame.draw.rect(frame, PANEL, (x, 241, 840, 629), border_radius=22)
        label(
            frame,
            f"{'A' if age == 75 else 'B'}   /   {age} s age limit",
            x + 44,
            317,
            40,
            color,
            bold=True,
        )
        label(frame, "24 founders", x + 791, 319, 25, DIM, mono=True, anchor="midright")
        for i in range(24):
            phase = i * 0.89 + 3 * t
            x0 = x + 100 + 128 * (i % 6)
            y = 443 + (i // 6) * 109 + 4 * sin(phase / 2)
            draw_swimmer(frame, 0, (x0, y), -0.1, 79, c.ARCHETYPES[0].streamline, phase)
            pygame.draw.aacircle(frame, color, (x0, y - 33), 5)
    footnote(
        frame,
        "In mixed reefs, the young inherit one parent's age limit. All other traits start equal.",
        "450 s    /    NO MUTATION",
    )


def comparison(frame, results, t, external):
    if external:
        arms = ("capped", "supplemented")
        names = ("Shared food", "External food after the limit")
        colors = (BLUE, MINT)
        title = "Do meals after the limit cost the reef births?"
        note = "Mixed ages. Replacing food eaten after the fourth birth leaves more for other fish."
    else:
        arms = ("short_only", "long_only")
        names = ("Everyone lives up to 75 s", "Everyone lives up to 150 s")
        colors = (BLUE, GOLD)
        title = "Fewer births in reefs with longer lives"
        note = "Each bar is the mean number of births over 450 seconds. Each parent can breed four times."
    heading(frame, 9, "TOTAL OFFSPRING", title, f"{results.n} SEEDS PER CONDITION")
    for x, rate in zip(COLUMNS, RATES, strict=True):
        pygame.draw.rect(frame, PANEL, (x, 241, 840, 629), border_radius=22)
        label(frame, f"{rate} algae per second", x + 44, 313, 36, WHITE, bold=True)
        for i, arm in enumerate(arms):
            y = 418 + i * 165
            label(frame, names[i], x + 44, y, 28, colors[i], bold=True)
            amount = results.births[rate, arm].mean
            portion = smooth(t, 0.1 + i * 0.7, 2.4 + i * 0.7)
            pygame.draw.rect(frame, RULE, (x + 44, y + 36, 610, 34), border_radius=6)
            pygame.draw.rect(
                frame,
                colors[i],
                (x + 44, y + 36, round(610 * portion * amount / 640), 34),
                border_radius=6,
            )
            label(
                frame,
                f"{amount:.1f}",
                x + 793,
                y + 53,
                33,
                WHITE,
                mono=True,
                bold=True,
                anchor="midright",
            )
        if t >= 3.3:
            delta = results.effects[rate, arms[1]]
            label(
                frame,
                f"{delta.mean:+.1f} births per reef",
                x + 44,
                752,
                32,
                WHITE,
                bold=True,
            )
            label(
                frame,
                f"Paired 95% interval   {delta.low:+.1f} to {delta.high:+.1f}",
                x + 44,
                814,
                23,
                DIM,
                mono=True,
            )
    footnote(frame, note, "4 PER PARENT")


def cloud(frame, results, x, y, rate, arm, t):
    values = series(results.groups[rate, arm], "late_share")
    summary = results.shares[rate, arm]
    start = x + 196
    width = 472
    pygame.draw.line(frame, RULE, (start, y), (start + width, y), 2)
    for i, share in enumerate(values.values()):
        if share is None or t * results.n / 2.5 < i:
            continue
        j = y + ((i * 37) % 13 - 6) * 4
        point = (round(start + width * share), j)
        pygame.draw.aacircle(frame, "#337699" if share < 0.5 else "#986f3b", point, 4)
    if t < 2.5:
        return
    lo, mean, hi = (
        round(start + width * q) for q in (summary.low, summary.mean, summary.high)
    )
    pygame.draw.line(frame, DARK, (lo, y), (hi, y), 10)
    pygame.draw.line(frame, WHITE, (lo, y), (hi, y), 4)
    pygame.draw.aacircle(frame, DARK, (mean, y), 13)
    pygame.draw.aacircle(frame, WHITE, (mean, y), 8)
    label(
        frame,
        f"{summary.mean:.1%}",
        x + 812,
        y,
        28,
        WHITE,
        bold=True,
        mono=True,
        anchor="midright",
    )


def shares(frame, results, t):
    heading(
        frame,
        9,
        "INHERITANCE",
        "How often did newborns inherit the 150 s limit?",
        "BIRTHS FROM 300 TO 450 s",
    )
    for x, rate in zip(COLUMNS, RATES, strict=True):
        pygame.draw.rect(frame, PANEL, (x, 241, 840, 630), border_radius=22)
        label(frame, f"{rate} algae per second", x + 34, 304, 33, WHITE, bold=True)
        for p in (0, 0.5, 1):
            xx = x + 196 + 472 * p
            label(frame, f"{p:.0%}", xx, 379, 22, DIM, mono=True, anchor="center")
            pygame.draw.line(
                frame, "#59747c" if p == 0.5 else RULE, (xx, 415), (xx, 821), 2
            )
        label(frame, "Mean", x + 810, 379, 22, DIM, anchor="midright")
        for i, (arm, title) in enumerate(LIMITS):
            y = 458 + 107 * i
            label(
                frame,
                title,
                x + 34,
                y,
                24,
                MINT if arm == "capped" else WHITE,
                bold=True,
            )
            cloud(frame, results, x, y, rate, arm, t - i * 0.5)
    skipped = sum(
        results.n - results.shares[rate, arm].n for rate in RATES for arm, _ in LIMITS
    )
    footnote(
        frame,
        "Each dot is one reef. White marks the mean and its 95% interval.",
        f"NO LATE BIRTHS IN {skipped} REEFS",
    )


def opportunities(frame, results, t):
    heading(
        frame,
        9,
        "A COMPLETE LIFE",
        "Who used all four breeding opportunities?",
        f"{results.n} MIXED REEFS PER CONDITION",
    )
    for x, rate in zip(COLUMNS, RATES, strict=True):
        pygame.draw.rect(frame, PANEL, (x, 241, 840, 629), border_radius=22)
        label(frame, f"{rate} algae per second", x + 44, 313, 36, WHITE, bold=True)
        for i, (group, limit, color) in enumerate((("a", 75, BLUE), ("b", 150, GOLD))):
            y = 420 + 221 * i
            reached, mean = results.parents[rate, group]
            label(frame, f"{limit} s limit", x + 44, y, 29, color, bold=True)
            label(
                frame,
                f"{reached.mean:.1%} reached four",
                x + 796,
                y,
                29,
                WHITE,
                anchor="midright",
                bold=True,
            )
            for k in range(50):
                px, py = x + 58 + (k % 25) * 30, y + 57 + 31 * (k // 25)
                active = k < round(50 * reached.mean * smooth(t, 0.1, 0.1 + 2.2))
                pygame.draw.aacircle(
                    frame, color if active else "#28444f", (px, py), 10
                )
            label(
                frame,
                f"{mean.mean:.2f} offspring per fish on average",
                x + 44,
                y + 147,
                24,
                DIM,
            )
    footnote(
        frame,
        "Every fish born by 300 s had a full lifetime to breed. Those with no young count too.",
        "FOUNDERS EXCLUDED",
    )


def conclusion(frame, results, t):
    heading(
        frame,
        9,
        "THE RESULT",
        "Long life spread even with four births per parent",
        f"{results.n} MATCHED SEEDS",
    )
    label(
        frame,
        "Share of late births inheriting group B’s marker (the longer age limit when ages differ)",
        96,
        269,
        29,
        DIM,
    )
    for j, (arm, title, sub, color) in enumerate(
        (
            ("neutral", "Equal lifespans", "Both groups live up to 110 s", BLUE),
            ("capped", "Different lifespans", "A up to 75 s, B up to 150 s", GOLD),
        )
    ):
        y = 453 + 248 * j
        label(frame, title, 96, y - 26, 33, WHITE, bold=True)
        label(frame, sub, 96, y + 24, 24, DIM)
        for k, rate in enumerate(RATES):
            x = 677 + k * 608
            if j == 0:
                label(frame, f"{rate} algae per second", x, 347, 26, WHITE, bold=True)
            stat = results.shares[rate, arm]
            pygame.draw.rect(frame, RULE, (x, y, 419, 20), border_radius=6)
            pygame.draw.rect(
                frame,
                color,
                (x, y, round(419 * stat.mean * smooth(t, 0, 1.8)), 20),
                border_radius=6,
            )
            pygame.draw.line(frame, WHITE, (x + 209, y - 8), (x + 209, y + 28), 2)
            label(
                frame,
                f"{stat.mean:.1%}",
                x + 525,
                y + 10,
                29,
                color,
                anchor="midright",
                bold=True,
                mono=True,
            )
            label(
                frame,
                f"95% interval    {stat.low:.1%} – {stat.high:.1%}",
                x,
                y + 69,
                23,
                DIM,
                mono=True,
            )
    footnote(
        frame,
        "The reef produced fewer young when all fish were long-lived. In competition, that trait still spread.",
        "50% AT START",
    )


def frames(folder=RESULTS):
    data = Results(folder)
    frame = pygame.Surface(SIZE)
    for j, seconds in enumerate(PAGES):
        for i in range(seconds * FPS):
            t = i / FPS
            if j == 0:
                setup(frame, data, t)
            elif j in (1, 2):
                comparison(frame, data, t, j == 2)
            elif j == 3:
                shares(frame, data, t)
            elif j == 4:
                opportunities(frame, data, t)
            else:
                conclusion(frame, data, t)
            yield frame


if __name__ == "__main__":
    record("09-lifespan", frames())
