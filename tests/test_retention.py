
"""TST-007: Retention accounting verification."""

import pytest

from models.retention import (
    capture_efficiency,
    conditional_retention,
    overall_retention,
    combined_retention,
    downstream_export,
    export_fraction,
    relative_export_reduction,
    particle_balance_residual,
    recovery_fraction,
    occupancy_fraction,
    remaining_capacity,
    evaluate_retention,
)


def test_capture_efficiency():
    assert capture_efficiency(
        100, 80
    ) == pytest.approx(0.8)


def test_conditional_retention():
    assert conditional_retention(
        80, 60
    ) == pytest.approx(0.75)


def test_overall_retention():
    assert overall_retention(
        100, 60
    ) == pytest.approx(0.6)


def test_combined_retention():
    assert combined_retention(
        0.8, 0.75
    ) == pytest.approx(0.6)


def test_downstream_export():
    assert downstream_export(20, 20) == 40


def test_export_fraction():
    assert export_fraction(
        100, 40
    ) == pytest.approx(0.4)


def test_relative_export_reduction():
    assert relative_export_reduction(
        0.4, 0.2
    ) == pytest.approx(0.5)


def test_negative_improvement():
    assert relative_export_reduction(
        0.2, 0.4
    ) == pytest.approx(-1)


def test_closed_particle_balance():
    assert particle_balance_residual(
        100, 60, 20, 20
    ) == 0


def test_missing_particles():
    assert particle_balance_residual(
        100, 60, 20, 15
    ) == 5


def test_balance_with_unrecovered():
    assert particle_balance_residual(
        100, 60, 20, 15,
        unrecovered=5
    ) == 0


def test_recovery_fraction():
    assert recovery_fraction(
        100, 60, 20, 15
    ) == pytest.approx(0.95)


def test_occupancy():
    assert occupancy_fraction(
        50, 100
    ) == pytest.approx(0.5)


def test_overcapacity():
    assert occupancy_fraction(
        120, 100
    ) == pytest.approx(1.2)


def test_remaining_capacity():
    assert remaining_capacity(60, 100) == 40


def test_full_capacity():
    assert remaining_capacity(120, 100) == 0


def test_complete_trial():
    result = evaluate_retention(
        100, 60, 20, 20
    )

    assert result["complete_trial"]
    assert result["captured"] == 80
    assert result["capture_efficiency"] == pytest.approx(0.8)
    assert result["conditional_retention"] == pytest.approx(0.75)
    assert result["overall_retention"] == pytest.approx(0.6)
    assert result["export_fraction"] == pytest.approx(0.4)
    assert result["recovery_fraction"] == 1


def test_perfect_retention():
    result = evaluate_retention(
        100, 100, 0, 0
    )

    assert result["overall_retention"] == 1
    assert result["export_fraction"] == 0


def test_zero_capture():
    result = evaluate_retention(
        100, 0, 100, 0
    )

    assert result["capture_efficiency"] == 0
    assert result["conditional_retention"] is None


def test_incomplete_trial():
    result = evaluate_retention(
        100, 60, 20, 15,
        unrecovered=5
    )

    assert not result["complete_trial"]
    assert result["capture_efficiency"] is None
    assert result["conditional_retention"] is None
    assert result["recovery_fraction"] == pytest.approx(0.95)


def test_particles_in_transit():
    result = evaluate_retention(
        100, 60, 20, 15,
        in_transit=5
    )

    assert not result["complete_trial"]
    assert result["recovery_fraction"] == 1


def test_invalid_balance():
    with pytest.raises(ValueError):
        evaluate_retention(100, 60, 20, 15)


def test_invalid_capture():
    with pytest.raises(ValueError):
        capture_efficiency(100, 110)


def test_invalid_fraction():
    with pytest.raises(ValueError):
        combined_retention(1.2, 0.5)


def test_zero_baseline_export():
    with pytest.raises(ValueError):
        relative_export_reduction(0, 0.1)


def test_zero_incoming():
    with pytest.raises(ValueError):
        evaluate_retention(0, 0, 0, 0)


def test_negative_quantity():
    with pytest.raises(ValueError):
        evaluate_retention(100, 110, -10, 0)
