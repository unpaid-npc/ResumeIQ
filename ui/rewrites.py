"""Two-column before/after bullet rewrites and detailed evaluation findings."""

from html import escape

import streamlit as st

from backend.schemas import BulletRewrite, Finding, ResumeEvaluation

FAITHFULNESS_NOTE = (
    "Each rewrite was checked by our code: the original line must appear in "
    "your resume, and the improved line may not add numbers your resume does "
    "not contain. Other invented claims are NOT checked automatically, so "
    "read every rewrite and only use what is true for you."
)

NO_REWRITES_NOTE = (
    "No bullet rewrites were kept for this analysis. The AI may not have "
    "produced any, or they were removed because they did not pass the "
    "faithfulness checks."
)


def _clean(text: str | None) -> str:
    """Collapse all whitespace into single spaces. None becomes ''."""
    return " ".join(str(text or "").split())


def rewrites_html(rewrites: list[BulletRewrite]) -> str:
    """One card with 2-column before/after panels per rewrite. All text escaped."""
    items = []
    total = len(rewrites)
    for pos, rw in enumerate(rewrites, start=1):
        note = _clean(rw.note)
        note_html = (
            f'<div class="riq-rw-note">Why: {escape(note)}</div>' if note else ""
        )
        items.append(
            '<div class="riq-hs-card riq-rewrite-item">'
            f'<div class="riq-hs-kicker">{pos:02d} / {total:02d}</div>'
            '<div class="riq-rewrite-grid">'
            '<div class="riq-rewrite-before">'
            '<div class="riq-rw-tag">BEFORE</div>'
            f'<div class="riq-rw-text">{escape(_clean(rw.original))}</div>'
            "</div>"
            '<div class="riq-rw-arrow" aria-hidden="true">&darr;</div>'
            '<div class="riq-rewrite-after">'
            '<div class="riq-rw-tag riq-rw-tag-after">AFTER</div>'
            f'<div class="riq-rw-text">{escape(_clean(rw.improved))}</div>'
            "</div>"
            "</div>"
            f"{note_html}"
            "</div>"
        )
    return (
        '<div class="riq-card riq-reveal">'
        '<div class="riq-hs-head"><h3>Bullet rewrites</h3>'
        '<div class="riq-hs-ctrl">'
        '<button type="button" class="riq-hs-btn" data-dir="-1" aria-label="Previous">&larr;</button>'
        '<button type="button" class="riq-hs-btn" data-dir="1" aria-label="Next">&rarr;</button>'
        "</div></div>"
        f"<p style='margin-bottom:1.25rem'>{escape(FAITHFULNESS_NOTE)}</p>"
        f'<div class="riq-hscroll riq-rw-track">{"".join(items)}</div></div>'
    )


def findings_html(title: str, findings: list[Finding]) -> str:
    """Card listing findings (area, observation, evidence, suggestion)."""
    if not findings:
        return ""
    rows = []
    for f in findings:
        suggestion = _clean(f.suggestion)
        suggestion_html = (
            f"<br><span>Suggestion: {escape(suggestion)}</span>" if suggestion else ""
        )
        evidence = _clean(f.evidence)
        evidence_html = (
            f"<br><span style='color:var(--riq-muted)'>Evidence: {escape(evidence)}</span>"
            if evidence
            else ""
        )
        rows.append(
            f"<li><b>{escape(_clean(f.area))}</b>: {escape(_clean(f.observation))}"
            f"{evidence_html}{suggestion_html}</li>"
        )
    return f'<div class="riq-card"><h3>{escape(title)}</h3><ul>{"".join(rows)}</ul></div>'


def render_rewrites(rewrites: list[BulletRewrite]) -> None:
    """Draw the rewrites, or a clear message when there are none."""
    if not rewrites:
        st.info(NO_REWRITES_NOTE)
        return
    st.markdown(rewrites_html(rewrites), unsafe_allow_html=True)


def render_findings(evaluation: ResumeEvaluation | None) -> None:
    """Draw the detailed findings. Draws nothing when there is no evaluation."""
    if evaluation is None:
        return
    for title, findings in (
        ("Strengths in detail", evaluation.strengths),
        ("Areas to improve in detail", evaluation.improvements),
    ):
        html = findings_html(title, findings)
        if html:
            st.markdown(html, unsafe_allow_html=True)
