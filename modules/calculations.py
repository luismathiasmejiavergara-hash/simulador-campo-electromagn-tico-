"""Engineering calculations for electromagnetic loss simulation.

The formulas implemented here are intentionally explicit and commented. They
are simplified enough for an interactive simulator, but anchored in standard
electrical engineering relationships.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from math import pi, sqrt
from typing import Any, Dict

import numpy as np
import pandas as pd


MU_0 = 4 * pi * 1e-7  # Magnetic permeability of free space (H/m).
REFERENCE_TEMPERATURE_C = 20.0


@dataclass(frozen=True)
class SimulationInput:
    voltage_v: float
    current_a: float
    resistance_ohm: float
    frequency_hz: float
    length_m: float
    area_mm2: float
    material: str
    temperature_c: float
    power_w: float
    magnetic_field_t: float
    system_type: str
    power_factor: float = 0.92
    operating_hours: float = 8.0
    duty_cycle: float = 0.85

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def area_mm2_to_m2(area_mm2: float) -> float:
    """Convert cross-sectional area from mm2 to m2."""

    return area_mm2 * 1e-6


def temperature_corrected_resistivity(
    resistivity_ref_ohm_m: float,
    temp_coeff_per_c: float,
    temperature_c: float,
    reference_temperature_c: float = REFERENCE_TEMPERATURE_C,
) -> float:
    """Return conductor resistivity corrected by temperature.

    Formula:
        rho(T) = rho_ref * [1 + alpha * (T - T_ref)]

    where rho_ref is the resistivity at the reference temperature and alpha is
    the material temperature coefficient.
    """

    return resistivity_ref_ohm_m * (
        1 + temp_coeff_per_c * (temperature_c - reference_temperature_c)
    )


def conductor_resistance_ohm(
    resistivity_ohm_m: float,
    length_m: float,
    area_mm2: float,
) -> float:
    """Calculate DC resistance of a conductor.

    Formula:
        R = rho * L / A

    where rho is resistivity (Ohm*m), L is length (m), and A is area (m2).
    """

    area_m2 = max(area_mm2_to_m2(area_mm2), 1e-12)
    return resistivity_ohm_m * length_m / area_m2


def skin_depth_m(
    resistivity_ohm_m: float,
    frequency_hz: float,
    relative_permeability: float,
) -> float:
    """Calculate electromagnetic skin depth.

    Formula:
        delta = sqrt(2 * rho / (omega * mu))

    where omega = 2*pi*f and mu = mu0*mu_r.
    For DC or very low frequency, the skin depth is treated as infinite.
    """

    if frequency_hz <= 0:
        return float("inf")
    omega = 2 * pi * frequency_hz
    permeability = MU_0 * max(relative_permeability, 1e-9)
    return sqrt(2 * resistivity_ohm_m / (omega * permeability))


def skin_effect_factor(
    area_mm2: float,
    skin_depth: float,
) -> float:
    """Estimate AC resistance increase due to skin effect.

    The conductor is approximated as round with equivalent radius:
        r = sqrt(A / pi)

    For r <= 2*delta the factor remains close to 1. For high frequency where
    current crowds near the surface, AC resistance is approximated by r/(2*delta).
    """

    if not np.isfinite(skin_depth) or skin_depth <= 0:
        return 1.0
    equivalent_radius_m = sqrt(area_mm2_to_m2(area_mm2) / pi)
    return max(1.0, equivalent_radius_m / (2 * skin_depth))


def input_power_w(
    voltage_v: float,
    current_a: float,
    system_type: str,
    power_factor: float,
    explicit_power_w: float,
) -> float:
    """Calculate electrical input power.

    DC:
        P = V * I

    Single-phase AC:
        P = V * I * PF

    Three-phase AC:
        P = sqrt(3) * V_line * I_line * PF

    If a positive explicit power is provided by the user, it is respected as the
    measured/nominal input power.
    """

    if explicit_power_w > 0:
        return explicit_power_w

    normalized = system_type.lower()
    if "trif" in normalized:
        return sqrt(3) * voltage_v * current_a * power_factor
    if "mono" in normalized or "ac" in normalized:
        return voltage_v * current_a * power_factor
    return voltage_v * current_a


def magnetic_losses_w(
    frequency_hz: float,
    magnetic_field_t: float,
    length_m: float,
    area_mm2: float,
    material: Dict[str, Any],
) -> float:
    """Estimate magnetic losses with a Steinmetz-inspired simplified model.

    Hysteresis loss trend:
        P_h ~= k_h * f * B^1.6 * volume

    Eddy-current loss trend:
        P_e ~= k_e * (f * B)^2 * volume

    Conductors such as copper/aluminum have very small coefficients in the
    material database. Ferromagnetic materials use higher coefficients.
    """

    volume_m3 = max(length_m * area_mm2_to_m2(area_mm2), 1e-12)
    b = max(magnetic_field_t, 0.0)
    f = max(frequency_hz, 0.0)
    hysteresis = material["hysteresis_coeff"] * f * (b**1.6) * volume_m3 * 1e6
    eddy = material["eddy_current_coeff"] * ((f * b) ** 2) * volume_m3 * 1e6
    return float(hysteresis + eddy)


def voltage_drop_v(current_a: float, resistance_ohm: float, system_type: str) -> float:
    """Calculate voltage drop.

    Single conductor/DC approximation:
        Delta V = I * R

    Three-phase line approximation:
        Delta V = sqrt(3) * I * R
    """

    if "trif" in system_type.lower():
        return sqrt(3) * current_a * resistance_ohm
    return current_a * resistance_ohm


def current_density_a_mm2(current_a: float, area_mm2: float) -> float:
    """Calculate current density.

    Formula:
        J = I / A
    """

    return current_a / max(area_mm2, 1e-9)


def thermal_rise_c(loss_power_w: float, length_m: float, area_mm2: float) -> float:
    """Estimate temperature rise from dissipated power.

    This is a compact engineering approximation for operating diagnostics. It
    scales power density by conductor geometry and should be calibrated for a
    real enclosure/ventilation model before field use.
    """

    cooling_geometry = max(length_m * sqrt(max(area_mm2, 1e-9)), 1e-6)
    return min(220.0, 0.12 * loss_power_w / cooling_geometry)


def simulate_losses(params: SimulationInput, material: Dict[str, Any]) -> Dict[str, Any]:
    """Run a complete electromagnetic loss simulation."""

    rho_t = temperature_corrected_resistivity(
        material["resistivity_ohm_m"],
        material["temp_coeff_per_c"],
        params.temperature_c,
    )
    conductor_r = conductor_resistance_ohm(rho_t, params.length_m, params.area_mm2)

    # Total modeled resistance combines the user-supplied series/system
    # resistance with the calculated conductor resistance.
    total_dc_r = max(params.resistance_ohm, 0.0) + conductor_r

    delta = skin_depth_m(rho_t, params.frequency_hz, material["relative_permeability"])
    skin_factor = skin_effect_factor(params.area_mm2, delta)
    ac_resistance = total_dc_r * skin_factor

    # Ohm law relationship: V = I * R.
    ohm_voltage_v = params.current_a * ac_resistance
    ohm_current_a = params.voltage_v / max(ac_resistance, 1e-12)

    # Electrical power: P = V * I (with AC power factor/system factor handled).
    p_in = input_power_w(
        params.voltage_v,
        params.current_a,
        params.system_type,
        params.power_factor,
        params.power_w,
    )

    # Joule/resistive loss: P_loss = I^2 * R.
    resistive_loss = (params.current_a**2) * total_dc_r
    skin_loss = (params.current_a**2) * max(ac_resistance - total_dc_r, 0.0)
    joule_effect = resistive_loss + skin_loss

    mag_loss = magnetic_losses_w(
        params.frequency_hz,
        params.magnetic_field_t,
        params.length_m,
        params.area_mm2,
        material,
    )
    total_loss = joule_effect + mag_loss

    p_out = max(p_in - total_loss, 0.0)
    efficiency = 100 * p_out / p_in if p_in > 0 else 0.0
    drop_v = voltage_drop_v(params.current_a, ac_resistance, params.system_type)
    drop_pct = 100 * drop_v / params.voltage_v if params.voltage_v > 0 else 0.0
    j_density = current_density_a_mm2(params.current_a, params.area_mm2)
    temp_rise = thermal_rise_c(total_loss, params.length_m, params.area_mm2)
    projected_temp = params.temperature_c + temp_rise

    operating_energy_kwh = (
        total_loss * params.operating_hours * params.duty_cycle / 1000.0
    )

    return {
        "material": params.material,
        "system_type": params.system_type,
        "rho_temperature_ohm_m": rho_t,
        "conductor_resistance_ohm": conductor_r,
        "total_dc_resistance_ohm": total_dc_r,
        "ac_resistance_ohm": ac_resistance,
        "skin_depth_m": delta,
        "skin_factor": skin_factor,
        "ohm_voltage_v": ohm_voltage_v,
        "ohm_current_a": ohm_current_a,
        "input_power_w": p_in,
        "output_power_w": p_out,
        "resistive_loss_w": resistive_loss,
        "skin_loss_w": skin_loss,
        "joule_loss_w": joule_effect,
        "magnetic_loss_w": mag_loss,
        "total_loss_w": total_loss,
        "efficiency_pct": efficiency,
        "voltage_drop_v": drop_v,
        "voltage_drop_pct": drop_pct,
        "current_density_a_mm2": j_density,
        "temperature_rise_c": temp_rise,
        "projected_temperature_c": projected_temp,
        "energy_loss_kwh": operating_energy_kwh,
        "dissipated_power_w": total_loss,
        "loss_ratio_pct": 100 * total_loss / p_in if p_in > 0 else 0.0,
        "max_current_density_a_mm2": material["max_current_density_a_mm2"],
    }


def build_summary_table(results: Dict[str, Any]) -> pd.DataFrame:
    """Build a compact result table for display/export."""

    rows = [
        ("Potencia de entrada", results["input_power_w"], "W"),
        ("Potencia de salida estimada", results["output_power_w"], "W"),
        ("Perdidas resistivas", results["resistive_loss_w"], "W"),
        ("Perdidas por skin effect", results["skin_loss_w"], "W"),
        ("Perdidas magneticas", results["magnetic_loss_w"], "W"),
        ("Perdidas totales", results["total_loss_w"], "W"),
        ("Eficiencia energetica", results["efficiency_pct"], "%"),
        ("Caida de tension", results["voltage_drop_v"], "V"),
        ("Densidad de corriente", results["current_density_a_mm2"], "A/mm2"),
        ("Temperatura proyectada", results["projected_temperature_c"], "C"),
        ("Energia perdida por jornada", results["energy_loss_kwh"], "kWh"),
    ]
    return pd.DataFrame(rows, columns=["Indicador", "Valor", "Unidad"])


def create_sensitivity_dataset(
    params: SimulationInput,
    material: Dict[str, Any],
    points: int = 48,
) -> pd.DataFrame:
    """Create parametric current/frequency/loss data for analysis charts."""

    currents = np.linspace(max(params.current_a * 0.1, 0.1), params.current_a * 1.6, points)
    frequencies = np.linspace(max(params.frequency_hz * 0.2, 1.0), max(params.frequency_hz * 2.0, 5.0), points)
    base = params.to_dict()
    rows = []
    for current, frequency in zip(currents, frequencies):
        scenario = SimulationInput(**{**base, "current_a": float(current), "frequency_hz": float(frequency)})
        result = simulate_losses(scenario, material)
        rows.append(
            {
                "Corriente (A)": current,
                "Frecuencia (Hz)": frequency,
                "Perdidas (W)": result["total_loss_w"],
                "Eficiencia (%)": result["efficiency_pct"],
                "Temperatura (C)": result["projected_temperature_c"],
                "Densidad (A/mm2)": result["current_density_a_mm2"],
            }
        )
    return pd.DataFrame(rows)


def create_heatmap_dataset(
    params: SimulationInput,
    material: Dict[str, Any],
    current_points: int = 28,
    frequency_points: int = 28,
) -> pd.DataFrame:
    """Create a current-frequency grid for loss heatmaps."""

    currents = np.linspace(max(params.current_a * 0.2, 0.1), max(params.current_a * 1.8, 1.0), current_points)
    frequencies = np.linspace(1.0, max(params.frequency_hz * 2.5, 120.0), frequency_points)
    base = params.to_dict()
    rows = []
    for frequency in frequencies:
        for current in currents:
            scenario = SimulationInput(**{**base, "current_a": float(current), "frequency_hz": float(frequency)})
            result = simulate_losses(scenario, material)
            rows.append(
                {
                    "Corriente (A)": current,
                    "Frecuencia (Hz)": frequency,
                    "Perdidas (W)": result["total_loss_w"],
                    "Riesgo termico": result["projected_temperature_c"],
                }
            )
    return pd.DataFrame(rows)
