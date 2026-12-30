"""Follow the opening swimmer through its last meal."""

from bisect import bisect_right

import pygame
from evolution import constants as c
from films.demo.coda import BITES, DEATH, EDIT, drift, fragments
from films.demo.inheritance import CHILD
from films.demo.layout import (
    GOLD,
    PEARL,
    circle,
    ease,
    fish,
    gradient,
    linger,
    mix,
    ripple,
    word,
)
from films.demo.reef import Reef
from films.predators.camera import ramp

from .design import cue_label
from .transitions import reveal

LAST = 3.63
WIPES = (*EDIT, LAST)


class Ending:
    def __init__(self):
        self.camera = Reef()
        self.particles = None
        self.previous = None
        self.index = -1

    def strike(self, v, index):
        cam = self.camera
        impact, tick, victim = BITES[index]
        cam.seek(tick / c.HZ + (v - impact) * (0.78 if v < impact else 0.34))
        prey = cam.pos(victim)
        center = mix(cam.pos(CHILD), prey, 0.28)
        cam.focus_on(center, 9.16 + (v - impact) * 1.85, 1050, 506)
        out = cam.frame
        tank = cam.tank
        tank.water.draw(out, v, window=tank.camera.window)
        tank.draw_food(out, cam.world, cam.amount)
        out.fill((144, 144, 144), special_flags=pygame.BLEND_RGB_MULT)
        tank.camera.origin = center - complex(1050, 506) / tank.scale
        for uid in (victim, CHILD):
            if uid == victim and v >= impact:
                continue
            member = cam.world.pedigree[uid]
            pos, angle, stroke = tank.pose(member, cam.amount)
            fish(
                out,
                member.kind,
                *tank.screen(pos),
                member.genes.length * tank.scale,
                v,
                angle,
                member.genes,
                stroke,
            )
        cam.lens.finish(out, v, cam, 0.8)
        if v >= impact:
            animal = cam.world.pedigree[victim]
            if (
                animal.cause != "caught"
                or animal.died_at != tick
                or cam.world.pedigree[CHILD].hunt_from != tick + c.HZ * c.DIGEST_SECONDS
            ):
                raise ValueError(f"Missed catch at {tick}")
            cam.flash(prey, v, impact, 217, victim)
        return out

    def last(self, v):
        cam = self.camera
        cam.seek(ramp(v, [(LAST, 75.92), (4.36, 77.66), (DEATH, 78.70)]))
        cam.focus_on(cam.pos(CHILD), 10.76 - 0.87 * ease(v, LAST, DEATH), 1284)
        out = cam.image(v, (CHILD,), 0.47 + 0.21 * ease(v, 4.52, 6.45), front=0.49)
        gradient(out, "left", 0.78 * (1 - ease(v, 8.9, 10.2)))
        member = cam.world.pedigree[CHILD]
        if v >= DEATH:
            if (
                member.cause != "starved"
                or member.broods
                or member.died_at != 787
                or member.hunt_from != 800
            ):
                raise ValueError("Check the last hunt of the opening swimmer")
            if self.particles is None:
                self.particles = fragments(
                    member, member.stroke, cam.tank.scale * member.genes.length
                )
            if v < DEATH + 3.5:
                drift(out, cam.xy(CHILD), v - DEATH, self.particles)
        alpha = linger(v, LAST, DEATH + 0.53, 0.39)
        if alpha:
            reserve = max(0, cam.energy(CHILD))
            layer = pygame.Surface((540, 184), pygame.SRCALPHA)
            word(layer, "Energy", 270, 58, 59, "italic", PEARL)
            pygame.draw.line(layer, "#4a7282", (25, 136), (515, 136), 8)
            if reserve:
                pygame.draw.line(
                    layer, GOLD, (25, 136), (25 + round(490 * reserve), 136), 8
                )
            layer.set_alpha(round(255 * alpha))
            out.blit(layer, (156, 450))
        return out

    def __call__(self, t):
        v = round(t - 228, 8)
        i = bisect_right(WIPES, v)
        if i != self.index:
            if self.index >= 0:
                self.previous = self.camera.frame.copy()
            self.index = i
        image = self.strike(v, i) if v < LAST else self.last(v)
        if self.previous is not None:
            start = WIPES[i - 1]
            image = reveal(
                self.previous, image, ease(v, start, start + 0.18), (1050, 506)
            )
        out = image.copy()
        if v < 6:
            alpha = 1 - ease(v, 5.57, 6)
            gradient(out, "bottom", 0.88 * alpha)
            word(out, cue_label(t), 960, 861, 75, "book", PEARL, alpha)
            for k, (beat, _, uid) in enumerate(BITES):
                center = (776 + k * 92, 952)
                if v < beat:
                    circle(out, center, 14, "#7da1ab", 2)
                elif alpha > 0.05:
                    tint = c.COLORS[self.camera.world.pedigree[uid].kind]
                    circle(out, center, 14 * alpha, tint)
                    ripple(out, center, v - beat, 42, tint, 0.52)
        else:
            answer = linger(v, 7.99, 10.07, 0.54)
            word(
                out,
                cue_label(t),
                491,
                553 + 18 * (1 - answer),
                94,
                "book",
                GOLD,
                answer,
            )
            title = ease(v, 9.87, 10.82)
            word(
                out,
                "Evolution Lab",
                960,
                546 + 34 * (1 - title),
                145,
                "display",
                PEARL,
                title,
            )
        return out
