import pygame

from . import constants as c
from .graphics import DIM, RULE, label


def plot(surface, area, history, end, size=16, ceiling=None):
    """Draw a shared population scale across the visible interval."""
    start = history[0][0]
    span = max(1, end - start)
    peak = ceiling or max(10, max(max(counts) for _, counts in history))
    peak = (peak + 9) // 10 * 10
    for i in range(3):
        y = area.bottom - round(i * area.height / 2)
        pygame.draw.line(surface, RULE, (area.left, y), (area.right, y))
        label(
            surface,
            str(peak * i // 2),
            area.left - 12,
            y,
            size,
            DIM,
            mono=True,
            anchor="midright",
        )
    for kind, color in enumerate(c.COLORS):
        points = [
            (
                area.left + round(area.width * (t - start) / span),
                area.bottom - round(area.height * counts[kind] / peak),
            )
            for t, counts in history
        ]
        if len(points) > 1:
            pygame.draw.lines(surface, color, False, points, max(2, size // 7))
            pygame.draw.aalines(surface, color, False, points)
        pygame.draw.circle(surface, color, points[-1], max(3, size // 4))
    label(
        surface, f"{start}s", area.left, area.bottom + size * 1.6, size, DIM, mono=True
    )
    label(
        surface,
        f"{end}s",
        area.right,
        area.bottom + size * 1.6,
        size,
        DIM,
        mono=True,
        anchor="midright",
    )
