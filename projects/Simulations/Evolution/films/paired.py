"""Film two saved runs of equal duration with one changed setting."""

import argparse
from dataclasses import fields, replace
from pathlib import Path

import pygame
from evolution import cohorts
from evolution import constants as c
from evolution.aquarium import Aquarium
from evolution.experiments import load_experiment
from evolution.graphics import DIM, MINT, PANEL, WHITE, label
from evolution.lifespan import COHORT_WINDOW, cohort
from evolution.record import encode
from evolution.settings import lifespan_trial
from evolution.simulation import World

from .kit import FPS, OUTPUT, SIZE, advance, footnote, heading

VIEW = (848, 477)
LENGTH = 30
EXAMPLE = OUTPUT / "13-paired.mp4"


def parameter(a, b):
    if a.seed != b.seed:
        raise ValueError("Both runs need the same seed")
    changes = [
        field.name
        for field in fields(a)
        if getattr(a, field.name) != getattr(b, field.name)
    ]
    if len(changes) != 1:
        raise ValueError("Use runs with exactly one changed setting")
    return changes[0]


def describe(settings, key):
    value = getattr(settings, key)
    if type(value) is bool:
        return "On" if value else "Off"
    if key == "brood_limit":
        return f"{value} per parent" if value else "No limit"
    if key == "algae_rate":
        return f"{value:g} food particles per second"
    if key == "map_scale":
        return f"{value**2}× original area"
    if key in ("lifespan_min", "lifespan_max", "digestion"):
        return f"{value} s"
    if key == "founders":
        return "  /  ".join(str(n) for n in value)
    return str(value)


def recent(frame, x, world):
    total, b = cohort(world, world.tick, COHORT_WINDOW * c.HZ)
    for j, value in enumerate((total - b, b)):
        age = (world.settings.lifespan_min, world.settings.lifespan_max)[j]
        text = f"{'AB'[j]}  {age} s     {value}"
        label(
            frame,
            text,
            x + 848 * j,
            818,
            25,
            cohorts.COLORS[j],
            anchor="midright" if j else "midleft",
            bold=True,
        )
    label(frame, f"{total} recent births", x + 424, 818, 23, WHITE, anchor="center")
    rect = pygame.Rect(x, 856, 848, 18)
    pygame.draw.rect(frame, PANEL, rect, border_radius=5)
    if total:
        split = round(848 * (total - b) / total)
        for start, width, color in (
            (0, split, cohorts.COLORS[0]),
            (split, 848 - split, cohorts.COLORS[1]),
        ):
            if width:
                pygame.draw.rect(
                    frame, color, (x + start, 856, width, 18), border_radius=4
                )


def population(frame, x, world):
    for k, n in enumerate(world.population()):
        center = x + 84 + 170 * k
        label(
            frame, c.NAMES[k], center, 817, 22, c.COLORS[k], bold=True, anchor="center"
        )
        label(
            frame, n, center, 871, 34, WHITE if n else DIM, mono=True, anchor="center"
        )


def frames(a, b, duration, length=LENGTH):
    key = parameter(a, b)
    if duration < 1 or length < 1:
        raise ValueError("Choose positive run and video durations")
    panel = all(option.split_lifespan and not option.mutation for option in (a, b))
    worlds = [World(config) for config in (a, b)]
    tanks = [Aquarium(VIEW, option.map_scale) for option in (a, b)]
    title = {
        "algae_rate": "Food supply",
        "subsidy": "External food after the limit",
        "variation": "Founder shape variation",
        "thinking": "Memory and prediction",
        "lifespan_min": "Minimum lifespan",
        "lifespan_max": "Maximum lifespan",
        "brood_limit": "Breeding limit",
        "habitats": "Varied habitats",
    }.get(key, key.replace("_", " ").capitalize())
    frame = pygame.Surface(SIZE)
    for n in range(length * FPS):
        seconds = duration * n / (length * FPS - 1)
        heading(
            frame,
            13,
            "PAIRED REPLAY",
            title,
            f"SEED {a.seed}    /    {seconds:05.1f} OF {duration} s",
        )
        for j, (world, tank) in enumerate(zip(worlds, tanks, strict=True)):
            x = 96 + j * 880
            fraction = advance(world, tank, seconds)
            label(frame, describe(world.settings, key), x, 246, 29, MINT, bold=True)
            label(
                frame,
                f"{len(world.fish)} living   {sum(world.births)} births",
                x + 848,
                246,
                22,
                WHITE,
                mono=True,
                anchor="midright",
            )
            area = frame.subsurface((x, 291, *VIEW))
            tank.draw(area, world, fraction)
            if panel:
                cohorts.markers(area, tank, world, fraction)
                recent(frame, x, world)
            else:
                population(frame, x, world)
        note = (
            f"The bars count all young born in the last {COHORT_WINDOW} s, including those that died."
            if panel
            else "The counts below each reef show the fish still alive in each species."
        )
        footnote(frame, note, f"{duration / length:g}× PLAYBACK")
        yield frame


def saved_pair(left, right):
    a, duration, _ = load_experiment(left)
    b, second_duration, _ = load_experiment(right)
    if duration != second_duration:
        raise ValueError("Save both runs through the same simulation second")
    parameter(a, b)
    if duration <= 0:
        raise ValueError("Record at least one simulation second")
    return a, b, duration


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="*", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument(
        "--length", type=int, default=LENGTH, help="Video length in seconds"
    )
    args = parser.parse_args()
    if args.length < 1:
        parser.error("Choose at least one video second")
    if len(args.runs) == 2:
        if not args.out or args.out.suffix.lower() != ".mp4" or args.out.exists():
            parser.error("Choose a new --out path ending in .mp4")
        try:
            a, b, duration = saved_pair(*args.runs)
        except (ValueError, TypeError, KeyError, OSError) as exc:
            parser.error(str(exc))
    elif not args.runs and not args.out and args.length == LENGTH:
        a = lifespan_trial()
        b = replace(a, brood_limit=0)
        duration = 450
    else:
        parser.error(
            "Give two saved run paths and --out, or no arguments to render the example"
        )
    encode(args.out or EXAMPLE, frames(a, b, duration, args.length), FPS, SIZE)


if __name__ == "__main__":
    main()
