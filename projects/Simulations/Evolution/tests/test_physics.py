from evolution.constants import ARCHETYPES
from evolution.physics import Body, top_speed


def test_shape_and_size_control_speed():
    genes = ARCHETYPES[0]
    assert top_speed(genes) < top_speed(genes._replace(streamline=0.9))
    assert top_speed(genes) > top_speed(genes._replace(length=55))


def test_inertia_and_turning():
    body = Body(ARCHETYPES[0], 100 + 100j)
    body.swim(1j, 1)
    assert 0 < body.speed < top_speed(body.genes)
    assert 0 < body.angle < 1
    for _ in range(30):
        body.swim(1j, 1)
    assert abs(body.speed - top_speed(body.genes)) < 0.001
