"""Navigation for a viewport embedded in the viewer."""

import pygame

from . import constants as c
from .graphics import DARK, MINT, RULE, WHITE, label

REEF = pygame.Rect(28, 98, 1184, 666)
MINIMAP = pygame.Rect(46, 641, 192, 108)
ZOOM_OUT = pygame.Rect(44, 114, 42, 38)
FIT = pygame.Rect(87, 114, 86, 38)
ZOOM_IN = pygame.Rect(174, 114, 42, 38)


class Navigation:
    def __init__(self, tank):
        self.tank = tank
        self.camera = tank.camera
        self.thumbnail = pygame.transform.smoothscale(tank.water.atlas, MINIMAP.size)
        self.reset(self.camera.map_scale)

    def reset(self, map_scale):
        self.camera.map_scale = map_scale
        self.camera.frame(self.camera.extent / 2, 1)
        self.follow = False
        self.drag = None
        self.moving = False

    def track(self, fish, fraction):
        position = self.tank.pose(fish, fraction)[0]
        self.camera.frame(position, max(self.camera.zoom, 3))
        self.follow = True

    def zoom(self, amount, cursor=None):
        self.follow = False
        anchor = cursor if cursor is not None else REEF.center
        relative = anchor[0] - REEF.x, anchor[1] - REEF.y
        self.camera.zoom_at(1.32 ** max(-10, min(10, amount)), relative)

    def control(self, pos):
        if ZOOM_IN.collidepoint(pos):
            self.zoom(1)
        elif ZOOM_OUT.collidepoint(pos):
            self.zoom(-1)
        elif FIT.collidepoint(pos):
            self.reset(self.camera.map_scale)
        elif self.camera.zoom > 1 and MINIMAP.collidepoint(pos):
            self.follow = False
            x = (pos[0] - MINIMAP.x) / MINIMAP.width
            y = (pos[1] - MINIMAP.y) / MINIMAP.height
            self.camera.frame(
                complex(x * self.camera.extent.real, y * self.camera.extent.imag)
            )
        else:
            return False
        return True

    def handle(self, event):
        if event.type == pygame.MOUSEWHEEL and REEF.collidepoint(event.pos):
            self.zoom(event.y, event.pos)
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and REEF.collidepoint(event.pos):
            if event.button in (1, 2, 3) and self.camera.zoom > 1:
                if self.control(event.pos):
                    return True
                self.drag = event.pos
                self.moving = False
                return True
        if self.drag is not None:
            if event.type == pygame.MOUSEMOTION:
                delta = pygame.Vector2(event.pos) - self.drag
                if self.moving or delta.length() > 3:
                    self.camera.pan(delta)
                    self.follow = False
                    self.moving = True
                    self.drag = event.pos
                return True
            if event.type == pygame.MOUSEBUTTONUP:
                self.drag = None
                return self.moving or event.button != 1
        return False

    def draw(self, surface, world, mouse):
        for rect, text in (
            (ZOOM_OUT, "−"),
            (FIT, f"{self.camera.zoom:.1f}x"),
            (ZOOM_IN, "+"),
        ):
            pygame.draw.rect(
                surface,
                RULE if rect.collidepoint(mouse) else DARK,
                rect,
                border_radius=7,
            )
            label(surface, text, *rect.center, 18, WHITE, mono=True, anchor="center")
        if self.camera.zoom <= 1:
            return
        pygame.draw.rect(surface, DARK, MINIMAP.inflate(8, 8), border_radius=6)
        surface.blit(self.thumbnail, MINIMAP)
        for fish in world.fish:
            x = MINIMAP.x + fish.pos.real * MINIMAP.width / world.width
            y = MINIMAP.y + fish.pos.imag * MINIMAP.height / world.height
            pygame.draw.circle(surface, c.COLORS[fish.kind], (round(x), round(y)), 1)
        x, y, w, h = self.camera.window
        box = pygame.Rect(
            MINIMAP.x + x * MINIMAP.width,
            MINIMAP.y + y * MINIMAP.height,
            w * MINIMAP.width,
            h * MINIMAP.height,
        )
        pygame.draw.rect(surface, MINT, box, 2)
