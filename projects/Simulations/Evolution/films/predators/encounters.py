"""Export the life events of the individual hunters featured in the film."""

import argparse
import csv
from dataclasses import replace
from pathlib import Path

from evolution import constants as c
from evolution.ecology import REEFS
from evolution.simulation import World

from . import MEDIA

SUBJECTS = {
    ("baseline", 5001): (170, {74, 636}),
    ("fast", 7112): (175, {484, 502}),
    ("slow", 7112): (360, {815}),
    ("cove", 7112): (1150, {2113, 2169, 2224, 2374, 2752}),
    ("sparse", 7103): (1010, {1767}),
    ("lagoon", 17): (2035, {4180, 4271, 4390}),
}


class Follow(World):
    def __init__(self, reef, seed, subjects):
        super().__init__(replace(REEFS[reef], seed=seed))
        self.reef = reef
        self.subjects = subjects
        self.rows = []

    def log(self, fish, action, prey=None, before=None):
        self.rows.append(
            {
                "reef": self.reef,
                "seed": self.settings.seed,
                "seconds": self.tick / c.HZ,
                "hunter": fish.uid,
                "action": action,
                "generation": fish.generation,
                "parents": "+".join(map(str, fish.parents)),
                "prey": prey.uid if prey else "",
                "species": c.NAMES[prey.kind] if prey else "",
                "before": round(before, 5) if before is not None else "",
                "reserve": round(fish.reserve, 5),
            }
        )

    def eat(self, fish, others, food):
        before = fish.reserve if fish.uid in self.subjects else None
        super().eat(fish, others, food)
        if before is not None and fish.reserve > before:
            self.log(fish, "capture", self.pedigree[self.events[-1].uid], before)

    def event(self, fish, action):
        super().event(fish, action)
        if fish.uid in self.subjects:
            self.log(fish, action)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=MEDIA / "encounters.csv")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8", newline="") as stream:
        for i, ((reef, seed), (seconds, subjects)) in enumerate(SUBJECTS.items()):
            w = Follow(reef, seed, subjects)
            for _ in range(seconds * c.HZ):
                w.step()
            if i == 0:
                writer = csv.DictWriter(
                    stream, fieldnames=w.rows[0], lineterminator="\n"
                )
                writer.writeheader()
            writer.writerows(w.rows)
            stream.flush()
            print(reef, seed, len(w.rows), flush=True)


if __name__ == "__main__":
    main()
