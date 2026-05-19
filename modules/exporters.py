"""Export utilities for reports and summary tables."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Dict, Iterable, List

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPORT_DIR = PROJECT_ROOT / "exports"


def ensure_export_dir() -> Path:
    """Ensure the export directory exists."""

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    return EXPORT_DIR


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a DataFrame to CSV bytes."""

    return df.to_csv(index=False).encode("utf-8")


def technical_pdf_report_bytes(
    summary_df: pd.DataFrame,
    results: Dict[str, float],
    recommendations: Iterable[str],
    title: str = "Reporte tecnico de perdidas electromagneticas",
) -> bytes:
    """Generate a professional PDF report.

    The function intentionally avoids external services and returns bytes ready
    for Streamlit download buttons.
    """

    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import cm
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    except Exception as exc:  # pragma: no cover - optional dependency path.
        raise RuntimeError("La exportacion PDF requiere reportlab instalado.") from exc

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.4 * cm,
        leftMargin=1.4 * cm,
        topMargin=1.2 * cm,
        bottomMargin=1.2 * cm,
    )
    styles = getSampleStyleSheet()
    story: List[object] = []
    story.append(Paragraph(title, styles["Title"]))
    story.append(Paragraph(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
    story.append(Spacer(1, 0.35 * cm))

    kpi_data = [
        ["Indicador", "Valor"],
        ["Material", str(results.get("material", "-"))],
        ["Sistema", str(results.get("system_type", "-"))],
        ["Perdidas totales (W)", f"{results['total_loss_w']:.3f}"],
        ["Eficiencia (%)", f"{results['efficiency_pct']:.2f}"],
        ["Caida de tension (%)", f"{results['voltage_drop_pct']:.2f}"],
        ["Temperatura proyectada (C)", f"{results['projected_temperature_c']:.2f}"],
    ]
    kpi_table = Table(kpi_data, hAlign="LEFT", colWidths=[7 * cm, 7 * cm])
    kpi_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#122033")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#94a3b8")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f7")]),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(kpi_table)
    story.append(Spacer(1, 0.45 * cm))

    story.append(Paragraph("Resumen numerico", styles["Heading2"]))
    table_data = [summary_df.columns.tolist()] + summary_df.round(4).astype(str).values.tolist()
    summary_table = Table(table_data, hAlign="LEFT", colWidths=[7 * cm, 4 * cm, 3 * cm])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172554")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 0.45 * cm))

    story.append(Paragraph("Recomendaciones tecnicas", styles["Heading2"]))
    for item in recommendations:
        story.append(Paragraph(f"- {item}", styles["Normal"]))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def timestamped_filename(prefix: str, extension: str) -> str:
    """Return a safe timestamped filename."""

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{stamp}.{extension.lstrip('.')}"
