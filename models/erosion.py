
"""
MOD-004: Published leading-edge erosion model.

Project: RiverPlasticRetention
Version: 0.1.0
Date: 2026-12-21

Scientific basis:
Toe, Uijttewaal and Wuthrich (2025).
Equations 18b and 19.
DOI: 10.1061/JHEND8.HYENG-14233

Angles in radians.
Velocities in m/s.
Friction coefficients dimensionless.

AI-assisted implementation.
Student review and verification required.
"""

import math

from models.hydraulics import positive, nonnegative
from models.squeezing import validate_contact_angle


def erosion_factor(
    cf_bed,
    cd,
    alpha,
    theta_max
):
    """Dimensionless erosion denominator factor."""

    theta = validate_contact_angle(theta_max)
    nonnegative(alpha, "approach angle")

    if alpha + theta > math.pi / 2:
        raise ValueError(
            "Combined angle exceeds implemented domain."
        )

    friction_ratio = (
        nonnegative(cf_bed, "bed friction")
        / positive(cd, "drag coefficient")
    )

    factor = (
        math.cos(alpha + theta) * math.tan(theta)
        + friction_ratio
        + math.sin(alpha + theta)
    )

    return positive(factor, "erosion factor")


def critical_erosion_velocity(
    rise_velocity,
    cf_bed,
    cd,
    alpha,
    theta_max
):
    """Predicted critical bulk velocity, m/s."""

    factor = erosion_factor(
        cf_bed,
        cd,
        alpha,
        theta_max
    )

    return (
        positive(rise_velocity, "rise velocity")
        / math.sqrt(factor)
    )


def erosion_index(bulk_velocity, critical_velocity):
    """Velocity divided by predicted erosion threshold."""

    return (
        nonnegative(bulk_velocity, "bulk velocity")
        / positive(critical_velocity, "critical velocity")
    )


def erosion_threshold_exceeded(
    bulk_velocity,
    critical_velocity
):
    """True when predicted threshold is reached."""

    return erosion_index(
        bulk_velocity, critical_velocity
    ) >= 1.0
