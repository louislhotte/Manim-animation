from pathlib import Path

import pygame

from . import constants as c
from .dialog import START
from .footage import FPS, SIZE
from .graphics import MINT, WHITE
from .record import encode
from .simulation import Settings
from .viewer import ACTIONS, BACK, RATES, REEF
from .viewer import SIZE as VIEW_SIZE
from .viewer import Viewer


def click(viewer, position):
    viewer.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position))


def frames():
    viewer = Viewer(Settings())
    screen = pygame.Surface(VIEW_SIZE)
    viewer.advance_to(14 * c.HZ)
    for frame in range(18 * FPS):
        if frame <= 2 * FPS:
            viewer.advance_to(14 * c.HZ + frame * c.HZ / FPS)
        if frame == 2 * FPS:
            click(viewer, ACTIONS["play"].center)
            chosen = max(viewer.world.fish, key=lambda f: len(f.changes))
            x, y = viewer.reef.screen(chosen.pos)
            selected = (REEF.x + x, REEF.y + y)
        if frame == 3 * FPS:
            click(viewer, selected)
        if frame == 6 * FPS:
            click(viewer, BACK.center)
        if frame == 7 * FPS:
            click(viewer, ACTIONS["new"].center)
        if frame == 9 * FPS:
            click(viewer, viewer.dialog.fields[6].rect.center)
            viewer.handle(
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_0, unicode="0", mod=0)
            )
        if frame == 11 * FPS:
            click(viewer, START.center)
            if viewer.world.settings.mutation != 0:
                raise RuntimeError("Experiment settings did not apply")
        if frame == 13 * FPS:
            click(viewer, RATES[3].center)
        if frame == 16 * FPS:
            click(viewer, ACTIONS["energy"].center)
        if frame > 11 * FPS:
            viewer.advance_to(viewer.instant + c.HZ * viewer.speed / FPS)
        viewer.draw(screen)
        actions = {
            2: ACTIONS["play"].center,
            6: BACK.center,
            7: ACTIONS["new"].center,
            9: (1212, 324),
            11: START.center,
            13: RATES[3].center,
            16: ACTIONS["energy"].center,
        }
        if frame >= 2 * FPS:
            actions[3] = selected
        second, elapsed = divmod(frame, FPS)
        if second in actions and elapsed < 15:
            r = 9 + elapsed * 2
            pygame.draw.aacircle(
                screen, WHITE if elapsed < 5 else MINT, actions[second], r, 2
            )
        yield pygame.transform.smoothscale(screen, SIZE)


if __name__ == "__main__":
    encode(Path("shots/05-laboratory.mp4"), frames(), FPS, SIZE)
