"""Unified Plotly visualization theme and formatting helpers."""
from datetime import date
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dashboard.styles.tokens import (
    BORDER,
    CARD_SURFACE,
    FONT_FAMILY,
    PALETTE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def apply_enterprise_theme(
    fig: go.Figure,
    *,
    title: str | None = None,
    x_title: str | None = None,
    y_title: str | None = None,
    height: int = 380,
    hovermode: str = "x unified",
    show_legend: bool = True,
) -> go.Figure:
    """Apply consistent clean Plotly styling across all 12 pages."""
    layout_updates: dict = {
        "template": "plotly_white",
        "font": {"family": FONT_FAMILY, "size": 12, "color": TEXT_PRIMARY},
        "colorway": PALETTE,
        "paper_bgcolor": CARD_SURFACE,
        "plot_bgcolor": CARD_SURFACE,
        "margin": {"l": 18, "r": 18, "t": 48 if title else 24, "b": 36},
        "height": height,
        "hovermode": hovermode,
        "showlegend": show_legend,
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1.0,
            "title_text": "",
            "font": {"size": 11, "color": TEXT_SECONDARY},
        },
        "hoverlabel": {
            "bgcolor": "#0F172A",
            "font_size": 12,
            "font_family": FONT_FAMILY,
            "font_color": "#F8FAFC",
        },
    }
    if title:
        layout_updates["title"] = {
            "text": title,
            "x": 0.0,
            "xanchor": "left",
            "font": {"size": 15, "color": TEXT_PRIMARY},
        }
    fig.update_layout(**layout_updates)
    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER,
        tickfont={"color": TEXT_SECONDARY, "size": 11},
        title_font={"color": TEXT_SECONDARY, "size": 12},
    )
    fig.update_yaxes(
        gridcolor=BORDER,
        gridwidth=1,
        zerolinecolor=BORDER,
        tickfont={"color": TEXT_SECONDARY, "size": 11},
        title_font={"color": TEXT_SECONDARY, "size": 12},
    )
    if x_title is not None:
        fig.update_xaxes(title_text=x_title)
    if y_title is not None:
        fig.update_yaxes(title_text=y_title)

    if fig.data and fig.data[0].x is not None and len(fig.data[0].x):
        first_x = fig.data[0].x[0]
        if isinstance(first_x, (date, pd.Timestamp, np.datetime64)):
            fig.update_xaxes(tickformat="%d/%m/%Y")
    return fig


def prepare_scatter_labels(
    frame: pd.DataFrame,
    x_col: str,
    y_col: str,
    label_col: str,
    *,
    x_tol: float = 0.015,
    y_tol: float = 0.04,
) -> pd.DataFrame:
    """Group exact-overlap points and cycle textposition across close neighbors to avoid overlapping text."""
    if frame.empty:
        return frame.assign(_label=[], _textpos=[])
    df = frame.copy().reset_index(drop=True)
    x_vals = pd.to_numeric(df[x_col], errors="coerce").to_numpy(dtype=float)
    y_vals = pd.to_numeric(df[y_col], errors="coerce").to_numpy(dtype=float)
    x_span = max(float(np.nanmax(x_vals) - np.nanmin(x_vals)), 1e-9)
    y_span = max(float(np.nanmax(y_vals) - np.nanmin(y_vals)), 1e-9)

    df["_rx"] = np.round(x_vals / x_span, 3)
    df["_ry"] = np.round(y_vals / y_span, 3)
    # Merge identical rounded coordinates into one readable label e.g. "EXP06 / EXP07"
    grouped_rows = []
    for (_, _), grp in df.groupby(["_rx", "_ry"], sort=False):
        row = grp.iloc[0].to_dict()
        labels = [str(v) for v in grp[label_col].tolist()]
        row["_label"] = " / ".join(dict.fromkeys(labels))
        grouped_rows.append(row)
    out = pd.DataFrame(grouped_rows).sort_values([x_col, y_col]).reset_index(drop=True)

    positions = ["top center", "bottom center", "middle right", "middle left", "top right", "bottom left"]
    assigned: list[str] = []
    ox = out[x_col].to_numpy(dtype=float)
    oy = out[y_col].to_numpy(dtype=float)
    for i in range(len(out)):
        pos_idx = 0
        for j in range(i):
            if abs(ox[i] - ox[j]) / x_span <= x_tol and abs(oy[i] - oy[j]) / y_span <= y_tol:
                pos_idx = (assigned[j] == positions[pos_idx]) * (pos_idx + 1) or ((pos_idx + 1) % len(positions))
        # Cycle away from any nearby already-placed neighbor's textposition
        used_near = {
            assigned[j]
            for j in range(i)
            if abs(ox[i] - ox[j]) / x_span <= x_tol * 2.2 and abs(oy[i] - oy[j]) / y_span <= y_tol * 2.2
        }
        chosen = next((p for p in positions if p not in used_near), positions[i % len(positions)])
        assigned.append(chosen)
    out["_textpos"] = assigned
    return out.drop(columns=["_rx", "_ry"])
