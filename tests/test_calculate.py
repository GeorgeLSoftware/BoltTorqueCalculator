"""Test for validation in calculate.py"""

import pytest

from boltcalc.core.calculate import (
    calculate_joint
)
from boltcalc.core.models import (
    Bolt,
    JointInput,
    Material,
    Range,
    Thread,
)


def _make_bolt():
    """Helper function to build an M10 8.8 bolt
    for use in the tests.
    """
    thread = Thread(
        designation="M10",
        nominal_diameter_m=10e-3,
        pitch_m=1.5e-3,
        pitch_diameter_m=9.026e-3,
        stress_area_m2=58e-6,
    )

    material = Material(
        name="8.8",
        family="carbon steel",
        proof_strength_pa=580e6,
        proof_basis="ISO 898-1 proof stress",
        tensile_strength_pa=800e6,
        source="ISO 898-1",
    )

    return Bolt(thread=thread, material=material)


def test_dropdown_k_without_thread_friction():
    """Check that a dropdown k with no μ_th gives tesnsile results,
    no results for von mises values and a warning"""
    bolt = _make_bolt()
    joint = JointInput(
        bolt=bolt,
        torque_nm=50.0,
        nut_factor=Range(low=0.15, high=0.25),
    )

    result = calculate_joint(joint)

    # Hand calculation: For an M10 8.8 bolt, T = 50 Nm, d = 0.010 m,
    # As = 58e-6 m^2, proof strength = 580e6 Pa,
    # K = 0.25 (high k = low preload)
    #   F = 50 / (0.25 * 0.010) = 20000 N
    #   σ = 20000 / 58e-6 = 344827586.2 Pa = 344.83 MPa
    #   Utilisation = 344827586.2 / 580e6 = 0.59453
    # K = 0.15 (low k = high preload)
    #   F = 50 / (0.15 * 0.010) = 33333.33 N
    #   σ = 33333.33 / 58e-6 = 574712586.2 Pa = 574.71 MPa
    #   Utilisation = 574712586.2 / 580e6 = 0.99088

    # k should pass straight through
    assert result.k == Range(low=0.15, high=0.25)

    # check preload values
    assert result.preload_n.low == pytest.approx(20000.0, rel=1e-3)
    assert result.preload_n.high == pytest.approx(33333.33, rel=1e-3)

    # check tensile stress values
    assert result.tensile_stress_pa.low == pytest.approx(344827586.2, rel=1e-3)
    assert result.tensile_stress_pa.high == pytest.approx(574712586.2, rel=1e-3)

    # check tensile utilisation values
    assert result.tensile_utilisation.low == pytest.approx(0.59453, rel=1e-3)
    assert result.tensile_utilisation.high == pytest.approx(0.99088, rel=1e-3)

    # no μ_th, so check non-calculated values are none
    assert result.torsional_shear_pa is None
    assert result.von_mises_pa is None
    assert result.von_mises_utilisation is None

    # check an explanation of missing values is returned
    assert result.warnings
    assert isinstance(result.warnings, tuple)


