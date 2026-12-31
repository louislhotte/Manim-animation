"""Reproduce the seed-level means and paired effects in the films."""

import argparse
import csv
from dataclasses import asdict
from pathlib import Path

from evolution import constants as c
from evolution import habitat, lifespan, selection
from evolution.analysis import (
    DEFAULT_REEF,
    REEFS,
    RESULTS,
    difference,
    estimate,
    life_groups,
    reef_groups,
    series,
    shape_groups,
)

LIFE_METRICS = (
    "late_share",
    "living_share",
    "births",
    "late_births",
    "alive",
    "post_limit_share",
    "shared_bites",
    "external_bites",
    "offspring_per_a",
    "offspring_per_b",
    "limit_fraction_a",
    "limit_fraction_b",
    "extinct",
    "silent",
)
REEF_METRICS = (
    "species",
    "with_pair",
    "three_or_more",
    "effective_species",
    "largest_share",
    "alive",
    "max_generation",
    "extinct",
    *(f"has_{name}" for name in c.NAMES),
)


def row(study, condition, metric, values):
    return {
        "study": study,
        "condition": condition,
        "metric": metric,
        **asdict(estimate(values)),
    }


def life_report(groups):
    for (rate, arm), group in groups.items():
        for metric in LIFE_METRICS:
            yield row("lifespan", f"{rate} {arm}", metric, series(group, metric))
        score = difference(
            series(group, "offspring_per_b"), series(group, "offspring_per_a")
        )
        yield row("lifespan", f"{rate} {arm}", "offspring_per_b_minus_a", score)
    contrasts = (
        ("capped", "uncapped"),
        ("capped", "neutral"),
        ("supplemented", "capped"),
        ("long_only", "short_only"),
        ("three", "capped"),
        ("two", "capped"),
    )
    for left, right in contrasts:
        for metric in ("late_share", "births", "alive"):
            if left == "long_only" and metric == "late_share":
                continue
            effects = []
            for rate in lifespan.RATES:
                delta = difference(
                    series(groups[rate, left], metric),
                    series(groups[rate, right], metric),
                )
                yield row("lifespan", f"{rate} {left} - {right}", metric, delta)
                effects.append(delta)
            yield row(
                "lifespan",
                f"14 - 6 for {left} - {right}",
                metric,
                difference(effects[1], effects[0]),
            )


def reef_name(condition):
    scale, varied, food, gap = condition
    return (
        f"{scale**2}x area {'varied' if varied else 'shared'} {food}/s {gap}s digestion"
    )


def reef_report(groups):
    for t in habitat.TIMES:
        for condition in REEFS:
            group = groups[(*condition, t)]
            for metric in REEF_METRICS:
                yield row(
                    "reef",
                    f"{t}s {reef_name(condition)}",
                    metric,
                    series(group, metric),
                )
    for a, b in ((1, 0), (3, 2), (3, 1), (4, 3), (5, 4)):
        left, right = REEFS[a], REEFS[b]
        t = habitat.TIMES[-1]
        for metric in REEF_METRICS:
            values = difference(
                series(groups[(*left, t)], metric), series(groups[(*right, t)], metric)
            )
            yield row(
                "reef", f"{t}s {reef_name(left)} - {reef_name(right)}", metric, values
            )

    for metric in REEF_METRICS:
        base = series(groups[(*DEFAULT_REEF, habitat.TIMES[-1])], metric)
        later = series(groups[(*DEFAULT_REEF, habitat.FOLLOW_UP)], metric)
        yield row(
            "reef", f"{habitat.FOLLOW_UP}s {reef_name(DEFAULT_REEF)}", metric, later
        )
        yield row(
            "reef",
            f"{habitat.FOLLOW_UP}s - {habitat.TIMES[-1]}s {reef_name(DEFAULT_REEF)}",
            metric,
            difference(later, base),
        )


def shape_report(groups):
    for trait in c.SHAPE:
        for t in selection.TIMES:
            changes = []
            for mode in (0, 1):
                name = "schooling" if mode else "solitary"
                values = series(groups[mode, t], trait)
                change = difference(values, series(groups[mode, 0], trait))
                changes.append(change)
                yield row("shape", f"{t}s {name}", trait, values)
                if t:
                    yield row("shape", f"{t}s {name} - founders", trait, change)
            if t:
                yield row(
                    "shape",
                    f"{t}s change schooling - solitary",
                    trait,
                    difference(changes[1], changes[0]),
                )


def report(folder):
    for load, summary in (
        (life_groups, life_report),
        (reef_groups, reef_report),
        (shape_groups, shape_report),
    ):
        groups = load(folder)
        hits = sum(
            r["capacity_ticks"] > 0 for group in groups.values() for r in group.values()
        )
        if hits:
            print(
                f"Warning, {hits} observations in {load.__name__} reached the population ceiling."
            )
        yield from summary(groups)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=RESULTS)
    parser.add_argument("--out", type=Path, default=Path("output/estimates.csv"))
    args = parser.parse_args()
    rows = list(report(args.data))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} estimates saved to {args.out}")


if __name__ == "__main__":
    main()
