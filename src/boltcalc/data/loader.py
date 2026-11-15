"""Reads the TOML data files and returns dataclasses

This is the only place that knows about file formats
and unit conversions (e.g. mm to m; MPa to Pa, mm^2 to m^2)
"""

import tomllib
from importlib.resources import files

from boltcalc.core.models import Thread

# Define constants for unit conversion
MM_TO_M = 1e-3
MPA_TO_PA = 1e6
MM2_TO_M2 = 1e-6


def load_threads() -> dict[str, Thread]:
    """Return a dict with designation as key and Thread as value
    
    e.g. key = 'M10' and value = Thread object with data
    for M10 bolts such as pitch. Converts mm to m and mm^2 to m^2.
    """
    thread_file = files("boltcalc.data") / "threads.toml"
    with thread_file.open("rb") as file:
        data = tomllib.load(file)

    threads = {}
    for designation, row in data["threads"].items():
        threads[designation] = Thread(
            designation=designation,
            nominal_diameter_m=row["nominal_diameter_mm"] * MM_TO_M,
            pitch_m=row["pitch_mm"] * MM_TO_M,
            pitch_diameter_m=row["pitch_diameter_mm"] * MM_TO_M,
            stress_area_m2=row["stress_area_mm2"] * MM2_TO_M2,
        )

    return threads

