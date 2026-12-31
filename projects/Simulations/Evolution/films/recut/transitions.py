"""Match view changes with a sliding mask or an expanding lens."""

from math import hypot

import pygame
from films.demo import SIZE
from films.demo.layout import ease

MOVES = {
    16: (0.50, (1260, 518)),
    23: (0.45, (988, 556)),
    28: (0.45, "left"),
    31.55: (0.35, "right"),
    36: (0.50, "left"),
    45: (0.50, (1212, 546)),
    55: (0.45, "right"),
    68: (0.50, (394, 540)),
    76: (0.55, "left"),
    90: (0.55, (960, 540)),
    100: (0.65, (1220, 518)),
    196: (0.55, (698, 608)),
    228: (0.40, (970, 540)),
}


def reveal(previous, image, amount, center):
    width, height = SIZE
    if amount >= 1:
        return image
    if isinstance(center, str):
        direction = 1 if center == "left" else -1
        x = round(width * (amount if direction == 1 else 1 - amount))
        out = previous.copy()
        region = (0, 0, x, height) if direction == 1 else (x, 0, width - x, height)
        out.set_clip(region)
        out.blit(image, (-direction * round(69 * (1 - amount)), 0))
        out.set_clip(None)
        pygame.draw.line(out, "#73b5c5", (x, 0), (x, height), 2)
        return out
    x, y = center
    r = round(amount * hypot(max(width - x, x), max(height - y, y)))
    mask = pygame.Surface(SIZE, pygame.SRCALPHA)
    if r:
        pygame.draw.circle(mask, (255, 255, 255, 255), center, r)
    mask.blit(image, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    out = previous.copy()
    out.blit(mask, (0, 0))
    if r > 2:
        pygame.draw.circle(out, "#70a6ac", center, r, 2)
    return out


class Transition:
    def __init__(self, previous=None):
        self.image = previous
        self.last = 0

    def draw(self, image, t):
        if t in MOVES:
            self.last = t
            self.image = self.image.copy()
        if self.last:
            duration, center = MOVES[self.last]
            progress = ease(t, self.last, self.last + duration)
            if progress < 1:
                return reveal(self.image, image, progress, center)
            self.last = 0
        self.image = image.copy() if round(t * 60 + 1) in EDGES else image
        return image


EDGES = {round(t * 60) for t in MOVES}
