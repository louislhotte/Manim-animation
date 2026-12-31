from dataclasses import replace

import pygame
import pytest
from evolution import cohorts
from evolution.dialog import PRESET, START
from evolution.lineage import CLOSE, anatomy, contrast
from evolution.map_controls import FIT, MINIMAP, REEF, ZOOM_IN
from evolution.settings import Settings, lifespan_trial
from evolution.simulation import World
from evolution.viewer import ACTIONS, BACK, COMPARE, FOLLOW, ROWS, SIZE, Viewer


def click(viewer, position):
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        viewer.handle(pygame.event.Event(kind, button=1, pos=position))


def test_zoom_selection_family_follow_and_pan_are_observational():
    viewer = Viewer(Settings())
    control = World()
    screen = pygame.Surface(SIZE)
    viewer.advance_to(220)
    fish = next(f for f in viewer.world.fish if f.parents and f.changes)
    camera = viewer.reef.camera
    click(viewer, ZOOM_IN.center)
    assert camera.zoom == pytest.approx(1.32)
    camera.frame(fish.pos, 4)
    x, y = viewer.reef.screen(fish.pos)
    click(viewer, (x + REEF.x, y + REEF.y))
    assert viewer.selected == fish.uid
    click(viewer, FOLLOW.center)
    assert viewer.navigation.follow
    viewer.draw(screen)
    click(viewer, COMPARE.center)
    assert [f.uid for f in viewer.gallery.members] == [*fish.parents, fish.uid]
    viewer.draw(screen)
    click(viewer, ACTIONS["restart"].center)
    assert viewer.world.tick == 220
    click(viewer, CLOSE.center)
    assert viewer.gallery is None
    click(viewer, MINIMAP.center)
    assert not viewer.navigation.follow
    before = camera.origin
    viewer.handle(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=REEF.center))
    viewer.handle(pygame.event.Event(pygame.MOUSEMOTION, pos=(500, 500)))
    viewer.handle(
        pygame.event.Event(
            pygame.MOUSEBUTTONUP, button=1, pos=ACTIONS["restart"].center
        )
    )
    assert camera.origin != before and viewer.selected == fish.uid
    viewer.advance_to(240)
    for _ in range(240):
        control.step()
    assert viewer.world.fish == control.fish
    click(viewer, FIT.center)
    assert camera.zoom == 1
    click(viewer, BACK.center)
    click(viewer, ROWS[0].center)
    click(viewer, COMPARE.center)
    assert len(viewer.gallery.members) == 3
    assert len({anatomy(f) for f in viewer.gallery.members}) == 3
    viewer.draw(screen)


def test_lifespan_view_counts_all_recent_births_even_after_starvation():
    viewer = Viewer(Settings())
    for button in (ACTIONS["new"], PRESET, START):
        click(viewer, button.center)
    assert viewer.world.settings == lifespan_trial()
    assert viewer.compare_ages
    viewer.advance_to(1600)
    founders, living, recent = cohorts.counts(viewer.world)
    expected = [f for f in viewer.world.pedigree.values() if f.born_at > 100]
    assert founders == (48, 24)
    assert living[0] == len(viewer.world.fish)
    assert recent == (len(expected), sum(f.lifespan == 150 for f in expected))
    assert any(f.died_at is not None for f in expected)
    viewer.draw(pygame.Surface(SIZE))
    click(viewer, cohorts.TOGGLE.center)
    assert not viewer.compare_ages
    viewer.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_c))
    assert viewer.compare_ages
    viewer.reset(replace(lifespan_trial(), mutation=0.2))
    assert not viewer.can_compare_ages and not viewer.compare_ages


def test_lifespan_view_handles_a_reef_with_no_living_animals():
    viewer = Viewer(replace(lifespan_trial(), founders=(0,) * 5))
    viewer.advance_to(1)
    assert cohorts.counts(viewer.world) == ((0, 0),) * 3
    assert contrast([]) == []
    viewer.draw(pygame.Surface(SIZE))
