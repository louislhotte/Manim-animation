import pygame
from films.demo.foragers import BlueWater, Shallows
from films.demo.layout import (
    GOLD,
    PEARL,
    arc,
    circle,
    ease,
    gradient,
    lay,
    linger,
    mix,
    word,
)
from films.demo.pursuit import lead
from films.demo.reef import Reef, nameplate, ticks
from films.predators.camera import ramp

from .design import cue_label


def wait_dial(frame, t, fraction):
    duration, caption = (part.strip() for part in cue_label(t).split("·"))
    opacity = linger(t, 63, 68, 0.48)
    center = (394, 540)
    gradient(frame, "left", opacity)
    shade = pygame.Surface((508, 508), pygame.SRCALPHA)
    circle(shade, (254, 254), 251, (1, 15, 27, 154))
    lay(frame, shade, opacity, shade.get_rect(center=center))
    ticks(frame, center, 244, opacity, "#c9e6de")
    arc(frame, center, 216, fraction, GOLD, 6)
    word(frame, duration, 394, 498, 124, "display", PEARL, opacity)
    word(frame, caption, 394, 617, 47, "book", GOLD, opacity)


class Feeding:
    def __init__(self):
        self.shallows = Shallows()
        self.blue = BlueWater()
        self.hunter = Reef()

    def __call__(self, t):
        if t < 23:
            return self.shallows(mix(0.5, 5.4, (t - 16) / 7))
        if t < 28:
            frame = self.shallows(mix(5.43, 9.91, (t - 23) / 5))
            alpha = linger(t, 23.15, 27.86, 0.53)
            gradient(frame, "left", alpha * 0.83)
            word(frame, cue_label(t), 156, 485, 106, "display", PEARL, alpha, "midleft")
            return frame
        if t < 36:
            return self.shallows(ramp(t, [(28, 9.91), (31.55, 13.54), (36, 17.51)]))
        if t < 55:
            return self.blue(ramp(t, [(36, 0.45), (45, 9.1), (55, 18.55)]))
        return self.pursuit(t)

    def pursuit(self, t):
        cam = self.hunter
        shot = ramp(t, [(55, 0.5), (63, 8.14), (68, 12.47)])
        instant = ramp(
            shot,
            [
                (0, 0.8),
                (2.8, 1.52),
                (4.13, 1.9),
                (6.16, 1.9),
                (8.14, 2.7),
                (8.8, 2.85),
                (12.47, 15.7),
            ],
        )
        cam.seek(instant)
        opening = 1 - ease(shot, 2.2, 4.25)
        split = 1 - ease(shot, 6.82, 8.63)
        focus = mix(cam.pos(84), cam.pos(116), (0.49 - 0.5 * opening) * split)
        zoom = 6.9 + 5.9 * opening + 2.42 * ease(shot, 6.5, 8.4)
        cam.focus_on(
            focus,
            zoom - 3.16 * ease(shot, 8.5, 10),
            975 + 284 * opening + 266 * ease(shot, 8.25, 9.17),
            489 - 45 * opening + 55 * ease(shot, 7, 9),
        )
        frame = cam.image(
            shot,
            (84, 116),
            0.32 + 0.25 * linger(shot, 4, 6.2),
            wakes=(84,) if shot < 4 else (),
        )
        if shot < 3.8:
            nameplate(frame, 1, shot - 0.5, 3.3, cue_label(t).split("·")[-1].strip())
        if 4.13 <= shot <= 6.16:
            overlay = frame.copy()
            lead(overlay, cam, shot)
            lay(frame, overlay, 1 - ease(shot, 5.86, 6.16))
        if t >= 63:
            cam.flash(cam.pos(116), shot, 8.14, 299, 84)
            wait_dial(frame, t, (instant - 2.7) / cam.world.settings.digestion)
        return frame
