
"""
MOD-003: Published squeezing instability model.

Project: RiverPlasticRetention
Version: 0.1.0
Date: 2026-12-21

Scientific basis:
Toe, Uijttewaal and Wuthrich (2025).
Journal of Hydraulic Engineering.
Equation 14b.
DOI: 10.1061/JHEND8.HYENG-14233

Assumptions:
- Idealized floating spherical particles.
- Continuous accumulation.
- Prescribed friction and drag coefficients.
- Prescribed maximum particle misalignment.
- SI units; angles in radians.

AI-assisted implementation.
Student review and verification required.
"""

import math

from models.hydraulics import positive, nonnegative


def validate_contact_angle(theta):
    """Require a contact angle between zero and pi/2."""
    positive(theta, "theta")

    if theta >= math.pi / 2:
        raise ValueError("theta must be below pi/2.")

    return theta


def normalized_carpet_length(length, diameter):
    """Dimensionless accumulation length."""
    return (
        positive(length, "carpet length")
        / positive(diameter, "particle diameter")
    )


def friction_coefficient(friction_velocity, bulk_velocity):
    """Friction coefficient from Equation 27."""
    return 2 * (
        nonnegative(
            friction_velocity, "friction velocity"
        )
        / positive(bulk_velocity, "bulk velocity")
    )**2


def squeezing_factor(
    length,
    diameter,
    cf_carpet,
    cd,
    theta_max
):
    """Dimensionless squeezing denominator factor."""

    length_ratio = normalized_carpet_length(
        length, diameter
    )

    friction_ratio = (
        nonnegative(cf_carpet, "carpet friction")
        / positive(cd, "drag coefficient")
    )

    theta = validate_contact_angle(theta_max)

    return (
        (8 / math.pi)
        * friction_ratio
        * length_ratio
        + 2
    ) * math.tan(theta)


def critical_squeezing_velocity(
    rise_velocity,
    length,
    diameter,
    cf_carpet,
    cd,
    theta_max
):
    """Predicted critical bulk velocity, m/s."""

    factor = squeezing_factor(
        length,
        diameter,
        cf_carpet,
        cd,
        theta_max
    )

    return (
        positive(rise_velocity, "rise velocity")
        / math.sqrt(factor)
    )


def squeezing_index(bulk_velocity, critical_velocity):
    """Velocity divided by predicted threshold."""

    return (
        nonnegative(bulk_velocity, "bulk velocity")
        / positive(critical_velocity, "critical velocity")
    )


def squeezing_threshold_exceeded(
    bulk_velocity,
    critical_velocity
):
    """True when predicted threshold is reached."""

    return squeezing_index(
        bulk_velocity, critical_velocity
    ) >= 1.0
