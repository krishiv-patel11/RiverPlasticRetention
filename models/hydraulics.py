
"""
MOD-001: Fundamental open-channel hydraulics.

Project: RiverPlasticRetention
Version: 0.1.0
Date: 2026-12-21

All inputs and outputs use SI units.

Assumptions:
- Rectangular open channel.
- Unobstructed cross-section.
- Incompressible fluid.
- Cross-sectional mean velocity.
- Hydraulic-diameter Reynolds number convention.

AI-assisted implementation.
Student review and verification required.
"""

import math

GRAVITY = 9.81


def positive(value, name):
    """Require a finite, strictly positive value."""
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive.")
    return value


def nonnegative(value, name):
    """Require a finite, nonnegative value."""
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative.")
    return value


def liters_per_minute_to_m3s(flow_lpm):
    """Convert L/min to m^3/s."""
    return nonnegative(flow_lpm, "flow_lpm") / 60000


def m3s_to_liters_per_minute(discharge):
    """Convert m^3/s to L/min."""
    return nonnegative(discharge, "discharge") * 60000


def cross_sectional_area(width, depth):
    """Rectangular flow area, m^2."""
    return positive(width, "width") * positive(depth, "depth")


def wetted_perimeter(width, depth):
    """Wetted channel perimeter, m."""
    return positive(width, "width") + 2 * positive(depth, "depth")


def hydraulic_radius(width, depth):
    """Hydraulic radius, m."""
    return (
        cross_sectional_area(width, depth)
        / wetted_perimeter(width, depth)
    )


def hydraulic_diameter(width, depth):
    """Equivalent hydraulic diameter, m."""
    return 4 * hydraulic_radius(width, depth)


def mean_velocity(discharge, width, depth):
    """Cross-sectional mean velocity, m/s."""
    return (
        nonnegative(discharge, "discharge")
        / cross_sectional_area(width, depth)
    )


def discharge_from_velocity(velocity, width, depth):
    """Volumetric discharge, m^3/s."""
    return (
        nonnegative(velocity, "velocity")
        * cross_sectional_area(width, depth)
    )


def reynolds_number(velocity, width, depth, nu):
    """Reynolds number based on hydraulic diameter."""
    return (
        nonnegative(velocity, "velocity")
        * hydraulic_diameter(width, depth)
        / positive(nu, "kinematic viscosity")
    )


def froude_number(velocity, depth, gravity=GRAVITY):
    """Froude number for a rectangular open channel."""
    return (
        nonnegative(velocity, "velocity")
        / math.sqrt(
            positive(gravity, "gravity")
            * positive(depth, "depth")
        )
    )


def critical_depth(discharge, width, gravity=GRAVITY):
    """Critical depth for rectangular open-channel flow."""
    q = (
        positive(discharge, "discharge")
        / positive(width, "width")
    )
    return (q**2 / positive(gravity, "gravity"))**(1 / 3)


def specific_energy(velocity, depth, gravity=GRAVITY):
    """Specific energy, m, assuming velocity coefficient = 1."""
    return (
        positive(depth, "depth")
        + nonnegative(velocity, "velocity")**2
        / (2 * positive(gravity, "gravity"))
    )
