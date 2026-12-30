"""One vote per seed. Comparisons pair the same seed across conditions."""

import csv
from collections import defaultdict
from dataclasses import dataclass
from itertools import chain, product
from pathlib import Path

import numpy as np

from . import constants as c
from . import habitat, lifespan, selection

RESULTS = Path(__file__).resolve().parents[1] / "results"
DEFAULT_REEF = (2, 1, 48, 13)
REEFS = (
    (1, 0, 32, 13),
    (1, 1, 32, 13),
    (2, 0, 32, 13),
    (2, 1, 32, 13),
    DEFAULT_REEF,
    (2, 1, 48, 9),
)


def read(path):
    with path.open(newline="", encoding="utf-8") as file:
        for record in csv.DictReader(file):
            row = {}
            for key, value in record.items():
                if key == "arm":
                    row[key] = value
                elif value == "":
                    row[key] = None
                else:
                    row[key] = (
                        int(value) if value.lstrip("-").isdigit() else float(value)
                    )
            yield row


def index(records, keys, expected):
    groups = defaultdict(dict)
    seeds = set()
    for row in records:
        seed = row["seed"]
        key = tuple(row[k] for k in keys)
        if seed in groups[key]:
            raise ValueError(f"Duplicate measurement for seed {seed}, condition {key}")
        groups[key][seed] = row
        seeds.add(seed)
    if set(groups) != set(expected):
        raise ValueError("Unexpected or missing experimental conditions")
    for key, group in groups.items():
        if group.keys() != seeds:
            raise ValueError(f"Unmatched seeds for condition {key}")
    return dict(groups)


def ratio(num, den):
    return num / den if den else None


def records(folder, name):
    published = folder / f"{name}.csv"
    return read(published if published.exists() else folder / name / "trials.csv")


def life_groups(folder=RESULTS):
    rows = chain(records(folder, "lifespan"), records(folder, "limits"))
    groups = index(
        rows,
        ("algae", "arm"),
        product(lifespan.RATES, (*lifespan.ARMS, *lifespan.LOW_LIMITS)),
    )
    for group in groups.values():
        for r in group.values():
            if not (
                0 <= r["late_b"] <= r["late_births"] <= r["births"]
                and 0 <= r["alive_b"] <= r["alive"]
            ):
                raise ValueError("Invalid cohort counts")
            r["late_share"] = ratio(r["late_b"], r["late_births"])
            r["living_share"] = ratio(r["alive_b"], r["alive"])
            r["post_limit_share"] = ratio(r["retired_bites"], r["bites"])
            r["shared_bites"] = r["bites"] - r["external_bites"]
            r["extinct"] = int(r["alive"] == 0)
            r["silent"] = int(r["late_births"] == 0)
            for letter in ("a", "b"):
                r[f"offspring_per_{letter}"] = ratio(
                    r[f"offspring_{letter}"], r[f"closed_{letter}"]
                )
                r[f"limit_fraction_{letter}"] = ratio(
                    r[f"reached_limit_{letter}"], r[f"closed_{letter}"]
                )
    return groups


def reef_groups(folder=RESULTS):
    base = ({**row, "food": 32, "digestion": 13} for row in records(folder, "habitat"))
    rows = chain(base, records(folder, "supply"))
    expected = [(*condition, t) for condition in REEFS for t in habitat.TIMES]
    expected.append((*DEFAULT_REEF, habitat.FOLLOW_UP))
    groups = index(
        rows, ("scale", "habitats", "food", "digestion", "seconds"), expected
    )
    for group in groups.values():
        for row in group.values():
            if sum(row[k] for k in c.NAMES) != row["alive"]:
                raise ValueError("Invalid population total")
            row["three_or_more"] = int(row["species"] >= 3)
            row["extinct"] = int(row["alive"] == 0)
            for k in c.NAMES:
                row[f"has_{k}"] = int(row[k] > 0)
    return groups


def shape_groups(folder=RESULTS):
    return index(
        records(folder, "selection"),
        ("schooling", "seconds"),
        product((0, 1), selection.TIMES),
    )


def series(group, metric):
    return {seed: row[metric] for seed, row in group.items()}


def difference(left, right):
    if left.keys() != right.keys():
        raise ValueError("Paired comparisons require matching seeds")
    return {
        seed: a - right[seed] if a is not None and right[seed] is not None else None
        for seed, a in left.items()
    }


@dataclass(frozen=True)
class Estimate:
    n: int
    total: int
    mean: float | None
    low: float | None
    high: float | None


def estimate(values):
    """Percentile interval from 5,000 bootstrap resamples of independent seeds."""
    data = np.array(
        [values[k] for k in sorted(values) if values[k] is not None], dtype=float
    )
    n = len(data)
    if not n:
        return Estimate(0, len(values), None, None, None)
    if not np.isfinite(data).all():
        raise ValueError("Expected finite measurements")
    if n == 1:
        return Estimate(n, len(values), float(data[0]), None, None)
    rng = np.random.default_rng(20261230)
    means = rng.choice(data, (5000, n)).mean(axis=1)
    lo, hi = np.quantile(means, (0.025, 0.975))
    return Estimate(n, len(values), float(data.mean()), float(lo), float(hi))
