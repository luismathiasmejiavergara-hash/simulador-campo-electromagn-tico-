"""Material database helpers.

The simulator keeps physical material properties in a CSV file so engineers can
extend the database without touching the calculation code.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Dict, List

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MATERIALS_PATH = PROJECT_ROOT / "data" / "materials_database.csv"


@lru_cache(maxsize=1)
def load_materials_database() -> pd.DataFrame:
    """Load the conductor/material database from disk with normalized columns."""

    df = pd.read_csv(MATERIALS_PATH)
    numeric_columns = [
        "resistivity_ohm_m",
        "conductivity_s_m",
        "temp_coeff_per_c",
        "relative_permeability",
        "density_kg_m3",
        "thermal_conductivity_w_mk",
        "hysteresis_coeff",
        "eddy_current_coeff",
        "max_current_density_a_mm2",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    return df


def get_material_names() -> List[str]:
    """Return available material names."""

    return load_materials_database()["material"].tolist()


def get_material(material_name: str) -> Dict[str, float | str]:
    """Return a material record as a dictionary.

    Raises:
        ValueError: If the material is not present in the database.
    """

    df = load_materials_database()
    match = df.loc[df["material"].str.lower() == material_name.lower()]
    if match.empty:
        available = ", ".join(df["material"].tolist())
        raise ValueError(f"Material no encontrado: {material_name}. Disponibles: {available}")
    return match.iloc[0].to_dict()

