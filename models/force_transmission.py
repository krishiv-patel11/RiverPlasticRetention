
"""
MOD-005: Regional force transmission model.

Project: RiverPlasticRetention
Version: 0.1.0
Date: 2026-12-21

Classification:
Proposed engineering approximation.
Not experimentally calibrated or validated.

All physical quantities use SI units.

Assumptions:
- Mechanically independent storage regions.
- Identical particle properties.
- Prescribed local velocity ratios.
- Lumped effective force transmission.
- No explicit particle contact network.

AI-assisted implementation.
Student review and verification required.
"""

import math

from models.hydraulics import positive, nonnegative
from models.particle_physics import drag_force


def validate_distribution(fractions):
    """Validate captured debris distribution."""

    fractions = tuple(fractions)

    if not fractions:
        raise ValueError("At least one region is required.")

    for fraction in fractions:
        nonnegative(fraction, "debris fraction")

    if not math.isclose(
        sum(fractions),
        1.0,
        rel_tol=0,
        abs_tol=1e-9
    ):
        raise ValueError("Debris fractions must sum to 1.")

    return fractions


def equal_distribution(region_count):
    """Return equal debris fractions."""

    if not isinstance(region_count, int):
        raise ValueError("Region count must be an integer.")

    if region_count < 1:
        raise ValueError("At least one region is required.")

    return tuple(
        1 / region_count
        for _ in range(region_count)
    )


def local_velocity(upstream_velocity, velocity_ratio):
    """Local water velocity, m/s."""

    return (
        nonnegative(upstream_velocity, "upstream velocity")
        * nonnegative(velocity_ratio, "velocity ratio")
    )


def regional_particle_count(total_particles, fraction):
    """
    Expected regional particle count.

    May be fractional in a reduced-order model.
    """

    nonnegative(fraction, "debris fraction")

    if fraction > 1:
        raise ValueError("Fraction cannot exceed 1.")

    return (
        nonnegative(total_particles, "total particles")
        * fraction
    )


def regional_compressive_force(
    particle_count,
    velocity,
    fluid_density,
    cd,
    projected_area,
    transmission_coefficient=1.0
):
    """Approximate regional compressive force, N."""

    individual_drag = drag_force(
        velocity,
        fluid_density,
        cd,
        projected_area
    )

    return (
        nonnegative(particle_count, "particle count")
        * individual_drag
        * nonnegative(
            transmission_coefficient,
            "transmission coefficient"
        )
    )


def compressive_line_loading(force, width):
    """Width-normalized compressive loading, N/m."""

    return (
        nonnegative(force, "compressive force")
        / positive(width, "region width")
    )


def relative_line_loading(
    debris_fraction,
    width_fraction,
    velocity_ratio,
    transmission_ratio=1.0
):
    """Dimensionless loading relative to baseline."""

    nonnegative(debris_fraction, "debris fraction")

    if debris_fraction > 1:
        raise ValueError("Debris fraction cannot exceed 1.")

    return (
        nonnegative(transmission_ratio, "transmission ratio")
        * debris_fraction
        / positive(width_fraction, "width fraction")
        * nonnegative(velocity_ratio, "velocity ratio")**2
    )


def distribution_imbalance(fractions):
    """
    Normalized maximum occupancy imbalance.

    0: equal distribution.
    1: all debris enters one region.

    Single-region collector returns zero.
    """

    fractions = validate_distribution(fractions)
    count = len(fractions)

    if count == 1:
        return 0.0

    return (
        (max(fractions) - 1 / count)
        / (1 - 1 / count)
    )


def evaluate_collection_regions(
    debris_fractions,
    width_fractions,
    velocity_ratios,
    transmission_ratios=None
):
    """
    Calculate relative loading for multiple regions.

    Width fractions are relative to baseline width.
    They need not sum to one because alternative
    geometries may have different total storage widths.

    Does not predict capture or escape probability.
    """

    debris_fractions = validate_distribution(
        debris_fractions
    )

    count = len(debris_fractions)

    width_fractions = tuple(width_fractions)
    velocity_ratios = tuple(velocity_ratios)

    if transmission_ratios is None:
        transmission_ratios = (1.0,) * count
    else:
        transmission_ratios = tuple(transmission_ratios)

    if not (
        len(width_fractions)
        == len(velocity_ratios)
        == len(transmission_ratios)
        == count
    ):
        raise ValueError("Region arrays must match.")

    loads = tuple(
        relative_line_loading(p, w, b, k)
        for p, w, b, k in zip(
            debris_fractions,
            width_fractions,
            velocity_ratios,
            transmission_ratios
        )
    )

    return {
        "region_count": count,
        "relative_line_loadings": loads,
        "maximum_relative_loading": max(loads),
        "mean_relative_loading": sum(loads) / count,
        "worst_region": loads.index(max(loads)),
        "distribution_imbalance":
            distribution_imbalance(debris_fractions),
        "total_relative_storage_width":
            sum(width_fractions),
        "maximum_loading_reduction":
            1 - max(loads)
    }
