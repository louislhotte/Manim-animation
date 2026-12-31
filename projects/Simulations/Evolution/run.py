import argparse
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pygame
from evolution import constants as c
from evolution.ecology import REEFS
from evolution.experiments import load_experiment, run_experiment
from evolution.footage import FPS, SIZE, reef_frames
from evolution.record import encode
from evolution.settings import lifespan_trial
from evolution.simulation import World
from evolution.viewer import SIZE as VIEW_SIZE
from evolution.viewer import Viewer, watch


def parse(argv=None):
    parser = argparse.ArgumentParser(description="Explore a seeded aquatic ecosystem.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--headless",
        action="store_true",
        help="Save an experiment and print survivors.",
    )
    mode.add_argument(
        "--video", type=Path, metavar="MP4", help="Export just the aquarium at 1080p30."
    )
    mode.add_argument(
        "--snapshot",
        type=Path,
        metavar="PNG",
        help="Render a single frame of the viewer.",
    )
    parser.add_argument("--out", type=Path, help="Directory for a headless run.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--reef",
        choices=REEFS,
        help="Use a measured environment from the predator and dominance experiments.",
    )
    source.add_argument(
        "--lifespan-trial",
        action="store_true",
        help="Start matched short- and long-lived Shoal cohorts. Other flags override this preset.",
    )
    source.add_argument(
        "--replay",
        type=Path,
        help="Load settings and duration from a saved experiment.",
    )
    parser.add_argument(
        "--seconds", type=int, help="Stop at this many simulated seconds."
    )
    parser.add_argument("--seed", type=int)
    parser.add_argument("--founders", type=int, nargs=len(c.NAMES), metavar=c.NAMES)
    parser.add_argument(
        "--mutation", type=float, help="Probability per inherited trait, from 0 to 1."
    )
    parser.add_argument(
        "--algae",
        type=float,
        dest="algae_rate",
        help="Total new food per second across the reef.",
    )
    parser.add_argument(
        "--digestion", type=float, help="Seconds between successful hunts."
    )
    parser.add_argument("--thinking", action=argparse.BooleanOptionalAction)
    parser.add_argument("--schooling", action=argparse.BooleanOptionalAction)
    parser.add_argument(
        "--map-scale",
        type=int,
        choices=(1, 2, 3),
        help="Multiply both reef dimensions.",
    )
    parser.add_argument(
        "--habitats",
        action=argparse.BooleanOptionalAction,
        help="Split food into algae and plankton and give small fish kelp shelter.",
    )
    parser.add_argument(
        "--variation",
        type=float,
        help="Founder body, fin and tail variation from 0 to 0.4.",
    )
    parser.add_argument(
        "--brood-limit",
        type=int,
        help="Births allowed per parent. Zero removes the limit.",
    )
    parser.add_argument(
        "--lifespan-min", type=int, help="Minimum age limit in seconds."
    )
    parser.add_argument(
        "--lifespan-max", type=int, help="Maximum age limit in seconds."
    )
    parser.add_argument(
        "--split-lifespan",
        action=argparse.BooleanOptionalAction,
        help="Split founders of each species between the two lifespan limits.",
    )
    parser.add_argument(
        "--subsidy",
        action=argparse.BooleanOptionalAction,
        help="Let retired grazers and filter feeders eat without depleting food.",
    )
    args = parser.parse_args(argv)
    if args.out and not args.headless:
        parser.error("--out requires --headless")
    if args.founders is not None:
        args.founders = tuple(args.founders)
    try:
        if args.replay:
            base, duration, interval = load_experiment(args.replay)
        else:
            base = (
                lifespan_trial()
                if args.lifespan_trial
                else REEFS[args.reef or "baseline"]
            )
            duration, interval = None, 5
        overrides = {
            k: v for k, v in vars(args).items() if k in vars(base) and v is not None
        }
        settings = replace(base, **overrides)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    if args.seconds is not None:
        duration = args.seconds
    if duration is not None and (duration < 0 or (args.video and duration == 0)):
        parser.error("Choose a nonnegative duration, or at least one second for video.")
    return args, settings, duration, interval


def main(argv=None):
    args, settings, duration, interval = parse(argv)
    if args.headless:
        seconds = duration if duration is not None else 300
        path = args.out or Path("output") / datetime.now().strftime(
            "reef-%Y%m%d-%H%M%S-%f"
        )
        if any(
            (path / name).exists()
            for name in ("settings.json", "population.csv", "lineage.csv")
        ):
            raise SystemExit(
                "This experiment already exists. Choose a fresh --out directory."
            )
        result = run_experiment(settings, seconds, path, interval)
        print(f"Seed {settings.seed}   /   {seconds} s   /   {path.resolve()}")
        print("   ".join(f"{name} {count}" for name, count in result.items()))
    elif args.video:
        encode(args.video, reef_frames(World(settings), duration or 20), FPS, SIZE)
    elif args.snapshot:
        viewer = Viewer(settings)
        viewer.advance_to((duration or 0) * c.HZ)
        surface = pygame.Surface(VIEW_SIZE)
        viewer.draw(surface)
        args.snapshot.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(surface, args.snapshot)
    else:
        watch(settings, duration)


if __name__ == "__main__":
    main()
