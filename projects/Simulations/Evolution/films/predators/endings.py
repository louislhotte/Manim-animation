"""Reproduce the successful thirty-minute census and the final two hunts."""

import csv
from collections import defaultdict
from math import sin

import pygame
from evolution import constants as c
from films.kit import FPS, SIZE, smooth

from . import ROOT
from .camera import Camera, Lens, blur, dim, icon, ink, mix, ramp
from .cove import cut, follow_glint


def histories():
    paths = defaultdict(lambda: [12])
    successes = defaultdict(int)
    with (ROOT / "results/lagoon.csv").open(encoding="utf-8") as source:
        for record in csv.DictReader(source):
            paths[int(record["seed"])].append(int(record["Lance"]))
            successes[int(record["seconds"])] += int(record["coexist"])
    return paths, successes


def lines(frame, t, paths, successes):
    progress = ramp(t, [(19.2, 0), (20.5, 0), (24.2, 6), (25.69, 6), (27.55, 12)])
    if progress <= 0:
        return
    x0, y0 = 231, 837
    step = 122
    scale = 500 / max(max(track) for track in paths.values())
    cursor = round(x0 + step * progress)
    pygame.draw.line(frame, "#3d626b", (x0, y0), (x0 + step * 12, y0), 2)
    for k, history in enumerate(paths.values()):
        at = int(progress)
        points = [
            (x0 + i * step, round(y0 - value * scale))
            for i, value in enumerate(history[: at + 1])
        ]
        v = mix(history[at], history[min(at + 1, 12)], progress - at)
        points.append((cursor, y0 - round(v * scale)))
        color = ("#e87e68", "#ea956d", "#f0b879")[k % 3] if v else "#b98886"
        pygame.draw.aalines(frame, color, False, points)
        if v:
            pygame.draw.aacircle(frame, "#fff4cd", points[-1], 5)
    pygame.draw.line(frame, "#c0f1ed", (cursor, 315), (cursor, 864), 2)
    ink(frame, f"{round(progress * 2.5)} min", (cursor, 915), 53)
    if t < 25.69:
        target = 900
        opacity = smooth(t, 23.76, 24.21) * (1 - smooth(t, 25.35, 25.69))
    else:
        target = 1800
        opacity = smooth(t, 27.23, 27.56)
    ink(frame, f"{successes[target]} / {len(paths)}", (960, 188), 139, opacity)


def lagoon(seconds):
    shot = Camera("lagoon", 17)
    paths, successes = histories()
    lens = Lens()
    frame = pygame.Surface(SIZE)
    for i in range(seconds * FPS):
        t = i / FPS
        if t < 13.05:
            moment = 1778 + (t - 9.28) * 0.55
            shot.seek(moment)
            a, b, child = 4004, 4146, 4180
            center = (shot.pos(a) + shot.pos(b)) / 2
            if t >= 9.28:
                center = mix(center, shot.pos(child), smooth(t, 9.28, 9.8))
            zoom = 1.6 + 3.4 * smooth(t, 3.8, 9.65)
            shot.follow(center, zoom, 0.28)
            shot.draw(frame, t, (a, b) if t < 9.28 else (child,), 0.31)
            lens.finish(frame, t, shot)
            if t >= 9.28:
                fish = shot.world.pedigree[child]
                pos = shot.tank.screen(shot.pos(child))
                lens.fx.burst(frame, pos, 218, t - 9.28, seed=child)
                follow_glint(frame, pos, t - 9.28, fish.genes.length * shot.tank.scale)
            cut(frame, t, 0, 13.05, 0.5)
        elif t < 19.2:
            shot.seek(1800 + min(0, t - 14.55))
            shot.follow(640 + 360j, 1 + 0.84 * (1 - smooth(t, 13.05, 14.55)), 0.5)
            hunters = [f.uid for f in shot.world.fish if f.kind == c.HUNTER]
            shot.draw(frame, t, hunters, 0.37)
            lens.finish(frame, t, shot)
            for uid in hunters:
                pos = shot.tank.screen(shot.pos(uid))
                pygame.draw.aacircle(frame, "#ffcc7e", pos, 59 + 3 * sin(5 * t), 2)
            if t >= 14.55:
                pop = shot.world.population()
                ink(frame, "30:00", (960, 139), 96, smooth(t, 14.5, 14.98), title=True)
                for x, kind, at in [(499, 1, 15.55), (1408, 4, 17.29)]:
                    k = smooth(t, at - 0.14, at + 0.18)
                    if k:
                        icon(frame, kind, (x - 116, 139), 144 * k, -0.05, 4 * t)
                        ink(frame, pop[kind], (x + 90, 139), 105, k, c.COLORS[kind])
            cut(frame, t, 13.05, 19.2)
        else:
            shot.seek(1800 + (t - 19.2) * 0.43)
            shot.follow(784 + 349j, 1.8 + 0.14 * (t - 19.2))
            shot.draw(frame, t, shade=0.76)
            blur(frame, 192)
            lens.finish(frame, t, shot, 0.82)
            lines(frame, t, paths, successes)
            cut(frame, t, 19.2, seconds, 0.55)
        yield frame


