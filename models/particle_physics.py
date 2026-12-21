
"""
MOD-002: Fundamental particle physics.

Project: RiverPlasticRetention
Version: 0.1.0
Date: 2026-12-21

All quantities use SI units.

Assumptions:
- Homogeneous spherical particles for sphere calculations.
- Prescribed drag coefficient.
- Hydrostatic buoyancy.
- No particle contact, turbulence or surface tension model.

AI-assisted implementation.
Student review and verification required.
"""

import math

from models.hydraulics import (
    positive,
    nonnegative,
    GRAVITY,
)


def sphere_volume(diameter):
    """Particle volume, m^3."""
    return math.pi * positive(diameter, "diameter")**3 / 6


def sphere_projected_area(diameter):
    """Full circular projected area, m^2."""
    return math.pi * positive(diameter, "diameter")**2 / 4


def particle_mass(diameter, particle_density):
    """Particle mass, kg."""
    return (
        sphere_volume(diameter)
        * positive(particle_density, "particle density")
    )


def particle_weight(diameter, particle_density, gravity=GRAVITY):
    """Downward gravitational force magnitude, N."""
    return (
        particle_mass(diameter, particle_density)
        * positive(gravity, "gravity")
    )


def buoyancy_force(submerged_volume, fluid_density, gravity=GRAVITY):
    """Upward buoyancy force magnitude, N."""
    return (
        nonnegative(submerged_volume, "submerged volume")
        * positive(fluid_density, "fluid density")
        * positive(gravity, "gravity")
    )


def drag_force(relative_speed, fluid_density, cd, projected_area):
    """Quadratic drag force magnitude, N."""
    return (
        0.5
        * positive(fluid_density, "fluid density")
        * positive(cd, "drag coefficient")
        * positive(projected_area, "projected area")
        * nonnegative(relative_speed, "relative speed")**2
    )


def net_submerged_force(
    diameter,
    particle_density,
    fluid_density,
    gravity=GRAVITY
):
    """
    Net upward hydrostatic and gravitational force, N.

    Positive: upward.
    Negative: downward.
    Zero: neutral buoyancy.
    """
    volume = sphere_volume(diameter)

    return (
        positive(fluid_density, "fluid density")
        - positive(particle_density, "particle density")
    ) * positive(gravity, "gravity") * volume


def equilibrium_submerged_fraction(
    particle_density,
    fluid_density
):
    """
    Equilibrium submerged volume fraction.

    Neglects surface tension and external forces.
    Only applies to floating or neutrally buoyant objects.
    """
    ratio = (
        positive(particle_density, "particle density")
        / positive(fluid_density, "fluid density")
    )

    if ratio > 1:
        raise ValueError(
            "Particle is denser than fluid; "
            "floating equilibrium is unavailable."
        )

    return ratio


def particle_reynolds_number(relative_speed, diameter, nu):
    """Particle Reynolds number based on sphere diameter."""
    return (
        nonnegative(relative_speed, "relative speed")
        * positive(diameter, "diameter")
        / positive(nu, "kinematic viscosity")
    )


def terminal_rise_velocity(
    diameter,
    particle_density,
    fluid_density,
    cd,
    gravity=GRAVITY
):
    """
    Idealized terminal rise velocity, m/s.

    Fully submerged isolated sphere.
    Constant prescribed drag coefficient.
    """
    force = net_submerged_force(
        diameter,
        particle_density,
        fluid_density,
        gravity
    )

    if force < 0:
        raise ValueError(
            "Particle sinks rather than rises."
        )

    area = sphere_projected_area(diameter)

    return math.sqrt(
        2 * force
        / (
            positive(fluid_density, "fluid density")
            * positive(cd, "drag coefficient")
            * area
        )
    )
