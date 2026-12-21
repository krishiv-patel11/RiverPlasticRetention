
"""TST-004: Analytical erosion model verification."""

import math
import pytest

from models.erosion import (
    erosion_factor,
    critical_erosion_velocity,
    erosion_index,
    erosion_threshold_exceeded,
)


def test_erosion_factor():
    result = erosion_factor(
        cf_bed=0,
        cd=0.5,
        alpha=0,
        theta_max=math.pi / 4
    )

    assert result == pytest.approx(math.sqrt(2))


def test_trigonometric_equivalence():
    alpha = 0.3
    theta = 0.4
    cf = 0.006
    cd = 0.5

    expected = (
        math.sin(alpha + 2 * theta)
        / math.cos(theta)
        + cf / cd
    )

    assert erosion_factor(
        cf, cd, alpha, theta
    ) == pytest.approx(expected)


def test_critical_velocity():
    result = critical_erosion_velocity(
        0.2, 0, 0.5, 0, math.pi / 4
    )

    assert result == pytest.approx(
        0.2 / math.sqrt(math.sqrt(2))
    )


def test_increased_friction():
    low = critical_erosion_velocity(
        0.2, 0.001, 0.5, 0.3, 0.4
    )

    high = critical_erosion_velocity(
        0.2, 0.02, 0.5, 0.3, 0.4
    )

    assert high < low


def test_index():
    assert erosion_index(
        0.2, 0.1
    ) == pytest.approx(2)


def test_threshold():
    assert erosion_threshold_exceeded(0.1, 0.1)
    assert not erosion_threshold_exceeded(0.09, 0.1)


def test_invalid_angle():
    with pytest.raises(ValueError):
        erosion_factor(0.01, 0.5, -0.1, 0.4)


def test_invalid_combined_angle():
    with pytest.raises(ValueError):
        erosion_factor(0.01, 0.5, 1.2, 0.8)


def test_invalid_drag():
    with pytest.raises(ValueError):
        erosion_factor(0.01, 0, 0.3, 0.4)
