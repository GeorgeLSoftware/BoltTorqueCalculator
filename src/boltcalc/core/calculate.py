"""Top level calculator: takes JointInput and returns a Result

this is the only function from core that the GUI calls. It selects inputs,
calls pure equations used in formulae.py once for each limit of the K range
and assembles it into a Results. No equations exist in this module.
"""

from boltcalc.core.formulae import (
    calculate_proof_load_utilisation,
    calculate_preload,
    calculate_tensile_stress,
)
from boltcalc.core.models import (
    Bolt,
    FrictionInputs,
    JointInput,
    Range,
    Result,
)

NO_THREAD_FRICTION_WARNING = (
    "Torsional shear and von Mises stress were not calculated because no "
    "thread friction (μ_th) was given. Use a Custom K, or enter your own μ_th. "
    "You are responsible for μ_th matching your own conditions."
)


def calculate_joint(joint: JointInput) -> Result:
    """Calculate preload, stresses and utilisations for a joint.
    
    Takes a JointInput containing a Bolt object, torque and nut factor
    and calculates preload in N, tensile stress in Pa and utilisation
    (unitless).
    Note a high k value gives a low preload and subsequent tensile stress
    and utilisation and vice versa."""
    thread = joint.bolt.thread
    material = joint.bolt.material

    if isinstance(joint.nut_factor, FrictionInputs):
        raise NotImplementedError("Custom K not supported yet")

    k = joint.nut_factor
    warnings = []

    # Preload: high K gives LOW preload
    preload_low = calculate_preload(
        joint.torque_nm, k.high, thread.nominal_diameter_m
    )
    preload_high = calculate_preload(
        joint.torque_nm, k.low, thread.nominal_diameter_m
    )

    # Tensile stress at each end of K range
    tensile_stress_low = calculate_tensile_stress(preload_low, thread.stress_area_m2)
    tensile_stress_high = calculate_tensile_stress(preload_high, thread.stress_area_m2)

    # Tensile utilisation at each end of K range
    utilisation_low = calculate_proof_load_utilisation(
        tensile_stress_low, material.proof_strength_pa
    )
    utilisation_high = calculate_proof_load_utilisation(
        tensile_stress_high, material.proof_strength_pa
    )

    # No μ_th given, so torsion / Von Mises can't be calculated
    if joint.user_thread_friction is None:
        warnings.append(NO_THREAD_FRICTION_WARNING)

    return Result(
        k=k,
        preload_n=Range(low=preload_low, high=preload_high),
        tensile_stress_pa=Range(low=tensile_stress_low, high=tensile_stress_high),
        tensile_utilisation=Range(low=utilisation_low, high=utilisation_high),
        warnings=tuple(warnings),
    )