import pygame
import pytest
from evolution import constants as c
from evolution.dialog import CANCEL, START, Dialog
from evolution.experiments import load_experiment, run_experiment
from evolution.simulation import Settings
from evolution.viewer import ACTIONS, BACK, REEF, ROWS, SIZE, Viewer


def click(pos):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)


def test_dialog_arithmetic_and_limits():
    d = Dialog(Settings())
    assert d.submit() == Settings()
    d.fields[0].text = "10000000"
    d.fields[0].adjust(1)
    assert d.submit().seed == 10000001
    d.fields[1].text = "400"
    assert d.handle(click(START.center)) is None and d.error
    assert d.handle(click(CANCEL.center)) == "cancel"


def test_interaction_and_replay(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    viewer = Viewer(Settings())
    surface = pygame.Surface(SIZE)
    viewer.handle(click(ACTIONS["new"].center))
    viewer.draw(surface)
    field = viewer.dialog.fields[6]
    viewer.handle(click(field.rect.center))
    viewer.handle(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_0, unicode="0", mod=0)
    )
    viewer.handle(click(START.center))
    assert viewer.world.settings.mutation == 0
    viewer.handle(click(ACTIONS["play"].center))
    assert viewer.paused
    viewer.handle(click(ACTIONS["step"].center))
    assert viewer.world.tick == 1
    viewer.handle(click(ROWS[2].center))
    assert viewer.focus == 2
    viewer.advance_to(12 * c.HZ)
    x, y = viewer.reef.screen(viewer.world.fish[0].pos)
    viewer.click((REEF.left + x, REEF.top + y))
    assert viewer.selected == viewer.world.fish[0].uid
    viewer.draw(surface)
    viewer.click(BACK.center)
    assert viewer.selected is None
    viewer.handle(click(ACTIONS["save"].center))
    path = next((tmp_path / "output").iterdir())
    settings, duration, interval = load_experiment(path)
    assert settings == viewer.world.settings and duration == 12
    run_experiment(settings, duration, tmp_path / "replay", interval=interval)
    assert (path / "population.csv").read_bytes() == (
        tmp_path / "replay/population.csv"
    ).read_bytes()
    viewer.reset(settings, duration)
    viewer.advance_to(15 * c.HZ)
    assert viewer.paused and viewer.world.tick == duration * c.HZ
    viewer.command("restart")
    assert viewer.world.tick == 0


@pytest.mark.parametrize("rate", [-1, 1.1])
def test_bad_mutation_rate(rate):
    with pytest.raises(ValueError):
        Settings(mutation=rate)
