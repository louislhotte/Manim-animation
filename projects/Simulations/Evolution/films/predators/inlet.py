"""Film the same inlet under three seeds from the one-hour follow-up."""

import csv
from collections import Counter
from copy import deepcopy
from math import sin

import pygame
from evolution import constants as c
from films.kit import FPS, SIZE, smooth

from . import ROOT
from .camera import Camera, Lens, dim, ink
from .cove import cut

PANELS = ((7001, 0), (7003, 2), (7006, 3))
WIDTH = SIZE[0] // len(PANELS)
END = 3600
START = END - 6


def subject(shot, kind):
    """Choose a visible swimmer that lives through the uninterrupted shot."""
    forecast = deepcopy(shot.world)
    clear = {f.uid: float("inf") for f in forecast.fish if f.kind == kind}
    for _ in range((END - START) * c.HZ):
        forecast.step()
        for uid in clear:
            fish = forecast.pedigree[uid]
            x, y = fish.pos.real, fish.pos.imag
            clearance = min(x, forecast.width - x, y, forecast.height - y)
            clear[uid] = min(clear[uid], clearance if fish.died_at is None else -1)
    return max(clear, key=clear.get)


def triptych(frame, lens, shots, counts, t):
    canvas = pygame.Surface(SIZE)
    for index, (shot, uid) in enumerate(shots):
        fish = shot.world.pedigree[uid]
        at = (16.2, 20.8, 24.4)[index]
        local = t - at
        focus = smooth(local, -1, 0.1) * (1 - smooth(local, 2.4, 3.8))
        pan = smooth(t, 10.6 + index * 0.47, 11.8 + index * 0.47)
        shot.seek(START + 6 * (t - 10.6) / (32 - 10.6))
        desired = (204 + 82 * focus + 18 * sin(t * 0.62 + index)) / (
            1.5 * fish.genes.length
        )
        shot.follow(shot.pos(uid), max(1.7, desired), 0.34)
        shot.draw(canvas, t, (uid,), 0.34)
        lens.fx.draw(canvas, t, camera=shot.tank.camera)
        lens.front.draw(canvas, t, camera=shot.tank.camera, intensity=0.72)
        dim(canvas, 0.25 * (1 - focus) * (1 - smooth(t, 26.8, 28.2)))
        x, y = shot.tank.screen(shot.pos(uid))
        crop = pygame.Rect(
            max(0, min(SIZE[0] - WIDTH, x - WIDTH // 2)), 0, WIDTH, SIZE[1]
        )
        reveal = round((1 - pan) * SIZE[1])
        frame.blit(canvas, (WIDTH * index, reveal), crop)
        if index:
            pygame.draw.line(
                frame, "#123847", (WIDTH * index, 0), (WIDTH * index, SIZE[1]), 4
            )
        ink(
            frame,
            counts[c.NAMES[fish.kind]],
            (WIDTH * index + WIDTH // 2, 867),
            134,
            smooth(local, -0.04, 0.59) * (1 - smooth(t, 30.5, 31.5)),
            c.COLORS[fish.kind],
        )


def inlet(seconds):
    frame = pygame.Surface(SIZE)
    lens = Lens()
    shot = Camera("inlet", 7001)
    for i in range(round(5.3 * FPS)):
        t = i / FPS
        shot.seek(t * 0.83)
        shot.follow(670 + 330j, 2.5 - 1.42 * smooth(t, 0, 4.5))
        shot.draw(frame, t)
        lens.finish(frame, t, shot)
        cut(frame, t, 0, 5.3, 0.46)
        yield frame
    shot = Camera("shared", 7001)
    for i in range(round(5.3 * FPS), round(10.6 * FPS)):
        t = i / FPS
        shot.seek(895 + t - 5.3)
        shot.follow(600 + 380j, 1.3 + 2.67 * smooth(t, 5.3, 10.6))
        shot.draw(frame, t)
        lens.finish(frame, t, shot)
        cut(frame, t, 5.3, 10.6, 0.4)
        yield frame
    with (ROOT / "results/inlet-hour.csv").open(encoding="utf-8") as source:
        rows = [r for r in csv.DictReader(source) if int(r["seconds"]) == END]
    counts = Counter(r["dominant"] for r in rows)
    shots = []
    for seed, kind in PANELS:
        shot = Camera("inlet", seed)
        shot.seek(START)
        shots.append((shot, subject(shot, kind)))
    for i in range(round(10.6 * FPS), seconds * FPS):
        t = i / FPS
        frame.fill("#011926")
        triptych(frame, lens, shots, counts, t)
        cut(frame, t, 10.6, seconds, 0.51)
        yield frame
    for (shot, _), (seed, kind) in zip(shots, PANELS, strict=True):
        row = next(r for r in rows if int(r["seed"]) == seed)
        if (
            shot.world.population() != tuple(int(row[k]) for k in c.NAMES)
            or row["dominant"] != c.NAMES[kind]
        ):
            raise ValueError(f"Check the final inlet population for seed {seed}")


def delta(seconds):
    """Use four matched censuses from the first 32 delta seeds."""
    frame = pygame.Surface(SIZE)
    canvas = pygame.Surface(SIZE)
    lens = Lens()
    panels = ((7004, 0), (7003, 2), (7001, 3), (7028, 4))
    with (ROOT / "results/delta-hour.csv").open(encoding="utf-8") as source:
        counts = {
            int(r["seed"]): r["dominant"]
            for r in csv.DictReader(source)
            if r["reef"] == "delta" and int(r["seconds"]) == END
        }
    shots = []
    for seed, kind in panels:
        if counts[seed] != c.NAMES[kind]:
            raise ValueError(f"Check the delta majority for seed {seed}")
        shot = Camera("delta", seed)
        shot.seek(START)
        shots.append((shot, subject(shot, kind)))
    for i in range(seconds * FPS):
        t = i / FPS
        frame.fill("#041522")
        open_frame = smooth(t, 10.36, 12.95)
        for k, (shot, uid) in enumerate(shots):
            if k != 3 and open_frame == 1:
                continue
            shot.seek(START + (END - START) * t / seconds)
            fish = shot.world.pedigree[uid]
            camera_move = smooth(t, 2.4 + 0.34 * k, 7.85 + 0.28 * k)
            zoom = (
                1.36 + (max(1.86, 331 / (1.5 * fish.genes.length)) - 1.36) * camera_move
            )
            shot.follow(shot.pos(uid), zoom, 0.38)
            shot.draw(canvas, t, (uid,), 0.23 + 0.18 * camera_move)
            lens.finish(canvas, t, shot, 0.8)
            dim(canvas, 0.32 * (1 - smooth(t, 3.54, 4.52)))
            pos = (k % 2 * 962, k // 2 * 542)
            size = (958, 538)
            if k == 3:
                size = (958 + round(962 * open_frame), 538 + round(542 * open_frame))
                pos = (SIZE[0] - size[0], SIZE[1] - size[1])
            frame.blit(pygame.transform.smoothscale(canvas, size), pos)
        ink(
            frame,
            "12 s",
            (960, 540),
            136,
            smooth(t, 0.23, 1.1) * (1 - smooth(t, 3.3, 4.4)),
            title=True,
        )
        cut(frame, t, 0, seconds, 0.52)
        yield frame
