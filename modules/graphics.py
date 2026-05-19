"""Plotly visualizations for the essential simulator interface."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go


PAPER_BG = "rgba(0,0,0,0)"
PLOT_BG = "rgba(0,0,0,0)"
GRID_COLOR = "rgba(148, 163, 184, 0.16)"
TEXT_COLOR = "#d8e3f0"
CYAN = "#2dd4ff"
GREEN = "#24d18f"


def engineering_layout(fig: go.Figure, title: str | None = None, height: int = 360) -> go.Figure:
    """Apply a consistent dark engineering style to a Plotly figure."""

    fig.update_layout(
        title={"text": title, "x": 0.02, "xanchor": "left"} if title else None,
        height=height,
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        font={"family": "Inter, Segoe UI, sans-serif", "color": TEXT_COLOR, "size": 12},
        margin={"l": 20, "r": 20, "t": 48 if title else 22, "b": 36},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "bgcolor": "rgba(15,23,42,0.2)",
        },
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, linecolor=GRID_COLOR)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR, linecolor=GRID_COLOR)
    return fig


def loss_curve_chart(sensitivity_df: pd.DataFrame) -> go.Figure:
    """Plot total losses and efficiency against current."""

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=sensitivity_df["Corriente (A)"],
            y=sensitivity_df["Perdidas (W)"],
            mode="lines",
            name="Perdidas",
            line={"color": CYAN, "width": 3},
            fill="tozeroy",
            fillcolor="rgba(45,212,255,0.12)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sensitivity_df["Corriente (A)"],
            y=sensitivity_df["Eficiencia (%)"],
            mode="lines",
            name="Eficiencia",
            yaxis="y2",
            line={"color": GREEN, "width": 3, "dash": "dot"},
        )
    )
    fig.update_layout(
        xaxis={"title": "Corriente (A)"},
        yaxis={"title": "Perdidas (W)"},
        yaxis2={
            "title": "Eficiencia (%)",
            "overlaying": "y",
            "side": "right",
            "range": [max(0, sensitivity_df["Eficiencia (%)"].min() - 5), 100],
            "gridcolor": "rgba(0,0,0,0)",
        },
    )
    return engineering_layout(fig, "Perdidas vs corriente", 360)
