"""Film the results without changing the state of a reef."""

import csv
from math import cos, sin

import pygame
from evolution import constants as c
from films.kit import FPS, SIZE, smooth

from . import ROOT
from .camera import Camera, Lens, arc, blur, dim, icon, ink, meter, mix, ramp
from .cove import cove, family
from .endings import lagoon, last_hunts
from .inlet import delta, inlet
from .supply import supply


def strike(seconds):
    shot = Camera("baseline", 5001)
    lens = Lens()
    frame = pygame.Surface(SIZE)
    hunter, prey = 74, 357
    keys = [
        (0, 68.2),
        (2.6, 71.05),
        (4.5, 71.8),
        (6.1, 72.15),
        (8.2, 72.9),
        (16.4, 81.5),
        (21, 82.6),
    ]
    for i in range(seconds * FPS):
        t = i / FPS
        time = ramp(t, keys)
        shot.seek(time)
        focus = mix(
            shot.pos(hunter),
            shot.pos(prey),
            0.38 * smooth(t, 1.1, 3.8) * (1 - smooth(t, 3.8, 5.6)),
        )
        zoom = (
            4.8
            + 6.6 * smooth(t, 0.2, 4.7)
            - 4 * smooth(t, 6.6, 11.8)
            + 2 * smooth(t, 13, 16.3)
            - 4 * smooth(t, 16.4, 21)
        )
        shot.follow(focus, zoom, 0.24)
        shot.draw(frame, t, (hunter, prey), 0.19 + 0.32 * smooth(t, 12.5, 16.4))
        lens.finish(frame, t, shot)
        lens.fx.burst(frame, shot.tank.screen(shot.pos(prey)), 310, t - 4.5, seed=prey)
        lens.scatter(frame, shot.tank.screen(shot.pos(hunter)), t - 16.4)
        meter(
            frame,
            shot.energy(hunter),
            smooth(t, 6.2, 7.4) * (1 - smooth(t, 16.8, 17.4)),
        )
        ink(
            frame,
            "The Last Hunter",
            (960, 523),
            124,
            smooth(t, 17.5, 18.55),
            title=True,
        )
        dim(frame, 1 - smooth(t, 0, 0.7) + smooth(t, 20.35, 21))
        yield frame
    fish = shot.world.pedigree[hunter]
    if (fish.cause, fish.died_at, shot.world.pedigree[prey].died_at) != (
        "starved",
        815,
        718,
    ):
        raise ValueError("The opening hunt changed. Recheck the film cues.")


def extinction(frame, rows, t):
    time = 225 * smooth(t, 0.5, 9.5)
    live = 0
    for i, row in enumerate(rows):
        died = float(row["extinction_s"])
        alive = 1 - smooth(time, died - 5, died)
        live += time < died
        line, slot = divmod(i, 8)
        x = (
            281
            + slot * 190
            + 68 * (line % 2)
            + 18 * sin(i + 0.78 * t)
            - 65 * cos(t * 0.25)
        )
        y = 213 + line * 146 + 23 * cos(i * 1.3 + 1.6 * t)
        if alive:
            icon(
                frame,
                c.HUNTER,
                (x, y),
                115 * alive,
                -0.15 + sin(t + i) * 0.12,
                5 * t + i,
            )
        else:
            pygame.draw.aacircle(frame, (60, 105, 117), (x, y), 3.7)
    ink(frame, live, (960, 851), 126)


def missing(seconds):
    with (ROOT / "results/predators.csv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    coverage = sum(float(r["food_energy"]) for r in rows) / sum(
        float(r["metabolism"]) for r in rows
    )
    shot = Camera("baseline", 5001)
    frame = pygame.Surface(SIZE)
    lens = Lens()
    for i in range(seconds * FPS):
        t = i / FPS
        if t < 10.8:
            shot.follow(1460 + 880j + 80 * t, 2.1, 0.5)
            shot.tank.water.draw(frame, t, window=shot.tank.camera.window)
            blur(frame)
            dim(frame, 0.49)
            lens.finish(frame, t, shot)
            extinction(frame, rows, t)
            dim(frame, 1 - smooth(t, 0, 0.55) + smooth(t, 10.2, 10.8))
        elif t < 21.8:
            shot.seek(62 + (t - 10.8) * 0.82)
            shot.follow(shot.pos(74), 4.3 + 1.9 * smooth(t, 11, 15), 0.23)
            shot.draw(frame, t)
            fade = smooth(t, 14.4, 15.7)
            dim(frame, 0.59 * fade)
            lens.finish(frame, t, shot)
            arc(frame, coverage * smooth(t, 14.6, 18.95), fade)
            dim(frame, 1 - smooth(t, 10.8, 11.3) + smooth(t, 21.2, 21.8))
        else:
            shot.seek(157.4 + 0.72 * (t - 21.8))
            a, b = 439, 364
            if i == round(21.8 * FPS):
                shot.focus = None
            shot.follow(
                (shot.pos(a) + shot.pos(b)) / 2, 3.2 + 5.5 * smooth(t, 24.7, 26.8), 0.27
            )
            shot.draw(frame, t, (a, b, 636), 0.29)
            lens.finish(frame, t, shot)
            if t >= 26.4:
                lens.fx.burst(
                    frame, shot.tank.screen(shot.pos(636)), 215, t - 26.38, seed=636
                )
            dim(frame, 1 - smooth(t, 21.8, 22.3) + smooth(t, 27.5, 28))
        yield frame


SCENES = {
    "14-strike": strike,
    "15-missing": missing,
    "16-cove": cove,
    "17-family": family,
    "18-inlet": inlet,
    "18b-delta": delta,
    "19-lagoon": lagoon,
    "19b-supply": supply,
    "20-last-hunts": last_hunts,
}
