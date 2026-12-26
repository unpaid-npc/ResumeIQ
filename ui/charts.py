"""Score helpers and light-editorial Plotly figures for quality scores.

No Streamlit code here, so everything can be tested on its own.
"""

import plotly.graph_objects as go

from backend.schemas import QualityScores
from ui.styles import COLORS, FONT_STACK

# Schema field name -> label shown to the user, in display order.
SCORE_LABELS = {
    "clarity": "Clarity",
    "readability": "Readability",
    "organization": "Organization",
    "writing_quality": "Writing quality",
    "project_descriptions": "Project descriptions",
    "achievement_language": "Achievement language",
    "quantification": "Quantification",
    "completeness": "Completeness",
}

MAX_SCORE = 10

# Shared Plotly config: no toolbar, no scroll zoom, so clicks never zoom.
CHART_CONFIG = {"displayModeBar": False, "scrollZoom": False}
# Editorial petrol/mineral palette — no red/yellow/green traffic-light bars.
LEVEL_COLORS = {
    "high": COLORS["petrol"],       # #0b252a Deep Petrol
    "mid": COLORS["ticker_mark"],   # #406e7a Ticker Blue
    "low": "#b7aba8",               # Muted warm mineral stone
}
LEVEL_BADGE = {"high": "success", "mid": "info", "low": "warning"}


def score_items(scores: QualityScores) -> list[tuple[str, int]]:
    """Return (label, value) pairs in display order."""
    return [(label, int(getattr(scores, field))) for field, label in SCORE_LABELS.items()]


def average_score(scores: QualityScores) -> float:
    """Average of the eight scores, rounded to one decimal."""
    values = [value for _, value in score_items(scores)]
    return round(sum(values) / len(values), 1)


def score_level(value: float) -> str:
    """'high' for 7 and above, 'mid' for 5 to 6.9, otherwise 'low'."""
    if value >= 7:
        return "high"
    if value >= 5:
        return "mid"
    return "low"


def _wrap_label(label: str) -> str:
    """Put a line break after the first word of a long label (for the radar)."""
    if len(label) > 12 and " " in label:
        return label.replace(" ", "<br>", 1)
    return label


def _apply_dark_layout(fig: go.Figure, height: int) -> go.Figure:
    """Apply the light-editorial transparent layout to a Plotly figure.

    Function name is preserved for backward compatibility with existing imports
    and callers (`skills.py`, `jobmatch.py`).
    """
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": COLORS["ink"], "family": FONT_STACK, "size": 13},
        margin={"l": 10, "r": 30, "t": 28, "b": 16},
        height=height,
        showlegend=False,
        dragmode=False,
        hovermode="closest",
        bargap=0.34,
        transition={"duration": 400, "easing": "cubic-in-out"},
        hoverlabel={
            "bgcolor": COLORS["petrol"],
            "bordercolor": COLORS["ticker_mark"],
            "font": {"color": "#ffffff", "family": FONT_STACK, "size": 13},
            "align": "left",
        },
    )

    return fig


_apply_editorial_layout = _apply_dark_layout


def build_bar_figure(scores: QualityScores) -> go.Figure:
    """Horizontal bars, one per score, styled in Deep Petrol and mineral tones."""
    items = score_items(scores)
    labels = [label for label, _ in items]
    values = [value for _, value in items]
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            text=values,
            textposition="outside",
            textfont={"color": COLORS["ink"], "family": FONT_STACK, "size": 13},
            marker_color=[LEVEL_COLORS[score_level(v)] for v in values],
            hovertemplate="%{y}: %{x}/10<extra></extra>",
        )
    )
    fig.update_xaxes(
        range=[0, MAX_SCORE + 1.2],
        gridcolor=COLORS["stone"],
        zeroline=False,
        tickfont={"color": COLORS["muted"], "size": 12},
    )
    fig.update_yaxes(
        autorange="reversed",
        tickfont={"color": COLORS["ink"], "size": 13},
    )
    return _apply_dark_layout(fig, height=360)


def build_radar_figure(scores: QualityScores) -> go.Figure:
    """Radar (spider) chart of the eight scores in Deep Petrol."""
    items = score_items(scores)
    labels = [_wrap_label(label) for label, _ in items]
    values = [value for _, value in items]
    # Repeat the first point so the shape closes.
    fig = go.Figure(
        go.Scatterpolar(
            r=values + values[:1],
            theta=labels + labels[:1],
            fill="toself",
            line={"color": COLORS["petrol"], "width": 2.2},
            fillcolor="rgba(11,37,42,0.14)",
            hovertemplate="%{theta}: %{r}/10<extra></extra>",
        )
    )
    fig.update_layout(
        polar={
            "bgcolor": "rgba(0,0,0,0)",
            "radialaxis": {
                "range": [0, MAX_SCORE],
                "gridcolor": COLORS["stone"],
                "linecolor": COLORS["stone"],
                "tickfont": {"color": COLORS["muted"], "size": 11},
            },
            "angularaxis": {
                "gridcolor": COLORS["stone"],
                "linecolor": COLORS["stone"],
                "tickfont": {"color": COLORS["ink"], "size": 12},
            },
        }
    )
    _apply_dark_layout(fig, height=380)
    # Wider side margins so long labels are never clipped.
    fig.update_layout(margin={"l": 95, "r": 95, "t": 35, "b": 35})
    return fig
