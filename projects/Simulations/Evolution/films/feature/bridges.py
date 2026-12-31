"""Join the illustrated questions, uninterrupted replays and their results."""

from math import cos, pi, sin, tau

import pygame
from films.demo import FPS, SIZE
from films.demo.layout import GOLD, PEARL, circle, ease, lay, linger, mix, word
from films.demo.parallel import grid
from films.recut.design import NAVY, canvas
from films.recut.transitions import reveal

from .comparison import Coves
from .delta import tile

MINT = "#80ebd7"
LIGHT = "#aec4d4"


def vignette(frame, alpha):
    tint = pygame.Surface(SIZE)
    tint.fill(NAVY)
    lay(frame, tint, alpha)


def spotlight(frame, rect, alpha):
    if alpha <= 0:
        return
    veil = pygame.Surface(SIZE, pygame.SRCALPHA)
    veil.fill((7, 16, 29, 159))
    pygame.draw.rect(veil, (0, 0, 0, 0), rect)
    pygame.draw.rect(veil, GOLD, rect, 3)
    lay(frame, veil, alpha)


def hands(out, t, x, rate):
    center = (x, 470)
    circle(out, center, 158, "#36596e", 2)
    for k in range(60):
        a = tau * k / 60
        r = 131 if k % 5 == 0 else 142
        pygame.draw.aaline(
            out,
            LIGHT,
            (x + r * cos(a), 470 + r * sin(a)),
            (x + 150 * cos(a), 470 + 150 * sin(a)),
        )
    a = tau * rate * t / 60 - pi / 2
    tip = x + 117 * cos(a), 470 + 117 * sin(a)
    pygame.draw.line(out, GOLD, center, tip, 5)
    circle(out, center, 9, GOLD)
    circle(out, tip, 5, GOLD)


def ratio(frame, t, duration):
    a = linger(t, 0.73, duration - 0.33, 0.77)
    if a <= 0:
        return
    vignette(frame, 0.85 * a)
    layer = pygame.Surface(SIZE, pygame.SRCALPHA)
    for x, label, rate in ((560, "Screen time", 1), (1360, "Reef time", 25)):
        hands(layer, t - 0.73, x, rate)
        word(layer, label, x, 232, 60, "book", PEARL)
        word(layer, f"{rate} s", x, 754, 117, "display", PEARL)
    word(layer, "25×", 960, 450, 102, "display", GOLD)
    pygame.draw.line(layer, GOLD, (854, 545), (1065, 545), 3)
    pygame.draw.lines(layer, GOLD, False, [(1043, 528), (1065, 545), (1043, 562)], 3)
    lay(frame, layer, a)


def pairing(frame, t):
    amount = linger(t, 1.3, 6.65, 0.58)
    if not amount:
        return
    layer = pygame.Surface(SIZE, pygame.SRCALPHA)
    layer.fill((7, 16, 29, 170))
    left = pygame.Rect(52, 226, 881, 521)
    for col in range(2):
        for row in range(8):
            for j in range(8):
                box = pygame.Rect(
                    left.x + col * 938 + 111 * j, left.y + 66 * row, 104, 59
                )
                active = ease(
                    t, 1.56 + row * 0.16 + j * 0.07, 2.1 + row * 0.16 + j * 0.07
                )
                if active:
                    pygame.draw.rect(layer, (7, 16, 29, round(170 * (1 - active))), box)
                    pygame.draw.rect(
                        layer, (*pygame.Color(GOLD)[:3], round(207 * active)), box, 2
                    )
    lay(frame, layer, amount)
    if t > 3.74:
        strength = linger(t, 3.74, 6.66, 0.52)
        end = round(mix(52, 1868, ease(t, 3.74, 5.17)))
        if strength > 0:
            obj = pygame.Surface(SIZE, pygame.SRCALPHA)
            pygame.draw.line(obj, GOLD, (52, 768), (end, 768), 3)
            lay(frame, obj, strength)


def launch(name, before, after, t, seconds):
    frame = after.copy()
    if name == "delta":
        ratio(frame, t, seconds)
    elif name == "coves":
        for i, start in enumerate((0.32, 2.49, 4.79)):
            spotlight(
                frame,
                pygame.Rect(44 + 620 * i, 143, 592, 919),
                linger(t, start, start + 2.18, 0.44),
            )
    else:
        pairing(frame, t)
    if t < 1.25:
        return reveal(before, frame, ease(t, 0, 1.25), "left")
    return frame


def vote(before, after, t, seconds):
    movement = ease(t, 0.87, seconds)
    if movement == 0:
        return before
    if movement == 1:
        return after
    out = canvas(t)
    background = before.copy()
    background.fill(NAVY, pygame.Rect(52, 220, 1336, 804))
    lay(out, background, 1 - ease(t, 0.87, 2.27))
    change = ease(t, 2.44, seconds - 0.08)
    for i in range(64):
        start, end = tile(i), grid(i)
        rect = pygame.Rect(
            *(round(mix(a, b, movement)) for a, b in zip(start, end, strict=True))
        )
        image = pygame.transform.smoothscale(before.subsurface(start), rect.size)
        if change:
            lay(
                image,
                pygame.transform.smoothscale(after.subsurface(end), rect.size),
                change,
            )
        out.blit(image, rect)
    lay(out, after, ease(t, seconds - 0.56, seconds))
    return out


class Bridge:
    def __init__(self, view, source, seconds, before, after):
        self.view = view
        self.name = source
        self.seconds = seconds
        self.before = before
        self.after = after
        if view == "finish" and source == "coves":
            self.coves = Coves()

    def rewind(self, t):
        if t < 0.58:
            return self.before
        amplitude = linger(t, 0.58, 5.44, 0.68)
        progress = ease(t, 1.4, 4.4)
        shot = self.coves(round((72 - 36 * progress) * FPS))
        box = pygame.Surface((244, 102))
        box.fill(NAVY)
        word(box, "Rewind", 112, 54, 46, "italic", GOLD)
        for x in (194, 215):
            pygame.draw.polygon(box, GOLD, [(x, 54), (x + 18, 42), (x + 18, 66)])
        lay(shot, box, amplitude, (1428, 10))
        spotlight(shot, pygame.Rect(667, 147, 586, 916), amplitude * 0.89)
        return reveal(shot, self.after, ease(t, 4.83, 6), (960, 525))

    def __call__(self, t):
        if t <= 0:
            return self.before
        if t >= self.seconds:
            return self.after
        if self.view == "launch":
            return launch(self.name, self.before, self.after, t, self.seconds)
        if self.name == "delta":
            return vote(self.before, self.after, t, self.seconds)
        if self.name == "coves":
            return self.rewind(t)
        out = self.before.copy()
        fade = linger(t, 0.51, 4.94, 0.61)
        if fade:
            vignette(out, 0.76 * fade)
            word(out, "Living fish", 580, 538, 87, "display", LIGHT, fade)
            word(out, "Newborns", 1334, 538, 87, "display", MINT, fade)
            u = ease(t, 0.9, 2.22)
            layer = pygame.Surface(SIZE, pygame.SRCALPHA)
            tip = round(852 + 207 * u)
            pygame.draw.line(layer, GOLD, (852, 540), (tip, 540), 4)
            pygame.draw.lines(
                layer, GOLD, False, [(tip - 21, 520), (tip, 540), (tip - 21, 560)], 4
            )
            lay(out, layer, fade)
        return reveal(out, self.after, ease(t, 3.8, 5), "left")
