import pygame
import pytest
from evolution.dialog import CANCEL, DEFAULTS, PRESET, START, SWITCHES, TABS, Dialog
from evolution.settings import Settings, lifespan_trial


def click(dialog, rect):
    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=rect.center)
    return dialog.handle(event)


def type_value(dialog, index, value):
    click(dialog, dialog.fields[index].rect)
    for char in str(value):
        dialog.handle(
            pygame.event.Event(pygame.KEYDOWN, key=ord(char), unicode=char, mod=0)
        )


def test_edit_both_tabs_and_render():
    d = Dialog(Settings())
    screen = pygame.Surface((1600, 900))
    d.draw(screen, (0, 0))
    type_value(d, 6, 12.5)
    click(d, TABS[1])
    d.draw(screen, d.fields[9].rect.center)
    for index, value in enumerate((3, 37.5, 10, 600, 0), start=9):
        type_value(d, index, value)
    for switch in SWITCHES[2:]:
        click(d, switch)
    click(d, TABS[0])
    assert click(d, START) == Settings(
        mutation=0.125,
        map_scale=3,
        variation=0.375,
        brood_limit=0,
        lifespan_min=10,
        lifespan_max=600,
        habitats=False,
        subsidy=True,
        split_lifespan=True,
    )


def test_preset_keeps_seed_and_supports_a_matched_control():
    d = Dialog(Settings())
    type_value(d, 0, -1042)
    assert click(d, PRESET) is None
    assert d.tab == 1
    assert d.submit() == lifespan_trial(-1042)
    click(d, SWITCHES[3])
    assert d.submit().subsidy
    click(d, DEFAULTS)
    assert d.submit() == Settings(seed=-1042)
    assert click(d, CANCEL) == "cancel"


@pytest.mark.parametrize(
    ("index", "value"),
    [
        (9, 0),
        (9, 4),
        (9, 1.5),
        (10, 40.5),
        (11, 9),
        (12, 601),
        (13, -1),
        (13, 51),
        (13, 2.5),
    ],
)
def test_invalid_hidden_field_opens_correct_tab(index, value):
    d = Dialog(Settings())
    click(d, TABS[1])
    type_value(d, index, value)
    click(d, TABS[0])
    assert click(d, START) is None
    assert d.error and d.focus == index and d.tab == 1


def test_ordered_lifespan_limits_allow_fixed_endpoints():
    d = Dialog(Settings())
    click(d, TABS[1])
    type_value(d, 11, 300)
    assert d.submit() is None
    assert d.error and d.focus == 11
    type_value(d, 12, 300)
    assert d.submit().lifespan_min == d.submit().lifespan_max == 300


def test_reopening_precise_run_changes_only_the_edited_variable():
    rates = dict(
        mutation=0.123456789,
        variation=0.1456789,
        digestion=0.45678901,
        algae_rate=2.345678,
    )
    d = Dialog(Settings(**rates))
    type_value(d, 0, 2345)
    assert d.submit() == Settings(seed=2345, **rates)
