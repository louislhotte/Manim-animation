import pytest
from evolution.camera import Camera


@pytest.mark.parametrize("scale", [1, 2, 3])
def test_zoom_follows_pointer_and_is_reversible(scale):
    camera = Camera((1184, 666), scale)
    cursor = (411, 394)
    before = camera.world(cursor)
    camera.zoom_at(2, cursor)
    assert abs(camera.world(cursor) - before) < 1e-8
    for pos in [(8, 6), (441, 221), (1099, 640)]:
        assert camera.screen(camera.world(pos)) == pos
    camera.zoom_at(0.5, cursor)
    assert camera.window == (0.0, 0.0, 1.0, 1.0)


def test_panning_and_zoom_are_always_bounded():
    cam = Camera((1184, 666))
    cam.zoom_at(100, (0, 0))
    assert cam.zoom == 12
    for delta in [(5000, 4200), (-9000, -6900), (140, 610)]:
        cam.pan(delta)
        x, y, w, h = cam.window
        assert 0 <= x <= 1 - w and 0 <= y <= 1 - h
    cam.frame(-10 + 10j, 0.1)
    assert cam.window == (0, 0, 1, 1)
