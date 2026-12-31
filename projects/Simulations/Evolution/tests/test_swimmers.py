import pygame
import pytest
from evolution import constants as c
from evolution.swimmers import draw_swimmer


def portrait(kind, length, phase=1.6, **traits):
    genes = c.ARCHETYPES[kind]._replace(**traits)
    surface = pygame.Surface((length * 2, length * 2), pygame.SRCALPHA)
    draw_swimmer(
        surface, kind, (length, length), 0, length, genes.streamline, phase, genes=genes
    )
    return surface


def span(image, left, right):
    length = image.get_width() // 2
    section = image.subsurface(
        round((0.5 + left) * length),
        0,
        round((right - left) * length),
        image.get_height(),
    )
    return section.get_bounding_rect(min_alpha=100).height


def area(image):
    return pygame.mask.from_surface(image, 100).count()


@pytest.mark.parametrize("kind", range(len(c.NAMES)), ids=c.NAMES)
@pytest.mark.parametrize("length", (27, 280), ids=("aquarium", "portrait"))
def test_shape_genes_change_different_parts_of_each_species(kind, length):
    slender = portrait(kind, length, depth=0, fins=0, tail=0)
    deep = portrait(kind, length, depth=1, fins=0, tail=0)
    winged = portrait(kind, length, depth=0, fins=1, tail=0)
    forked = portrait(kind, length, depth=0, fins=0, tail=1)

    assert span(deep, 0.84, 0.96) > 1.8 * span(slender, 0.84, 0.96)
    assert area(deep) > 2 * area(slender)
    assert span(winged, 0.24, 0.84) > 2 * span(slender, 0.24, 0.84)
    assert span(forked, -0.06, 0.3) > 3 * span(slender, -0.06, 0.3)
    assert abs(span(forked, 0.84, 0.96) - span(slender, 0.84, 0.96)) <= 2


@pytest.mark.parametrize("kind", range(len(c.NAMES)), ids=c.NAMES)
def test_streamlining_narrows_the_hull_with_fin_and_tail_genes_fixed(kind):
    narrow = portrait(kind, 144, streamline=1, fins=0.15)
    broad = portrait(kind, 144, streamline=0, fins=0.15)
    assert area(narrow) < 0.85 * area(broad)


@pytest.mark.parametrize("kind", range(len(c.NAMES)), ids=c.NAMES)
def test_stroke_animates_attached_limbs_and_replays_identically(kind):
    frames = []
    for phase in (0, 1.3, 2.7, 4.2, 5.6, 0):
        image = portrait(kind, 144, phase)
        mask = pygame.mask.from_surface(image, 100)
        assert mask.connected_component().count() > 0.99 * mask.count()
        frames.append(pygame.image.tobytes(image, "RGBA"))
    assert frames[0] == frames[-1]
    assert len(set(frames)) == 5


def test_legacy_call_draws_the_founder_form():
    image = pygame.Surface((288, 288), pygame.SRCALPHA)
    draw_swimmer(image, 0, (144, 144), 0, 144, c.ARCHETYPES[0].streamline, 1.6)
    assert pygame.image.tobytes(image, "RGBA") == pygame.image.tobytes(
        portrait(0, 144), "RGBA"
    )
