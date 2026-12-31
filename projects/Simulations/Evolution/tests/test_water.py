import numpy as np
import pygame
from evolution.water import Water


def test_replaying_a_frame_restores_its_light_and_silt():
    size = 640, 360
    water = Water(size)
    canvas = pygame.Surface(size)
    water.draw(canvas, 13)
    original = pygame.image.tobytes(canvas, "RGB")
    water.draw(canvas, 45)
    assert pygame.image.tobytes(canvas, "RGB") != original
    water.draw(canvas, 4, window=(0.8, 0.8, 0.2, 0.2))
    water.draw(canvas, 13, window=(0, 0, 1, 1))
    assert pygame.image.tobytes(canvas, "RGB") == original


def test_camera_pan_preserves_every_layer_in_the_overlap():
    size = 640, 360
    water = Water(size)
    canvas = pygame.Surface(size)
    water.draw(canvas, 8, window=(0, 0, 0.25, 0.25))
    before = pygame.surfarray.array3d(canvas)[160:, 90:]
    water.draw(canvas, 8, window=(0.0625, 0.0625, 0.25, 0.25))
    after = pygame.surfarray.array3d(canvas)[:-160, :-90]
    np.testing.assert_allclose(before, after, atol=1)