def final_chase(shot, lens, frame, t, at, instant, hunter, prey, zoom, start):
    moment = instant + (t - at) * 0.54
    shot.seek(moment)
    center = mix(
        shot.pos(hunter),
        shot.pos(prey),
        0.38 * smooth(t, at - 2.1, at - 0.4) * (1 - smooth(t, at - 0.4, at + 0.66)),
    )
    shot.follow(center, 1.9 + zoom * smooth(t, start, at + 0.13), 0.24)
    shot.draw(frame, t, (hunter, prey), 0.31)
    lens.finish(frame, t, shot)
    lens.fx.burst(frame, shot.tank.screen(shot.pos(prey)), 268, t - at, seed=prey)


def last_hunts(seconds):
    sparse = Camera("sparse", 7103)
    deep = Camera("lagoon", 17)
    lens = Lens()
    frame = pygame.Surface(SIZE)
    for i in range(seconds * FPS):
        t = i / FPS
        if t < 8.23:
            final_chase(sparse, lens, frame, t, 6.14, 966.4, 1767, 1781, 3.6, 0.32)
            cut(frame, t, 0, 8.23, 0.43)
        elif t < 14.1:
            sparse.seek(1001.2 + (t - 10.73) * 0.83)
            if t - 8.23 < 1 / FPS:
                sparse.focus = None
            sparse.follow(sparse.pos(1767), 5.24 - 4.24 * smooth(t, 10.73, 14))
            sparse.draw(frame, t, (1767,), 0.37)
            lens.finish(frame, t, sparse)
            lens.scatter(frame, sparse.tank.screen(sparse.pos(1767)), t - 10.73)
            cut(frame, t, 8.23, 14.1)
        elif t < 18.4:
            final_chase(deep, lens, frame, t, 17.52, 2024.8, 4390, 4632, 3.16, 14.1)
            cut(frame, t, 14.1, 19.2)
        else:
            deep.seek(ramp(t, [(18.4, 2025.29), (20.73, 2027.1), (seconds, 2032.2)]))
            deep.follow(deep.pos(4390), 5.06 - 4.06 * smooth(t, 20.72, 28.2))
            deep.draw(
                frame, t, (4390,) if t <= 20.73 else (), 0.25 + 0.24 * smooth(t, 26, 32)
            )
            lens.finish(frame, t, deep)
            lens.scatter(frame, deep.tank.screen(deep.pos(4390)), t - 20.73)
            dim(frame, smooth(t, 30.35, seconds - 0.18))
        yield frame
    for shot, hunter, prey, death, capture, cause in [
        (sparse, 1767, 1781, 10012, 9664, "starved"),
        (deep, 4390, 4632, 20271, 20248, "aged"),
    ]:
        lives = shot.world.pedigree
        if (lives[hunter].died_at, lives[prey].died_at, lives[hunter].cause) != (
            death,
            capture,
            cause,
        ):
            raise ValueError(f"Check the final hunt for {shot.world.settings.seed}")
    print("Final grazer population", deep.world.population()[-1], flush=True)
