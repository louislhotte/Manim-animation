import pygame
from evolution.camera import Camera
from films.ocean_fx import OceanFX


def test_replaying_ocean_effects_is_independent_of_previous_views():
    size = 640, 360
    frame = pygame.Surface(size)
    camera = Camera(size)
    effects = OceanFX(size)
    original = pygame.image.tobytes(frame, "RGB")
    effects.draw(frame, 2, intensity=0)
    assert pygame.image.tobytes(frame, "RGB") == original
    effects.draw(frame, 2, camera=camera)
    start = pygame.image.tobytes(frame, "RGB")
    frame.fill("black")
    camera.frame(480 + 360j, 3)
    effects.draw(frame, 2, camera=camera)
    assert pygame.image.tobytes(frame, "RGB") != start
    frame.fill("black")
    effects.draw(frame, 2)
    assert pygame.image.tobytes(frame, "RGB") == start


def test_hunt_effect_is_seeded_and_has_a_finite_lifetime():
    size = 640, 360
    frame = pygame.Surface(size)
    effects = OceanFX(size)

    def impact(age, seed=5):
        frame.fill("#073448")
        effects.burst(frame, (320, 180), 96, age, seed=seed)
        return pygame.image.tobytes(frame, "RGB")

    assert impact(-0.01) == impact(1.1) != impact(0.1)
    assert impact(0.1) != impact(0.1, seed=6)
    assert impact(0.1) == impact(0.1)
