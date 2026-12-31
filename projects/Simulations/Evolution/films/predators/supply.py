"""Compare paired lagoon runs with different rates of algae growth."""

import csv
from math import cos, sin, tau

import pygame
from evolution.aquarium import rosette
from evolution.ecology import REEFS
from films.kit import FPS, SIZE, smooth

from . import ROOT
from .camera import Camera, Lens, blur, dim, ink
from .cove import cut

REEF_ORDER = ("lean", "lagoon", "rich")
CHECKPOINTS = ((5.0, 300), (8.4, 600), (11.0, 900), (16.15, 1800))


def comparison():
    runs = {}
    for filename in ("lagoon", "lagoon-food"):
        with (ROOT / f"results/{filename}.csv").open(encoding="utf-8") as source:
            for row in csv.DictReader(source):
                key = row["reef"], int(row["seconds"]), int(row["seed"])
                runs[key] = int(row["coexist"])
    return {
        (reef, at): [runs[reef, at, seed] for seed in range(7301, 7333)]
        for reef in REEF_ORDER
        for _, at in CHECKPOINTS
    }


def ring(frame, center, results, age, reveal, rate, t):
    x, y = center
    leaf = rosette(24)
    frame.blit(leaf, leaf.get_rect(center=(x - 81, y - 316)))
    ink(frame, f"{rate}/s", (x + 38, y - 316), 57, color="#cbf497")
    for seed, active in enumerate(results):
        angle = tau * seed / len(results)
        spread = 239 + 2.8 * sin(3 * angle + 1.65 * t)
        open_ring = smooth(reveal, seed * 0.024, seed * 0.024 + 0.45)
        radius = spread * open_ring
        cx = round(x + radius * sin(angle))
        cy = round(y - radius * cos(angle))
        if open_ring < 0.04:
            continue
        if active:
            size = (14 + 3 * sin(3 * t + angle)) * open_ring
            pygame.draw.aacircle(frame, "#823e36", (cx, cy), size + 2)
            pygame.draw.aacircle(frame, "#ff8861", (cx, cy), size)
            pygame.draw.aacircle(frame, "#ffdc9a", (cx - 3, cy - 3), size * 0.44)
        else:
            pygame.draw.aacircle(frame, "#507782", (cx, cy), 7 * open_ring)
    ink(
        frame,
        sum(results),
        center,
        156,
        smooth(reveal, 0.4, 1.16) * (0.36 + 0.64 * smooth(age, 0, 0.3)),
        "#ffb386" if any(results) else "#b1d0d5",
    )


def supply(seconds):
    shot = Camera("rich", 7301)
    lens = Lens()
    frame = pygame.Surface(SIZE)
    runs = comparison()
    for i in range(seconds * FPS):
        t = i / FPS
        shot.seek(min(t * 0.6, 7.6))
        shot.follow(shot.pos(92), 8.6 - 6.8 * smooth(t, 2.9, 6.1), 0.26)
        shot.draw(frame, t, (92,), 0.22)
        shade = smooth(t, 3.78, 4.94)
        if shade:
            blur(frame, round(500 - 394 * shade))
            dim(frame, 0.69 * shade)
        lens.finish(frame, t, shot, 1 - 0.17 * shade)
        if t >= 4.52:
            at, seconds_in = max(
                (k for k in CHECKPOINTS if k[0] <= t), default=CHECKPOINTS[0]
            )
            for index, name in enumerate(REEF_ORDER):
                reveal = t - 4.52 - index * 0.32
                if reveal > 0:
                    ring(
                        frame,
                        (354 + index * 606, 543),
                        runs[name, seconds_in],
                        t - at,
                        reveal,
                        REEFS[name].algae_rate,
                        t,
                    )
            ink(
                frame,
                f"{seconds_in // 60} min",
                (960, 923),
                80,
                smooth(t, 5.1, 5.68),
                title=True,
            )
        cut(frame, t, 0, seconds, 0.57)
        yield frame
