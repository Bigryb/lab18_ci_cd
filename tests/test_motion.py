import pytest

from app.motion import motion_speed


def test_normal_movement():
    assert motion_speed(2.0, 1.0) == 0.1


def test_slow_movement():
    assert motion_speed(0.05, 1.0) == 0.05


def test_goal_reached():
    assert motion_speed(0.01, 1.0) == 0.0


def test_obstacle_detected():
    assert motion_speed(2.0, 0.1) == 0.0


def test_obstacle_boundary():
    assert motion_speed(2.0, 0.25) == 0.0


@pytest.mark.parametrize(
    "remaining, obstacle",
    [
        (-1.0, 1.0),
        (2.0, -1.0),
        (float("nan"), 1.0),
        (2.0, float("inf")),
    ],
)
def test_invalid_distance(remaining, obstacle):
    with pytest.raises(ValueError):
        motion_speed(remaining, obstacle)
