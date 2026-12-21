
"""TST-003: Analytical squeezing model verification."""

import math
import pytest

from models.squeezing import (
    normalized_carpet_length,
    friction_coefficient,
    squeezing_factor,
    critical_squeezing_velocity,
    squeezing_index,
    squeezing_threshold_exceeded,
)


def test_normalized_length():
    assert normalized_carpet_length(
        1.0, 0.02
    ) == pytest.approx(50)


def test_friction_coefficient():
    assert friction_coefficient(
        0.01, 0.1
    ) == pytest.approx(0.02)


def test_squeezing_factor():
    factor = squeezing_factor(
        length=1,
        diameter=0.02,
        cf_carpet=0.01,
        cd=0.5,
        theta_max=math.pi / 4
    )

    assert factor == pytest.approx(
        8 / math.pi + 2
    )


def test_zero_carpet_friction():
    factor = squeezing_factor(
        1, 0.02, 0, 0.5, math.pi / 4
    )

    assert factor == pytest.approx(2)


def test_critical_velocity():
    velocity = critical_squeezing_velocity(
        0.2, 1, 0.02, 0, 0.5, math.pi / 4
    )

    assert velocity == pytest.approx(
        0.2 / math.sqrt(2)
    )


def test_longer_carpet_lower_threshold():
    short = critical_squeezing_velocity(
        0.2, 0.5, 0.02, 0.01, 0.5, 0.5
    )

    long = critical_squeezing_velocity(
        0.2, 1.0, 0.02, 0.01, 0.5, 0.5
    )

    assert long < short


def test_index():
    assert squeezing_index(
        0.15, 0.1
    ) == pytest.approx(1.5)


def test_threshold():
    assert squeezing_threshold_exceeded(0.1, 0.1)
    assert not squeezing_threshold_exceeded(0.09, 0.1)


@pytest.mark.parametrize(
    "theta", [0, -0.1, math.pi / 2]
)
def test_invalid_angle(theta):
    with pytest.raises(ValueError):
        squeezing_factor(
            1, 0.02, 0.01, 0.5, theta
        )


def test_invalid_length():
    with pytest.raises(ValueError):
        normalized_carpet_length(0, 0.02)
