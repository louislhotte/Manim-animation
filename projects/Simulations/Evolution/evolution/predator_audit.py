"""Measure hunter feeding, energy and reproduction without changing the model."""

import argparse
import csv
from collections import Counter
from dataclasses import replace
from pathlib import Path
from time import perf_counter

from . import constants as c
from .ecology import REEFS
from .settings import Settings
from .simulation import World

CHECKPOINTS = (30, 60, 90, 120, 180, 240, 300, 450, 600)


class ObservedWorld(World):
    """Track decision opportunities separately from individual life histories."""

    def __init__(self, settings):
        super().__init__(settings)
        self.decisions = Counter()
        self.fertile_ids = set()
        self.courting_ids = set()
        self.fed_ids = set()
        self.strike_failures = 0
        self.energy_in = 0.0
        self.energy_spent = 0.0
        self.energy_at_death = 0.0
        self.start_energy = sum(f.energy for f in self.fish if f.kind == c.HUNTER)
        self.energy_donated = 0.0
        self.fed_starved_on_cooldown = 0

    def decide(self, fish, others, food):
        super().decide(fish, others, food)
        if fish.kind != c.HUNTER:
            return
        self.decisions["total"] += 1
        if not fish.retired and fish.age >= fish.ready_at:
            self.decisions["ready_by_age"] += 1
        if fish.fertile:
            self.fertile_ids.add(fish.uid)
            self.decisions["fertile"] += 1
            if fish.action == "Courting":
                self.courting_ids.add(fish.uid)
                self.decisions["courting"] += 1
            elif any(
                other is not fish and other.kind == c.HUNTER and other.fertile
                for other in self.fish
            ):
                self.decisions["mate_out_of_sight"] += 1
        if fish.reserve < c.HUNT_BELOW and self.tick >= fish.hunt_from:
            self.decisions["can_hunt"] += 1
            if any(
                fish.can_eat(other) and abs(other.pos - fish.pos) < c.HUNTER_SIGHT
                for other in others
            ):
                self.decisions["prey_visible"] += 1
            if fish.action == "Hunting":
                self.decisions["pursuing"] += 1

    def eat(self, fish, others, food):
        if fish.kind != c.HUNTER:
            return super().eat(fish, others, food)
        before, hunt_from = fish.energy, fish.hunt_from
        super().eat(fish, others, food)
        if fish.energy > before:
            self.energy_in += fish.energy - before
            self.fed_ids.add(fish.uid)
        elif hunt_from != fish.hunt_from:
            self.strike_failures += 1

    def pair(self, a, b):
        if a.kind != c.HUNTER:
            return super().pair(a, b)
        before = a.energy + b.energy
        child = super().pair(a, b)
        if child is not None:
            self.energy_donated += before - (a.energy + b.energy)
            self.start_energy += child.energy
        return child

    def die(self, fish, cause):
        if fish.kind == c.HUNTER:
            self.energy_at_death += fish.energy
            if (
                cause == "starved"
                and fish.uid in self.fed_ids
                and self.tick < fish.hunt_from
            ):
                self.fed_starved_on_cooldown += 1
        super().die(fish, cause)

    def step(self):
        hunters = [fish for fish in self.fish if fish.kind == c.HUNTER]
        super().step()
        self.energy_spent += c.DT * sum(
            fish.metabolism(self.settings.thinking) for fish in hunters
        )

    @property
    def hunters(self):
        k = c.HUNTER
        return (
            self.settings.founders[k]
            + self.births[k]
            - self.aged[k]
            - self.starved[k]
            - self.eaten[k]
        )

    def summary(self):
        """Credit each parent half a child. Living cohorts have incomplete follow-up."""
        lives = [fish for fish in self.pedigree.values() if fish.kind == c.HUNTER]
        deaths = [fish.died_at for fish in lives if fish.died_at is not None]
        living = self.hunters
        row = {
            "seed": self.settings.seed,
            "elapsed_s": self.tick / c.HZ,
            "first_death_s": min(deaths) / c.HZ if deaths else None,
            "last_death_s": max(deaths) / c.HZ if deaths else None,
            "extinction_s": max(deaths) / c.HZ if deaths and not living else None,
            "alive": living,
            "aged": self.aged[c.HUNTER],
            "starved": self.starved[c.HUNTER],
            "fed_starved_on_cooldown": self.fed_starved_on_cooldown,
            "caught": self.eaten[c.HUNTER],
            "births": self.births[c.HUNTER],
            "kills": sum(self.eaten),
            "missed_strikes": self.strike_failures,
            "fed": len(self.fed_ids),
            "fertile": len(self.fertile_ids),
            "courted": len(self.courting_ids),
            "parents": sum(f.broods > 0 for f in lives),
            "hunter_seconds": sum((f.died_at or self.tick) - f.born_at for f in lives)
            / c.HZ,
            "entry_energy": self.start_energy,
            "food_energy": self.energy_in,
            "metabolism": self.energy_spent,
            "donated": self.energy_donated,
            "death_energy": self.energy_at_death,
            "living_energy": sum(f.energy for f in lives),
            "capacity_ticks": self.capacity_ticks,
        }
        for label in (
            "total",
            "ready_by_age",
            "fertile",
            "courting",
            "mate_out_of_sight",
            "can_hunt",
            "prey_visible",
            "pursuing",
        ):
            row[f"decisions_{label}"] = self.decisions[label]
        for kind, name in enumerate(c.NAMES):
            if kind != c.HUNTER:
                row[f"kills_{name.lower()}"] = self.eaten[kind]
        for group, founders in (("founders", True), ("offspring", False)):
            cohort = [f for f in lives if (f.generation == 0) == founders]
            row[group] = len(cohort)
            row[f"{group}_alive"] = sum(f.died_at is None for f in cohort)
            row[f"{group}_starved"] = sum(f.cause == "starved" for f in cohort)
            row[f"{group}_parents"] = sum(f.broods > 0 for f in cohort)
            row[f"{group}_child_shares"] = sum(f.broods for f in cohort) / 2
        return row


def audit(settings: Settings, seconds: int = 600):
    """Stop at extinction. Later checkpoints stay at zero because no fish immigrate."""
    world = ObservedWorld(settings)
    history = {}
    for mark in sorted({s for s in CHECKPOINTS if s < seconds} | {seconds}):
        while world.tick < mark * c.HZ and world.hunters:
            world.step()
        history[f"alive_{mark}s"] = world.hunters
    return world.summary() | history


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, default=Path("output/predator-audit/summary.csv")
    )
    parser.add_argument("--reef", choices=REEFS, default="baseline")
    parser.add_argument("--first", type=int, default=5001)
    parser.add_argument("--seeds", type=int, default=32)
    parser.add_argument("--seconds", type=int, default=600)
    args = parser.parse_args()
    if args.seconds <= 0 or args.seeds <= 0:
        parser.error("Choose positive counts for seeds and seconds")
    start = perf_counter()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8", newline="") as stream:
        for i in range(args.seeds):
            row = audit(replace(REEFS[args.reef], seed=args.first + i), args.seconds)
            if i == 0:
                writer = csv.DictWriter(
                    stream, lineterminator="\n", fieldnames=list(row)
                )
                writer.writeheader()
            writer.writerow(row)
            stream.flush()
            print(
                f"{row['seed']}  {row['elapsed_s']} s  {row['alive']} alive  {perf_counter() - start:.1f} s wall",
                flush=True,
            )


if __name__ == "__main__":
    main()
