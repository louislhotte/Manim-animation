import argparse
from dataclasses import replace
from datetime import datetime
from pathlib import Path

import pygame
from evolution import constants as c
from evolution.experiments import load_experiment, run_experiment
from evolution.footage import FPS, SIZE, reef_frames
from evolution.record import encode
from evolution.simulation import Settings, World
from evolution.viewer import SIZE as VIEW_SIZE
from evolution.viewer import Viewer, watch


def parse():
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
    parser.add_argument(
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
        "--algae", type=float, dest="algae_rate", help="New algae per second."
    )
    parser.add_argument(
        "--digestion", type=float, help="Seconds between successful hunts."
    )
    parser.add_argument("--thinking", action=argparse.BooleanOptionalAction)
    parser.add_argument("--schooling", action=argparse.BooleanOptionalAction)
    args = parser.parse_args()
    if args.out and not args.headless:
        parser.error("--out requires --headless")
    if args.founders is not None:
        args.founders = tuple(args.founders)
    try:
        base, duration, interval = (
            load_experiment(args.replay) if args.replay else (Settings(), None, 5)
        )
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


def main():
    args, settings, duration, interval = parse()
    if args.headless:
        seconds = duration if duration is not None else 300
        path = args.out or Path("output") / datetime.now().strftime(
            "reef-%Y%m%d-%H%M%S-%f"
        )
        if (path / "settings.json").exists() or (path / "population.csv").exists():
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
