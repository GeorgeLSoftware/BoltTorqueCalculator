"""Test for validation in models.py"""

import pytest

from boltcalc.core.models import (
    Bolt,
    FrictionInputs,
    JointInput,
    Material,
    Range,
    Result,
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


def test_user_thread_friction_defaults_to_none():
    """Leaving user_thread_friction blank should give None."""
    bolt = _make_bolt()
    joint = JointInput(
        bolt=bolt,
        torque_nm=50.0,
        nut_factor=Range(low=0.15, high=0.25),
    )

    assert joint.user_thread_friction is None


def test_user_thread_friction_is_stored():
    """Check that user_thread_friction fills correctly."""
    bolt = _make_bolt()
    joint = JointInput(
        bolt=bolt,
        torque_nm=50.0,
        nut_factor=Range(low=0.15, high=0.25),
        user_thread_friction=0.12,
    )

    assert joint.user_thread_friction == 0.12


def test_user_thread_friction_zero_rejected():
    """Check that user_thread_friction set to 0 rejects correctly."""
    bolt = _make_bolt()

    with pytest.raises(ValueError, match="user_thread_friction"):
        JointInput(
            bolt=bolt,
            torque_nm=50.0,
            nut_factor=Range(low=0.15, high=0.25),
            user_thread_friction=0.0,
        )


def test_user_thread_friction_negative_rejected():
    """Check that user_thread_friction set to negative value rejects correctly"""
    bolt = _make_bolt()

    with pytest.raises(ValueError, match="user_thread_friction"):
        JointInput(
            bolt=bolt,
            torque_nm=50.0,
            nut_factor=Range(low=0.15, high=0.25),
            user_thread_friction=-0.1,
        )


def test_user_thread_friction_with_friction_inputs_rejected():
    """Check giving user_thread_friction with Custom K from FrictionInputs
    raises a ValueError, because μ_th would be given twice.
    """
    bolt = _make_bolt()

    with pytest.raises(ValueError, match="user_thread_friction"):
        JointInput(
            bolt=bolt,
            torque_nm=50.0,
            nut_factor=FrictionInputs(
                thread_friction=Range(low=0.1, high=0.2),
                bearing_friction=Range(low=0.15, high=0.2),
                bearing_diameter_m=13e-3,
            ),
            user_thread_friction=0.15,
        )


def test_result_stores_tensile_utilisation():
    """Check tensile_utilisation is stored properly on Result."""
    result = Result(
        k=Range(low=0.15, high=0.25),
        preload_n=Range(low=20000.0, high=33333.0),
        tensile_stress_pa=Range(low=450e6, high=500e6),
        tensile_utilisation=Range(low=0.6, high=0.9),
    )

    assert result.tensile_utilisation == Range(low=0.6, high=0.9)


def test_result_von_mises_utilisation_defaults_to_none():
    """Check that von_mises_utilisation defaults to None on Result"""
    result = Result(
        k=Range(low=0.15, high=0.25),
        preload_n=Range(low=20000.0, high=33333.0),
        tensile_stress_pa=Range(low=345e6, high=450e6),
        tensile_utilisation=Range(low=0.6, high=0.9),
    )

    assert result.von_mises_utilisation is None


def test_friction_inputs_store_ranges():
    """Check FrictionInputs stores ranges for thread and bearing friction"""
    friction = FrictionInputs(
        thread_friction=Range(low=0.10, high=0.16),
        bearing_friction=Range(low=0.12, high=0.18),
        bearing_diameter_m=13e-3,
    )

    assert friction.thread_friction == Range(low=0.10, high=0.16)
    assert friction.bearing_friction == Range(low=0.12, high=0.18)


def test_friction_inputs_zero_thread_friction_rejected():
    """Check FrictionInputs rejects a thread friction range that starts at zero"""
    zero_range = Range(low=0.0, high=0.15)

    with pytest.raises(ValueError, match="thread_friction"):
        FrictionInputs(
            thread_friction=zero_range,
            bearing_friction=Range(low=0.10, high=0.20),
            bearing_diameter_m=13e-3,
        )


def test_friction_inputs_zero_bearing_friction_rejected():
    """Check FrictionInputs rejects a bearing friction range that starts at zero"""
    zero_range = Range(low=0.0, high=0.15)

    with pytest.raises(ValueError, match="bearing_friction"):
        FrictionInputs(
            thread_friction=Range(low=0.10, high=0.20),
            bearing_friction=zero_range,
            bearing_diameter_m=13e-3,
        )