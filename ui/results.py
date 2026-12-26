"""Quality score mosaic and light-editorial radar/bar charts."""

from html import escape

import streamlit as st

from backend.schemas import QualityScores, ResumeEvaluation
from ui.charts import (
    LEVEL_BADGE,
    average_score,
    build_bar_figure,
    build_radar_figure,
    score_items,
    score_level,
)
from ui.components import badge_html

_TILE_TONES = (
    "teal",
    "sand",
    "lavender",
    "blue",
    "white",
    "teal",
    "sand",
    "lavender",
)


def scores_html(scores: QualityScores) -> str:
    """Build the asymmetric pastel score mosaic with an oversized lead metric."""
    average = average_score(scores)
    badge = badge_html(f"Average {average}/10", LEVEL_BADGE[score_level(average)])
    tiles = []
    for idx, (label, value) in enumerate(score_items(scores)):
        tone = _TILE_TONES[idx % len(_TILE_TONES)]
        tiles.append(
            f'<div class="riq-score-tile riq-reveal riq-stat-{tone}" style="--riq-delay:{(idx + 1) * 60}ms">'
            f"<b>{value}</b><span>{escape(label)}</span></div>"
        )
    lead_tile = (
        '<div class="riq-score-lead">'
        '<div class="riq-tile-label">Composite quality score</div>'
        f'<div class="riq-score-lead-num">{average}<span class="riq-metric-denom">/10</span></div>'
        f"<div>{badge}</div>"
        "</div>"
    )
    return (
        '<div class="riq-card"><h3>Quality scores</h3>'
        "<p>Scores from 0 to 10, estimated by the AI. They can vary slightly "
        "between runs, so treat them as structured guidance rather than a verdict.</p>"
        f'<div class="riq-scores-mosaic">{lead_tile}{"".join(tiles)}</div></div>'
    )


def render_scores(evaluation: ResumeEvaluation | None) -> None:
    """Draw the score mosaic and both editorial Plotly charts."""
    if evaluation is None:
        st.info("Quality scores are not available for this analysis.")
        return
    scores = evaluation.scores
    st.markdown(scores_html(scores), unsafe_allow_html=True)
    left, right = st.columns(2, gap="medium")
    chart_config = {"displayModeBar": False, "scrollZoom": False}
    with left:
        with st.container(key="riq_chart_left"):
            st.markdown(
                '<div class="riq-chart-caption">Balance across eight dimensions</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                build_radar_figure(scores), width="stretch", config=chart_config
            )
    with right:
        with st.container(key="riq_chart_right"):
            st.markdown(
                '<div class="riq-chart-caption">Dimension scores out of 10</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(
                build_bar_figure(scores), width="stretch", config=chart_config
            )
