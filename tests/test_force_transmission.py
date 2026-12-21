
"""TST-005: Regional force model verification."""

import pytest

from models.force_transmission import (
    validate_distribution,
    equal_distribution,
    local_velocity,
    regional_particle_count,
    regional_compressive_force,
    compressive_line_loading,
    relative_line_loading,
    distribution_imbalance,
    evaluate_collection_regions,
)


def test_equal_distribution():
    assert equal_distribution(4) == (
        0.25, 0.25, 0.25, 0.25
    )


def test_distribution_conservation():
    assert sum(
        validate_distribution([0.2, 0.3, 0.5])
    ) == pytest.approx(1)


def test_invalid_distribution():
    with pytest.raises(ValueError):
        validate_distribution([0.2, 0.3])


def test_negative_distribution():
    with pytest.raises(ValueError):
        validate_distribution([-0.2, 1.2])


def test_local_velocity():
    assert local_velocity(
        0.2, 0.5
    ) == pytest.approx(0.1)


def test_particle_count():
    assert regional_particle_count(
        120, 1 / 3
    ) == pytest.approx(40)


def test_regional_force():
    assert regional_compressive_force(
        particle_count=10,
        velocity=2,
        fluid_density=1000,
        cd=0.5,
        projected_area=0.01
    ) == pytest.approx(100)


def test_line_loading():
    assert compressive_line_loading(
        10, 0.2
    ) == pytest.approx(50)


def test_baseline_identity():
    assert relative_line_loading(
        1, 1, 1
    ) == pytest.approx(1)


def test_partition_alone_no_benefit():
    assert relative_line_loading(
        0.25, 0.25, 1
    ) == pytest.approx(1)


def test_velocity_squared_relationship():
    assert relative_line_loading(
        0.25, 0.25, 0.5
    ) == pytest.approx(0.25)


def test_unequal_distribution():
    assert relative_line_loading(
        0.5, 0.25, 1
    ) == pytest.approx(2)


def test_transmission_ratio():
    assert relative_line_loading(
        0.25, 0.25, 1, 0.5
    ) == pytest.approx(0.5)


def test_empty_region():
    assert relative_line_loading(
        0, 0.25, 1
    ) == 0


def test_balanced_distribution():
    assert distribution_imbalance(
        [0.25] * 4
    ) == pytest.approx(0)


def test_maximum_imbalance():
    assert distribution_imbalance(
        [1, 0, 0, 0]
    ) == pytest.approx(1)


def test_single_region_imbalance():
    assert distribution_imbalance([1]) == 0


def test_multiple_regions():
    result = evaluate_collection_regions(
        debris_fractions=[0.5, 0.5],
        width_fractions=[0.5, 0.5],
        velocity_ratios=[0.5, 1]
    )

    assert result[
        "relative_line_loadings"
    ] == pytest.approx((0.25, 1))

    assert result[
        "maximum_relative_loading"
    ] == pytest.approx(1)

    assert result["worst_region"] == 1


def test_invalid_width():
    with pytest.raises(ValueError):
        relative_line_loading(0.5, 0, 1)


def test_invalid_array_lengths():
    with pytest.raises(ValueError):
        evaluate_collection_regions(
            [0.5, 0.5],
            [0.5],
            [1, 1]
        )


def test_absolute_relative_consistency():
    baseline = regional_compressive_force(
        100, 0.2, 1000, 0.5, 0.001
    )

    regional = regional_compressive_force(
        25, 0.1, 1000, 0.5, 0.001
    )

    absolute_ratio = (
        compressive_line_loading(regional, 0.1)
        / compressive_line_loading(baseline, 0.4)
    )

    relative_ratio = relative_line_loading(
        0.25, 0.25, 0.5
    )

    assert absolute_ratio == pytest.approx(relative_ratio)
