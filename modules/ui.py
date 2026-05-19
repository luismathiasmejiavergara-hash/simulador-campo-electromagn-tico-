"""Small Streamlit UI helpers used across pages."""

from __future__ import annotations

from html import escape
import streamlit as st


def format_number(value: float, decimals: int = 2) -> str:
    """Format numbers for compact engineering cards."""

    try:
        return f"{value:,.{decimals}f}"
    except Exception:
        return str(value)


def render_header(title: str, subtitle: str, status: str = "Sistema listo") -> None:
    """Render the main page header."""

    st.markdown(
        f"""
        <div class="app-header">
            <div class="title-block">
                <h1>{escape(title)}</h1>
                <p>{escape(subtitle)}</p>
            </div>
            <div class="status-pill">ONLINE - {escape(status)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(
    label: str,
    value: str | float,
    unit: str = "",
    caption: str = "",
    decimals: int = 2,
) -> None:
    """Render a KPI metric card."""

    display_value = format_number(value, decimals) if isinstance(value, (float, int)) else str(value)
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{escape(label)}</div>
            <div>
                <span class="metric-value">{escape(display_value)}</span>
                <span class="metric-unit">{escape(unit)}</span>
            </div>
            <div class="metric-caption">{escape(caption)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str) -> None:
    """Render a compact section title."""

    st.markdown(f'<div class="section-title">{escape(title)}</div>', unsafe_allow_html=True)


def alert_box(level: str, title: str, detail: str) -> None:
    """Render a custom alert message."""

    class_name = {
        "error": "alert-error",
        "warning": "alert-warning",
        "info": "alert-info",
    }.get(level, "alert-info")
    st.markdown(
        f"""
        <div class="alert-box {class_name}">
            <strong>{escape(title)}</strong><br />
            <span>{escape(detail)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def panel_start() -> None:
    """Open a visual panel container."""

    st.markdown('<div class="panel">', unsafe_allow_html=True)


def panel_end() -> None:
    """Close a visual panel container."""

    st.markdown("</div>", unsafe_allow_html=True)

