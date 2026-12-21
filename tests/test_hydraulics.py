
"""TST-001: Analytical hydraulic equation checks."""

import pytest

from models.hydraulics import (
    liters_per_minute_to_m3s,
    m3s_to_liters_per_minute,
    cross_sectional_area,
    wetted_perimeter,
    hydraulic_radius,
    hydraulic_diameter,
    mean_velocity,
    discharge_from_velocity,
    reynolds_number,
    froude_number,
    critical_depth,
    specific_energy,
)


def test_flow_conversion():
    assert liters_per_minute_to_m3s(60) == pytest.approx(0.001)


def test_reverse_flow_conversion():
    assert m3s_to_liters_per_minute(0.001) == pytest.approx(60)


def test_area():
    assert cross_sectional_area(0.2, 0.1) == pytest.approx(0.02)


def test_wetted_perimeter():
    assert wetted_perimeter(0.2, 0.1) == pytest.approx(0.4)


def test_hydraulic_radius():
    assert hydraulic_radius(0.2, 0.1) == pytest.approx(0.05)


def test_hydraulic_diameter():
    assert hydraulic_diameter(0.2, 0.1) == pytest.approx(0.2)


def test_mean_velocity():
    assert mean_velocity(0.004, 0.2, 0.1) == pytest.approx(0.2)


def test_discharge():
    assert discharge_from_velocity(
        0.2, 0.2, 0.1
    ) == pytest.approx(0.004)


def test_continuity_round_trip():
    q = 0.003
    u = mean_velocity(q, 0.2, 0.1)

    assert discharge_from_velocity(
        u, 0.2, 0.1
    ) == pytest.approx(q)


def test_reynolds_number():
    assert reynolds_number(
        0.2, 0.2, 0.1, 1e-6
    ) == pytest.approx(40000)


def test_froude_number():
    assert froude_number(
        1.0, 0.1, gravity=10
    ) == pytest.approx(1.0)


def test_critical_depth():
    q = 0.01
    w = 0.2

    h = critical_depth(q, w)
    u = mean_velocity(q, w, h)

    assert froude_number(u, h) == pytest.approx(1.0)


def test_specific_energy():
    assert specific_energy(
        2.0, 0.1, gravity=10
    ) == pytest.approx(0.3)


def test_zero_flow():
    assert mean_velocity(0, 0.2, 0.1) == 0


@pytest.mark.parametrize("depth", [0, -1, float("nan")])
def test_invalid_depth(depth):
    with pytest.raises(ValueError):
        mean_velocity(0.01, 0.2, depth)


def test_negative_discharge():
    with pytest.raises(ValueError):
        mean_velocity(-0.01, 0.2, 0.1)
