
"""
MOD-006: Hydraulic geometry and blockage model.

Project: RiverPlasticRetention
Version: 0.1.0
Date: 2026-12-21

Classification:
Preliminary geometric and continuity model.

SI units throughout.
Guide angles supplied in degrees.

Does not predict:
- Particle trajectories
- Local storage-region velocity
- Hydraulic head loss
- Capture efficiency
- Turbulence or flow separation

AI-assisted implementation.
Student review and verification required.
"""

import math

from models.hydraulics import (
    positive,
    nonnegative,
    cross_sectional_area,
)


def validate_guide_angle(angle_deg):
    """Validate angle measured relative to flow."""

    nonnegative(angle_deg, "guide angle")

    if angle_deg > 90:
        raise ValueError(
            "Guide angle must be between 0 and 90 degrees."
        )

    return angle_deg


def transverse_guide_reach(length, angle_deg):
    """Transverse projection of a guide, m."""

    return (
        positive(length, "guide length")
        * math.sin(
            math.radians(
                validate_guide_angle(angle_deg)
            )
        )
    )


def longitudinal_guide_reach(length, angle_deg):
    """Longitudinal projection of a guide, m."""

    return (
        positive(length, "guide length")
        * math.cos(
            math.radians(
                validate_guide_angle(angle_deg)
            )
        )
    )


def storage_surface_area(width, length):
    """Rectangular storage surface area, m^2."""

    return (
        positive(width, "storage width")
        * positive(length, "storage length")
    )


def projected_blocked_area(
    transverse_width,
    submerged_depth
):
    """
    Idealized transverse blocked area, m^2.

    Assumes an impermeable rectangular projection.
    """

    return (
        nonnegative(
            transverse_width, "transverse width"
        )
        * nonnegative(
            submerged_depth, "submerged depth"
        )
    )


def blockage_ratio(
    channel_width,
    water_depth,
    blocked_area
):
    """Fraction of cross-section geometrically blocked."""

    total_area = cross_sectional_area(
        channel_width, water_depth
    )

    blocked_area = nonnegative(
        blocked_area, "blocked area"
    )

    if blocked_area >= total_area:
        raise ValueError(
            "Blockage must be smaller than channel area."
        )

    return blocked_area / total_area


def open_area_fraction(
    channel_width,
    water_depth,
    blocked_area
):
    """Remaining geometric open-area fraction."""

    return 1 - blockage_ratio(
        channel_width,
        water_depth,
        blocked_area
    )


def effective_open_area(
    channel_width,
    water_depth,
    blocked_area
):
    """Remaining geometric flow area, m^2."""

    fraction = open_area_fraction(
        channel_width,
        water_depth,
        blocked_area
    )

    return (
        cross_sectional_area(
            channel_width, water_depth
        )
        * fraction
    )


def idealized_open_velocity(
    discharge,
    channel_width,
    water_depth,
    blocked_area
):
    """
    Mean velocity through remaining open area, m/s.

    Assumes prescribed unchanged discharge.
    """

    return (
        nonnegative(discharge, "discharge")
        / effective_open_area(
            channel_width,
            water_depth,
            blocked_area
        )
    )


def idealized_velocity_ratio(blockage):
    """Open-area velocity divided by baseline velocity."""

    nonnegative(blockage, "blockage")

    if blockage >= 1:
        raise ValueError(
            "Blockage must be smaller than 1."
        )

    return 1 / (1 - blockage)


def evaluate_guide_geometry(
    channel_width,
    water_depth,
    guide_length,
    guide_angle_deg,
    submerged_depth,
    discharge
):
    """
    Evaluate a simplified single-guide geometry.

    Blockage is an idealized projected-area estimate,
    not a resolved three-dimensional flow calculation.
    """

    positive(channel_width, "channel width")
    positive(water_depth, "water depth")
    nonnegative(submerged_depth, "submerged depth")
    nonnegative(discharge, "discharge")

    transverse = transverse_guide_reach(
        guide_length, guide_angle_deg
    )

    longitudinal = longitudinal_guide_reach(
        guide_length, guide_angle_deg
    )

    if transverse > channel_width:
        raise ValueError(
            "Guide extends beyond channel width."
        )

    if submerged_depth > water_depth:
        raise ValueError(
            "Submerged depth exceeds water depth."
        )

    blocked = projected_blocked_area(
        transverse, submerged_depth
    )

    blockage = blockage_ratio(
        channel_width,
        water_depth,
        blocked
    )

    return {
        "transverse_reach_m": transverse,
        "longitudinal_reach_m": longitudinal,
        "projected_blocked_area_m2": blocked,
        "blockage_ratio": blockage,
        "open_area_fraction": 1 - blockage,
        "open_area_m2": effective_open_area(
            channel_width,
            water_depth,
            blocked
        ),
        "idealized_velocity_ratio":
            idealized_velocity_ratio(blockage),
        "idealized_open_velocity_m_s":
            idealized_open_velocity(
                discharge,
                channel_width,
                water_depth,
                blocked
            )
    }
