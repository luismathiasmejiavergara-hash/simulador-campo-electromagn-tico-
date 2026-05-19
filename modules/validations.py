"""Validation, diagnostics, and engineering recommendations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from modules.calculations import SimulationInput


@dataclass(frozen=True)
class ValidationMessage:
    level: str
    title: str
    detail: str


def validate_simulation_input(params: SimulationInput) -> List[ValidationMessage]:
    """Validate user inputs before executing the model."""

    messages: List[ValidationMessage] = []
    if params.voltage_v <= 0:
        messages.append(ValidationMessage("error", "Voltaje invalido", "El voltaje debe ser mayor que cero."))
    if params.current_a < 0:
        messages.append(ValidationMessage("error", "Corriente invalida", "La corriente no puede ser negativa."))
    if params.resistance_ohm < 0:
        messages.append(ValidationMessage("error", "Resistencia invalida", "La resistencia no puede ser negativa."))
    if params.frequency_hz < 0:
        messages.append(ValidationMessage("error", "Frecuencia invalida", "La frecuencia no puede ser negativa."))
    if params.length_m <= 0:
        messages.append(ValidationMessage("error", "Longitud invalida", "La longitud del conductor debe ser mayor que cero."))
    if params.area_mm2 <= 0:
        messages.append(ValidationMessage("error", "Area invalida", "El area transversal debe ser mayor que cero."))
    if not 0 < params.power_factor <= 1:
        messages.append(ValidationMessage("error", "Factor de potencia invalido", "El factor de potencia debe estar entre 0 y 1."))
    if params.temperature_c < -50 or params.temperature_c > 250:
        messages.append(ValidationMessage("warning", "Temperatura extrema", "Revise si la temperatura esta dentro del rango fisico esperado."))
    if params.magnetic_field_t > 2.5:
        messages.append(ValidationMessage("warning", "Campo magnetico alto", "Campos superiores a 2.5 T requieren validar saturacion y geometria real."))
    if params.power_w > 0 and params.power_w < params.voltage_v * params.current_a * 0.2:
        messages.append(ValidationMessage("warning", "Potencia atipica", "La potencia ingresada parece baja respecto a V*I; revise unidades y factor de potencia."))
    return messages


def has_blocking_errors(messages: List[ValidationMessage]) -> bool:
    """Return True when validation messages include blocking errors."""

    return any(message.level == "error" for message in messages)


def efficiency_status(efficiency_pct: float) -> Dict[str, str]:
    """Classify electrical efficiency."""

    if efficiency_pct >= 96:
        return {"label": "Excelente", "color": "#24d18f", "severity": "ok"}
    if efficiency_pct >= 90:
        return {"label": "Adecuada", "color": "#f5c542", "severity": "warning"}
    if efficiency_pct >= 80:
        return {"label": "Comprometida", "color": "#ff8f3d", "severity": "warning"}
    return {"label": "Critica", "color": "#ff4d6d", "severity": "critical"}


def risk_level(results: Dict[str, float]) -> Dict[str, str]:
    """Compute an industrial-style operating risk level."""

    density_ratio = results["current_density_a_mm2"] / max(results["max_current_density_a_mm2"], 1e-9)
    temp = results["projected_temperature_c"]
    drop = results["voltage_drop_pct"]
    loss = results["loss_ratio_pct"]

    if density_ratio > 1.2 or temp > 120 or drop > 8 or loss > 20:
        return {"label": "Alto", "color": "#ff4d6d", "severity": "critical"}
    if density_ratio > 0.9 or temp > 90 or drop > 5 or loss > 10:
        return {"label": "Medio", "color": "#ffb84d", "severity": "warning"}
    return {"label": "Bajo", "color": "#24d18f", "severity": "ok"}


def operating_alerts(results: Dict[str, float]) -> List[ValidationMessage]:
    """Generate automatic engineering alerts from simulation results."""

    alerts: List[ValidationMessage] = []
    density_ratio = results["current_density_a_mm2"] / max(results["max_current_density_a_mm2"], 1e-9)
    if density_ratio > 1:
        alerts.append(
            ValidationMessage(
                "error",
                "Densidad de corriente excedida",
                "La densidad supera el limite recomendado del material; incremente area o reduzca corriente.",
            )
        )
    elif density_ratio > 0.85:
        alerts.append(
            ValidationMessage(
                "warning",
                "Densidad cercana al limite",
                "El conductor opera cerca de su capacidad recomendada.",
            )
        )

    if results["voltage_drop_pct"] > 5:
        alerts.append(
            ValidationMessage(
                "warning",
                "Caida de tension elevada",
                "La caida supera el 5%; revise calibre, longitud y topologia.",
            )
        )
    if results["projected_temperature_c"] > 100:
        alerts.append(
            ValidationMessage(
                "error",
                "Riesgo termico",
                "La temperatura proyectada puede comprometer aislamiento o vida util.",
            )
        )
    if results["skin_factor"] > 1.15:
        alerts.append(
            ValidationMessage(
                "info",
                "Skin effect relevante",
                "La resistencia AC aumenta de forma apreciable; considere conductor trenzado, Litz o mayor seccion.",
            )
        )
    if results["magnetic_loss_w"] > results["joule_loss_w"] * 0.25:
        alerts.append(
            ValidationMessage(
                "info",
                "Perdidas magneticas significativas",
                "El campo/frecuencia/material elevan las perdidas magneticas; revise material y geometria.",
            )
        )
    return alerts


def recommendations(results: Dict[str, float]) -> List[str]:
    """Return practical engineering recommendations."""

    recs: List[str] = []
    if results["current_density_a_mm2"] > results["max_current_density_a_mm2"] * 0.85:
        recs.append("Aumentar el area transversal o usar conductores en paralelo para reducir densidad de corriente.")
    if results["voltage_drop_pct"] > 3:
        recs.append("Reducir longitud efectiva, incrementar seccion o redistribuir cargas para controlar caida de tension.")
    if results["skin_factor"] > 1.1:
        recs.append("Evaluar conductor Litz, barras laminadas o geometria de baja resistencia AC para alta frecuencia.")
    if results["projected_temperature_c"] > 85:
        recs.append("Mejorar ventilacion/disipacion y verificar clase termica del aislamiento.")
    if results["efficiency_pct"] < 92:
        recs.append("Optimizar material conductor y resistencia serie; las perdidas impactan energia y confiabilidad.")
    if not recs:
        recs.append("Operacion dentro de margenes recomendados; mantener monitoreo termico y electrico periodico.")
    return recs
