from functools import lru_cache

import pygame

WHITE = "#f4fbfc"
DIM = "#9bb6bf"
MINT = "#78f7c7"
DARK = "#071820"
PANEL = "#0e252e"
RULE = "#203a43"


@lru_cache(maxsize=64)
def font(size, bold=False, mono=False):
    pygame.font.init()
    family = (
        "menlo,consolas,dejavusansmono" if mono else "helveticaneue,segoeui,dejavusans"
    )
    return pygame.font.SysFont(family, size, bold=bold)


def label(
    surface, text, x, y, size, color=WHITE, *, anchor="midleft", bold=False, mono=False
):
    glyph = font(size, bold, mono).render(str(text), True, color)
    surface.blit(glyph, glyph.get_rect(**{anchor: (round(x), round(y))}))


def veil(surface, opacity):
    layer = pygame.Surface(surface.get_size())
    layer.fill(DARK)
    layer.set_alpha(opacity)
    surface.blit(layer, (0, 0))
