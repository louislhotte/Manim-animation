"""Reproducible tour driven through the viewer's normal input events."""

import pygame
from evolution import constants as c
from evolution.dialog import PRESET, START
from evolution.lineage import CLOSE
from evolution.map_controls import REEF
from evolution.settings import Settings, lifespan_trial
from evolution.viewer import ACTIONS, COMPARE, FOLLOW, RATES
from evolution.viewer import SIZE as VIEW_SIZE
from evolution.viewer import Viewer

from .kit import FPS, SIZE, record, smooth

DURATION = 26


def click(viewer, point):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        viewer.handle(pygame.event.Event(kind, button=1, pos=point))


def cursor(surface, point, elapsed):
    shift = pygame.Vector2(point)
    shape = [(0, 0), (2, 29), (9, 23), (15, 35), (21, 32), (15, 20), (26, 19)]
    polygon = [shift + p for p in shape]
    pygame.draw.polygon(surface, "#f8fffb", polygon)
    pygame.draw.lines(surface, "#112b36", True, polygon, 2)
    if 0 <= elapsed < 0.5:
        pygame.draw.aacircle(surface, "#79ffcc", point, round(10 + elapsed * 50), 2)


def frames():
    app = Viewer(Settings())
    app.advance_to(20 * c.HZ)
    surface = pygame.Surface(VIEW_SIZE)
    origin = pygame.Vector2(851, 635)
    actions = {
        2 * FPS: ACTIONS["play"].center,
        5 * FPS: FOLLOW.center,
        6 * FPS: ACTIONS["play"].center,
        9 * FPS: COMPARE.center,
        14 * FPS: CLOSE.center,
        15 * FPS: ACTIONS["new"].center,
        17 * FPS: PRESET.center,
        20 * FPS: START.center,
        21 * FPS: RATES[-1].center,
    }
    last = -FPS
    for i in range(DURATION * FPS):
        if i and not app.paused and not app.dialog and not app.gallery:
            app.advance_to(app.instant + c.HZ * app.speed / FPS)
        if i == 2 * FPS:
            chosen = max(
                app.world.fish, key=lambda f: len(set(f.changes).intersection(c.SHAPE))
            )
            position = app.reef.pose(chosen, app.fraction)[0]
            x, y = app.reef.screen(position)
            actions[3 * FPS] = (REEF.x + x, REEF.y + y)
        if i in actions:
            origin = pygame.Vector2(actions[i])
            click(app, actions[i])
            last = i
        if i == 3 * FPS and app.selected != chosen.uid:
            raise RuntimeError("The cursor missed the selected swimmer")
        if i == 9 * FPS and not app.gallery:
            raise RuntimeError("The parent comparison did not open")
        if i == 20 * FPS and (
            not app.compare_ages or app.world.settings != lifespan_trial()
        ):
            raise RuntimeError("The lifespan comparison did not start")
        target = min((step for step in actions if step > i), default=None)
        mouse = origin
        if target:
            mouse = origin.lerp(actions[target], smooth(i, target - 0.64 * FPS, target))
        point = (round(mouse.x), round(mouse.y))
        app.draw(surface, point)
        cursor(surface, point, (i - last) / FPS)
        yield pygame.transform.smoothscale(surface, SIZE)


if __name__ == "__main__":
    record("12-laboratory", frames())
