
"""TST-006: Hydraulic geometry verification."""

import math
import pytest

from models.hydraulic_geometry import (
    transverse_guide_reach,
    longitudinal_guide_reach,
    storage_surface_area,
    projected_blocked_area,
    blockage_ratio,
    open_area_fraction,
    effective_open_area,
    idealized_open_velocity,
    idealized_velocity_ratio,
    evaluate_guide_geometry,
)


def test_transverse_projection():
    assert transverse_guide_reach(
        1, 30
    ) == pytest.approx(0.5)


def test_longitudinal_projection():
    assert longitudinal_guide_reach(
        1, 60
    ) == pytest.approx(0.5)


def test_projection_identity():
    x = longitudinal_guide_reach(1, 35)
    y = transverse_guide_reach(1, 35)

    assert math.hypot(x, y) == pytest.approx(1)


def test_zero_angle():
    assert transverse_guide_reach(1, 0) == 0


def test_perpendicular_guide():
    assert transverse_guide_reach(
        1, 90
    ) == pytest.approx(1)


def test_storage_area():
    assert storage_surface_area(
        0.2, 0.3
    ) == pytest.approx(0.06)


def test_blocked_area():
    assert projected_blocked_area(
        0.1, 0.02
    ) == pytest.approx(0.002)


def test_blockage_ratio():
    assert blockage_ratio(
        0.2, 0.1, 0.005
    ) == pytest.approx(0.25)


def test_open_area_fraction():
    assert open_area_fraction(
        0.2, 0.1, 0.005
    ) == pytest.approx(0.75)


def test_effective_area():
    assert effective_open_area(
        0.2, 0.1, 0.005
    ) == pytest.approx(0.015)


def test_zero_blockage():
    assert idealized_velocity_ratio(0) == 1


def test_velocity_ratio():
    assert idealized_velocity_ratio(
        0.5
    ) == pytest.approx(2)


def test_open_velocity():
    assert idealized_open_velocity(
        0.003, 0.2, 0.1, 0.005
    ) == pytest.approx(0.2)


def test_continuity():
    discharge = 0.003

    area = effective_open_area(
        0.2, 0.1, 0.005
    )

    velocity = idealized_open_velocity(
        discharge, 0.2, 0.1, 0.005
    )

    assert area * velocity == pytest.approx(
        discharge
    )


@pytest.mark.parametrize("angle", [-10, 100])
def test_invalid_angle(angle):
    with pytest.raises(ValueError):
        transverse_guide_reach(1, angle)


def test_complete_blockage():
    with pytest.raises(ValueError):
        idealized_velocity_ratio(1)


def test_guide_exceeds_width():
    with pytest.raises(ValueError):
        evaluate_guide_geometry(
            0.2, 0.1, 0.3, 90, 0.02, 0.001
        )


def test_guide_exceeds_depth():
    with pytest.raises(ValueError):
        evaluate_guide_geometry(
            0.2, 0.1, 0.1, 45, 0.2, 0.001
        )


def test_complete_geometry():
    result = evaluate_guide_geometry(
        channel_width=0.2,
        water_depth=0.1,
        guide_length=0.1,
        guide_angle_deg=30,
        submerged_depth=0.04,
        discharge=0.002
    )

    assert result[
        "transverse_reach_m"
    ] == pytest.approx(0.05)

    assert result[
        "blockage_ratio"
    ] == pytest.approx(0.1)

    assert result[
        "idealized_velocity_ratio"
    ] == pytest.approx(1 / 0.9)
