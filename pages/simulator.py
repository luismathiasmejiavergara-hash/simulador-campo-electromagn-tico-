"""Essential electromagnetic loss simulator screen."""

from __future__ import annotations

import streamlit as st

from modules.calculations import (
    SimulationInput,
    build_summary_table,
    create_sensitivity_dataset,
    simulate_losses,
)
from modules.exporters import (
    dataframe_to_csv_bytes,
    technical_pdf_report_bytes,
    timestamped_filename,
)
from modules.graphics import loss_curve_chart
from modules.materials import get_material, get_material_names
from modules.ui import alert_box, metric_card, render_header, section_title
from modules.validations import (
    efficiency_status,
    has_blocking_errors,
    operating_alerts,
    recommendations,
    risk_level,
    validate_simulation_input,
)


def _input_controls() -> SimulationInput:
    """Render the reduced input form."""

    section_title("Parametros")
    c1, c2 = st.columns(2)
    with c1:
        voltage_v = st.number_input("Voltaje (V)", min_value=0.01, value=480.0, step=10.0)
        current_a = st.number_input("Corriente (A)", min_value=0.0, value=120.0, step=5.0)
        material = st.selectbox("Material", get_material_names(), index=0)
        system_type = st.radio(
            "Sistema",
            ["DC", "AC monofasico", "AC trifasico"],
            index=2,
            horizontal=True,
        )
    with c2:
        length_m = st.number_input("Longitud (m)", min_value=0.01, value=35.0, step=1.0)
        area_mm2 = st.number_input("Area transversal (mm2)", min_value=0.01, value=50.0, step=1.0)
        frequency_hz = st.number_input("Frecuencia (Hz)", min_value=0.0, value=60.0, step=5.0)
        temperature_c = st.slider("Temperatura (C)", -20.0, 180.0, 42.0, 1.0)

    with st.expander("Ajustes opcionales", expanded=False):
        a1, a2, a3 = st.columns(3)
        with a1:
            resistance_ohm = st.number_input(
                "Resistencia serie (Ohm)",
                min_value=0.0,
                value=0.015,
                step=0.001,
                format="%.6f",
            )
        with a2:
            power_factor = st.slider("Factor de potencia", 0.10, 1.00, 0.93, 0.01)
        with a3:
            magnetic_field_t = st.slider("Campo magnetico (T)", 0.0, 3.0, 0.18, 0.01)

    return SimulationInput(
        voltage_v=voltage_v,
        current_a=current_a,
        resistance_ohm=resistance_ohm,
        frequency_hz=frequency_hz,
        length_m=length_m,
        area_mm2=area_mm2,
        material=material,
        temperature_c=temperature_c,
        power_w=0.0,
        magnetic_field_t=magnetic_field_t,
        system_type=system_type,
        power_factor=power_factor,
        operating_hours=8.0,
        duty_cycle=0.85,
    )


def render() -> None:
    """Render the simplified simulator."""

    render_header(
        "Simulador de Perdidas EM",
        "Estimacion rapida de perdidas, eficiencia, caida de tension y riesgo termico.",
        "Listo",
    )

    input_col, result_col = st.columns([0.36, 0.64], gap="large")

    with input_col:
        with st.container(border=True):
            params = _input_controls()

    validation_messages = validate_simulation_input(params)
    if has_blocking_errors(validation_messages):
        with result_col:
            section_title("Validacion")
            for message in validation_messages:
                alert_box(message.level, message.title, message.detail)
        st.stop()

    material = get_material(params.material)
    results = simulate_losses(params, material)
    sensitivity_df = create_sensitivity_dataset(params, material, points=36)
    summary_df = build_summary_table(results)
    loss_fig = loss_curve_chart(sensitivity_df)
    loss_fig.update_layout(height=350)

    eff_status = efficiency_status(results["efficiency_pct"])
    risk = risk_level(results)

    with result_col:
        section_title("Resultados")
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            metric_card("Perdidas", results["total_loss_w"], "W", "Total")
        with k2:
            metric_card("Eficiencia", results["efficiency_pct"], "%", eff_status["label"])
        with k3:
            metric_card("Caida V", results["voltage_drop_pct"], "%", f"{results['voltage_drop_v']:.2f} V")
        with k4:
            metric_card("Riesgo", risk["label"], "", "Operacion", decimals=0)

        st.plotly_chart(loss_fig, width="stretch")

        with st.container(border=True):
            section_title("Diagnostico")
            alerts = operating_alerts(results)
            if alerts:
                for alert in alerts[:2]:
                    alert_box(alert.level, alert.title, alert.detail)
            else:
                alert_box("info", "Operacion estable", "No hay alertas criticas con los parametros actuales.")

            for item in recommendations(results)[:2]:
                st.markdown(f"- {item}")

    with st.expander("Ver resumen tecnico", expanded=False):
        st.dataframe(summary_df, width="stretch", hide_index=True, height=280)

    with st.expander("Exportar", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                "Descargar CSV",
                data=dataframe_to_csv_bytes(summary_df),
                file_name=timestamped_filename("resumen_perdidas", "csv"),
                mime="text/csv",
                width="stretch",
            )
        with c2:
            try:
                pdf_bytes = technical_pdf_report_bytes(summary_df, results, recommendations(results))
                st.download_button(
                    "Descargar PDF",
                    data=pdf_bytes,
                    file_name=timestamped_filename("reporte_perdidas", "pdf"),
                    mime="application/pdf",
                    width="stretch",
                )
            except RuntimeError as exc:
                st.warning(str(exc))
