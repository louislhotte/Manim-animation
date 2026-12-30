import pygame
from evolution.camera import Camera
from films.foreground import Foreground


def test_foreground_preserves_center_and_replays_with_camera_motion():
    size = 640, 360
    frame = pygame.Surface(size)
    camera = Camera(size)
    layer = Foreground(size)
    center = frame.subsurface((180, 0, 280, 360))

    def render(t, intensity=1):
        frame.fill("#18888c")
        layer.draw(frame, t, camera=camera, intensity=intensity)
        return pygame.image.tobytes(frame, "RGB")

    clear = render(0, intensity=0)
    untouched = pygame.image.tobytes(center, "RGB")
    start = render(0)
    assert start != clear and render(2) != start
    camera.frame(450 + 300j, 4)
    assert render(0) != start
    assert pygame.image.tobytes(center, "RGB") == untouched
    camera.frame(0j, 1)
    assert render(0) == start
