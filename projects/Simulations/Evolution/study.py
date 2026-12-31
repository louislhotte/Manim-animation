"""Run independent, matched replicates and retain the rows for every seed."""

import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

from evolution import habitat, lifespan, selection

STUDIES = {
    "lifespan": (lifespan.replicate, 1001, 128),
    "limits": (lifespan.low_limits, 1001, 128),
    "habitat": (habitat.replicate, 2001, 48),
    "supply": (habitat.richer_reef, 2001, 48),
    "selection": (selection.replicate, 3001, 64),
}


def run(output, replicate, first, count):
    if count <= 0:
        raise ValueError("Choose at least one seed")
    output.mkdir(parents=True, exist_ok=True)
    if (output / "trials.csv").exists():
        raise FileExistsError("Choose a new directory to preserve the existing trials.")
    start = perf_counter()
    pending = output / "completed"
    pending.mkdir(exist_ok=True)
    for i, seed in enumerate(range(first, first + count), start=1):
        block = pending / f"{seed}.json"
        if block.exists():
            raise FileExistsError(
                f"Results already exist for {seed}. Choose a new output directory."
            )
        data = list(replicate(seed))
        block.write_text(json.dumps(data, allow_nan=False) + "\n")
        if i == 1 or i % 5 == 0 or i == count:
            print(
                f"{i}/{count} seeds   /   {len(data) * i} measurements   /   {perf_counter() - start:.1f} s",
                flush=True,
            )
    with (output / "trials.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        for seed in range(first, first + count):
            writer.writerows(json.loads((pending / f"{seed}.json").read_text()))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=(*STUDIES, "all"))
    parser.add_argument("--first", type=int)
    parser.add_argument("--seeds", type=int)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    batch = args.study == "all"
    for name in STUDIES if batch else (args.study,):
        replicate, first, count = STUDIES[name]
        output = args.out / name if batch else args.out
        print(f"Running {name}", flush=True)
        run(
            output,
            replicate,
            first if args.first is None else args.first,
            count if args.seeds is None else args.seeds,
        )


if __name__ == "__main__":
    main()
