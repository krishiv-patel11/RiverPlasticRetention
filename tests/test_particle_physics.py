
"""TST-002: Analytical particle physics checks."""

import math
import pytest

from models.particle_physics import (
    sphere_volume,
    sphere_projected_area,
    particle_mass,
    particle_weight,
    buoyancy_force,
    drag_force,
    net_submerged_force,
    equilibrium_submerged_fraction,
    particle_reynolds_number,
    terminal_rise_velocity,
)


def test_sphere_volume():
    assert sphere_volume(2) == pytest.approx(4 * math.pi / 3)


def test_projected_area():
    assert sphere_projected_area(2) == pytest.approx(math.pi)


def test_volume_scaling():
    assert sphere_volume(2) / sphere_volume(1) == pytest.approx(8)


def test_area_scaling():
    assert sphere_projected_area(2) / sphere_projected_area(1) == 4


def test_particle_mass():
    assert particle_mass(2, 3) == pytest.approx(4 * math.pi)


def test_particle_weight():
    assert particle_weight(
        2, 3, gravity=10
    ) == pytest.approx(40 * math.pi)


def test_buoyancy():
    assert buoyancy_force(
        0.001, 1000, gravity=10
    ) == pytest.approx(10)


def test_drag():
    assert drag_force(
        2, 1000, 0.5, 0.01
    ) == pytest.approx(10)


def test_drag_velocity_scaling():
    f1 = drag_force(1, 1000, 0.5, 0.01)
    f2 = drag_force(2, 1000, 0.5, 0.01)

    assert f2 / f1 == pytest.approx(4)


def test_zero_drag():
    assert drag_force(0, 1000, 0.5, 0.01) == 0


def test_neutral_buoyancy():
    assert net_submerged_force(0.02, 1000, 1000) == 0


def test_positive_buoyancy():
    assert net_submerged_force(0.02, 900, 1000) > 0


def test_negative_buoyancy():
    assert net_submerged_force(0.02, 1100, 1000) < 0


def test_submerged_fraction():
    assert equilibrium_submerged_fraction(
        900, 1000
    ) == pytest.approx(0.9)


def test_particle_reynolds():
    assert particle_reynolds_number(
        0.1, 0.02, 1e-6
    ) == pytest.approx(2000)


def test_terminal_rise_force_balance():
    d = 0.02
    rho_p = 900
    rho_f = 1000
    cd = 0.5

    velocity = terminal_rise_velocity(
        d, rho_p, rho_f, cd
    )

    drag = drag_force(
        velocity,
        rho_f,
        cd,
        sphere_projected_area(d)
    )

    net_force = net_submerged_force(
        d, rho_p, rho_f
    )

    assert drag == pytest.approx(net_force)


def test_neutral_rise_velocity():
    assert terminal_rise_velocity(
        0.02, 1000, 1000, 0.5
    ) == 0


def test_sinking_particle_rejected():
    with pytest.raises(ValueError):
        terminal_rise_velocity(
            0.02, 1100, 1000, 0.5
        )


def test_invalid_floating_equilibrium():
    with pytest.raises(ValueError):
        equilibrium_submerged_fraction(1100, 1000)


def test_invalid_diameter():
    with pytest.raises(ValueError):
        sphere_volume(0)


def test_invalid_drag_coefficient():
    with pytest.raises(ValueError):
        drag_force(1, 1000, 0, 0.01)
