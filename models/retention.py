
"""
MOD-007: Debris routing and retention accounting.

Project: RiverPlasticRetention
Version: 0.1.0
Date: 2026-12-21

Classification:
Conservation-based performance accounting model.

This module calculates performance metrics from
supplied observations or model inputs.

It does not independently predict particle routing,
squeezing, erosion or escape probabilities.

AI-assisted implementation.
Student review and verification required.
"""

import math

from models.hydraulics import positive, nonnegative


def validate_fraction(value, name="fraction"):
    """Require a dimensionless fraction from zero to one."""

    nonnegative(value, name)

    if value > 1:
        raise ValueError(f"{name} cannot exceed 1.")

    return value


def capture_efficiency(incoming, captured):
    """Fraction of incoming debris initially captured."""

    positive(incoming, "incoming")
    nonnegative(captured, "captured")

    if captured > incoming:
        raise ValueError(
            "Captured cannot exceed incoming."
        )

    return captured / incoming


def conditional_retention(captured, retained):
    """Fraction of initially captured debris retained."""

    positive(captured, "captured")
    nonnegative(retained, "retained")

    if retained > captured:
        raise ValueError(
            "Retained cannot exceed captured."
        )

    return retained / captured


def overall_retention(incoming, retained):
    """Fraction of all incoming debris retained."""

    positive(incoming, "incoming")
    nonnegative(retained, "retained")

    if retained > incoming:
        raise ValueError(
            "Retained cannot exceed incoming."
        )

    return retained / incoming


def combined_retention(
    capture_fraction,
    conditional_retention_fraction
):
    """Overall retention from supplied efficiencies."""

    return (
        validate_fraction(
            capture_fraction,
            "capture fraction"
        )
        * validate_fraction(
            conditional_retention_fraction,
            "conditional retention"
        )
    )


def downstream_export(bypass, escaped):
    """Total debris exported downstream."""

    return (
        nonnegative(bypass, "bypass")
        + nonnegative(escaped, "escaped")
    )


def export_fraction(incoming, exported):
    """Downstream export normalized by incoming debris."""

    positive(incoming, "incoming")
    nonnegative(exported, "exported")

    if exported > incoming:
        raise ValueError(
            "Export cannot exceed incoming."
        )

    return exported / incoming


def relative_export_reduction(
    baseline_export_fraction,
    prototype_export_fraction
):
    """Relative reduction in normalized downstream export."""

    validate_fraction(
        baseline_export_fraction,
        "baseline export fraction"
    )

    validate_fraction(
        prototype_export_fraction,
        "prototype export fraction"
    )

    positive(
        baseline_export_fraction,
        "baseline export fraction"
    )

    return (
        1
        - prototype_export_fraction
        / baseline_export_fraction
    )


def particle_balance_residual(
    incoming,
    retained,
    bypass,
    escaped,
    in_transit=0,
    unrecovered=0
):
    """Difference between introduced and accounted debris."""

    quantities = (
        incoming,
        retained,
        bypass,
        escaped,
        in_transit,
        unrecovered
    )

    for value in quantities:
        nonnegative(value, "particle quantity")

    accounted = (
        retained
        + bypass
        + escaped
        + in_transit
        + unrecovered
    )

    return incoming - accounted


def recovery_fraction(
    incoming,
    retained,
    bypass,
    escaped,
    in_transit=0
):
    """Fraction physically located or recovered."""

    positive(incoming, "incoming")

    quantities = (
        retained,
        bypass,
        escaped,
        in_transit
    )

    for value in quantities:
        nonnegative(value, "particle quantity")

    recovered = sum(quantities)

    if recovered > incoming:
        raise ValueError(
            "Recovered quantity exceeds incoming."
        )

    return recovered / incoming


def occupancy_fraction(particle_count, capacity):
    """
    Regional occupancy relative to supplied capacity.

    Values above one are permitted to indicate
    overcapacity rather than being silently clipped.
    """

    return (
        nonnegative(particle_count, "particle count")
        / positive(capacity, "capacity")
    )


def remaining_capacity(particle_count, capacity):
    """Nonnegative remaining nominal capacity."""

    positive(capacity, "capacity")
    nonnegative(particle_count, "particle count")

    return max(0, capacity - particle_count)


def evaluate_retention(
    incoming,
    retained,
    bypass,
    escaped,
    in_transit=0,
    unrecovered=0
):
    """
    Evaluate particle accounting and retention metrics.

    Assumes an initially empty collector.

    Bypass:
        Exported without ever being captured.

    Escaped:
        Previously captured, then exported downstream.

    Retained:
        Located within the collector at observation end.

    Conditional retention and initial capture are
    reported only for completely classified trials.
    """

    positive(incoming, "incoming")

    residual = particle_balance_residual(
        incoming,
        retained,
        bypass,
        escaped,
        in_transit,
        unrecovered
    )

    if not math.isclose(
        residual,
        0,
        rel_tol=0,
        abs_tol=1e-9
    ):
        raise ValueError(
            "Particle balance does not close."
        )

    exported = downstream_export(bypass, escaped)

    complete = (
        in_transit == 0
        and unrecovered == 0
    )

    captured = (
        retained + escaped
        if complete else None
    )

    capture = (
        capture_efficiency(incoming, captured)
        if complete else None
    )

    conditional = (
        conditional_retention(captured, retained)
        if complete and captured > 0
        else None
    )

    return {
        "incoming": incoming,
        "captured": captured,
        "retained": retained,
        "bypass": bypass,
        "escaped": escaped,
        "in_transit": in_transit,
        "unrecovered": unrecovered,
        "downstream_export": exported,
        "capture_efficiency": capture,
        "conditional_retention": conditional,
        "overall_retention":
            overall_retention(incoming, retained),
        "export_fraction":
            export_fraction(incoming, exported),
        "recovery_fraction":
            recovery_fraction(
                incoming,
                retained,
                bypass,
                escaped,
                in_transit
            ),
        "balance_residual": residual,
        "complete_trial": complete
    }
