"""The two ResumeIQ pages: Overview and Analyze Resume."""

import os
from html import escape

import streamlit as st
from dotenv import load_dotenv

from backend.schemas import FinalReport
from ui.charts import average_score
from ui.components import (
    badge_html,
    card_html,
    closing_footer_html,
    eyebrow_html,
    petrol_ticker_html,
    render_steps,
    workflow_preview_html,
)
from ui.export import render_downloads
from ui.jobmatch import render_job_match
from ui.results import render_scores
from ui.rewrites import render_findings, render_rewrites
from ui.runner import STEP_KEYS, STEP_LABELS, InputError, analyze_upload
from ui.skills import render_skills
from ui.validation import describe_error, validate_job_description

REQUIRED_SETTINGS = ("LLM_PROVIDER", "LLM_API_KEY", "LLM_MODEL")

# Preserved agent summary tuple (name, description, optional?).
AGENTS = (
    ("Resume Parser", "Turns the raw resume text into structured data.", False),
    (
        "Skills Analyst",
        "Finds the skills you list and looks for evidence of them in your experience.",
        False,
    ),
    (
        "Resume Evaluator",
        "Scores the resume quality and identifies strengths and weaknesses.",
        False,
    ),
    (
        "Job Matcher",
        "Compares the resume with a job description. Runs only when you provide one.",
        True,
    ),
    (
        "Feedback Writer",
        "Writes the summary, recommendations and bullet rewrites. It writes words "
        "only: skills, scores and job match are copied by our code, not by the AI.",
        False,
    ),
)

# 4-stage sequential CrewAI workflow showcased in the Warm Cream product stage.
_WORKFLOW_STAGES = (
    {
        "tab_label": "Resume Parser",
        "tab_sub": "Raw PDF or DOCX into typed schema",
        "role_tag": "Stage 1 · Extraction",
        "name": "Resume Parser",
        "description": (
            "Reads the temporary uploaded document and extracts candidate info, "
            "education, work experience, projects, certifications, and listed skills "
            "into strict Pydantic structures."
        ),
        "fields": [
            "candidate",
            "education",
            "experience",
            "projects",
            "certifications",
            "technical_skills",
            "tools",
        ],
        "guardrail": (
            "Guardrail: Temporary file is deleted immediately after parsing. "
            "Optional fields default to empty so nothing is fabricated."
        ),
    },
    {
        "tab_label": "Skills Analyst",
        "tab_sub": "Separates demonstrated vs. listed skills",
        "role_tag": "Stage 2 · Evidence check",
        "name": "Skills Analyst",
        "description": (
            "Categorizes every identified skill across technical, analytics, "
            "communication, leadership, and domain areas, marking whether each "
            "is backed by real project or job evidence."
        ),
        "fields": [
            "skill",
            "category",
            "status (demonstrated / mentioned_only)",
            "evidence",
        ],
        "guardrail": (
            "Guardrail: SkillsAnalysis is validated by Pydantic before the next "
            "stage begins and copied directly into the final report by Python."
        ),
    },
    {
        "tab_label": "Evaluator & Matcher",
        "tab_sub": "8 quality scores plus optional JD match",
        "role_tag": "Stage 3 · Assessment",
        "name": "Resume Evaluator & Job Matcher",
        "description": (
            "Scores eight quality dimensions from 0 to 10 with concrete findings. "
            "When you paste a job description, the optional Job Matcher checks each "
            "requirement as supported, partial, or no evidence."
        ),
        "fields": [
            "scores (0-10 × 8)",
            "strengths (Finding)",
            "improvements (Finding)",
            "matches (optional)",
            "skills_to_develop",
        ],
        "guardrail": (
            "Guardrail: Protected characteristics are excluded from scoring. "
            "Scores and match statuses are never rewritten by the final agent."
        ),
    },
    {
        "tab_label": "Feedback Writer",
        "tab_sub": "Summary, rewrites, and faithfulness filter",
        "role_tag": "Stage 4 · Synthesis",
        "name": "Feedback Writer",
        "description": (
            "Drafts the executive summary, strengths, weaknesses, recommendations, "
            "next steps, and before/after bullet rewrites. Code merges validated "
            "skills, scores, and job match into the FinalReport."
        ),
        "fields": [
            "executive_summary",
            "strengths",
            "weaknesses",
            "recommendations",
            "bullet_rewrites",
            "next_steps",
        ],
        "guardrail": (
            "Guardrail: Faithfulness filter verifies the original bullet exists "
            "in the resume and rejects rewrites that invent new numbers."
        ),
    },
)

# Real ResumeIQ guarantees only — shown in the Deep Petrol 3-row outcome marquee.
_GUARANTEE_ROWS = [
    [
        "Temp file deleted immediately",
        "Pydantic validation per stage",
        "Code copies skills and scores",
        "No invented numbers in rewrites",
        "PDF & DOCX up to 5 MB",
    ],
    [
        "Job description optional",
        "Protected traits excluded",
        "Original bullets verified verbatim",
        "Retry once on malformed JSON",
        "Zero server-side persistence",
    ],
    [
        "Escaped HTML rendering",
        "Markdown & JSON report export",
        "Demonstrated vs. listed skills",
        "8-dimension quality scoring",
        "Session-only report state",
    ],
]

_PRIVACY_FOOTER_NOTE = (
    "Uploaded resumes are written to an isolated temporary folder as resume.pdf "
    "or resume.docx, parsed, and deleted immediately. Reports stay in your "
    "browser session only and disappear on reload."
)


def _clean(text: str) -> str:
    """Collapse all whitespace (including blank lines) into single spaces."""
    return " ".join(str(text).split())


def _navigate(page: str) -> None:
    """Switch the active top-nav view and rerun."""
    st.session_state["active_page"] = page
    st.rerun()


def _list_card_html(title: str, items: list[str]) -> str:
    """Build a card containing a bullet list. Every item is escaped."""
    if items:
        rows = "".join(f"<li>{escape(_clean(item))}</li>" for item in items)
        body = f"<ul>{rows}</ul>"
    else:
        body = "<p>Nothing to show.</p>"
    return f'<div class="riq-card"><h3>{escape(title)}</h3>{body}</div>'


def _clean_items_html(items: list[str], empty_text: str = "Nothing to show.") -> str:
    """Build a border-divided list without an outer card wrapper."""
    if not items:
        return f'<p style="color:var(--riq-muted);margin:0">{escape(empty_text)}</p>'
    rows = "".join(f"<li>{escape(_clean(item))}</li>" for item in items)
    return f'<ul class="riq-clean-list">{rows}</ul>'


def _snapshot_mosaic_html(report: FinalReport | None, configured: bool) -> str:
    """Build the Overview session-status + readiness mosaic on the Results Wash."""
    if configured:
        llm_tile = (
            '<div class="riq-tile riq-tile-white riq-tile-span2">'
            '<div><div class="riq-tile-title">AI model status</div>'
            "<p style='color:var(--riq-muted);margin:0'>LLM_PROVIDER, LLM_API_KEY, "
            "and LLM_MODEL are present in your local .env file. This check never "
            "reveals values or sends API requests.</p></div>"
            f'<div style="margin-top:16px">{badge_html("Settings found", "success")}</div>'
            "</div>"
        )
    else:
        llm_tile = (
            '<div class="riq-tile riq-tile-white riq-tile-span2">'
            '<div><div class="riq-tile-title">AI model status</div>'
            "<p style='color:var(--riq-muted);margin:0'>One or more required settings "
            "are missing from your .env file (LLM_PROVIDER, LLM_API_KEY, LLM_MODEL)."
            "</p></div>"
            f'<div style="margin-top:16px">{badge_html("Not configured", "error")}</div>'
            "</div>"
        )

    if report is not None:
        avg = (
            f"{average_score(report.evaluation.scores)}/10"
            if report.evaluation is not None
            else "—"
        )
        jm_badge = (
            badge_html("Job match included", "info")
            if report.job_match is not None
            else badge_html("No job description used", "warning")
        )
        return (
            '<div class="riq-results-wash">'
            '<div class="riq-results-head">'
            "<h2>Latest session snapshot</h2>"
            f"{jm_badge}"
            "</div>"
            '<div class="riq-mosaic">'
            '<div class="riq-tile riq-tile-blue">'
            f'<div class="riq-metric-lg">{escape(avg)}</div>'
            '<div class="riq-tile-label">Composite quality score</div></div>'
            '<div class="riq-tile riq-tile-teal">'
            f'<div class="riq-metric-lg">{len(report.skills.skills)}</div>'
            '<div class="riq-tile-label">Skills extracted</div></div>'
            f"{llm_tile}"
            '<div class="riq-tile riq-tile-sand">'
            f'<div class="riq-metric-lg">{len(report.strengths)}</div>'
            '<div class="riq-tile-label">Strengths noted</div></div>'
            '<div class="riq-tile riq-tile-lavender">'
            f'<div class="riq-metric-lg">{len(report.weaknesses)}</div>'
            '<div class="riq-tile-label">Weaknesses flagged</div></div>'
            '<div class="riq-tile riq-tile-white riq-tile-span2">'
            '<div><div class="riq-tile-title">Executive summary excerpt</div>'
            f'<p style="color:var(--riq-muted);margin:0">{escape(_clean(report.executive_summary))}</p>'
            "</div></div>"
            "</div></div>"
        )

    return (
        '<div class="riq-results-wash">'
        '<div class="riq-results-head">'
        "<h2>Session &amp; readiness</h2>"
        f'{badge_html("No report in session", "warning")}'
        "</div>"
        '<div class="riq-mosaic">'
        '<div class="riq-tile riq-tile-blue">'
        '<div class="riq-metric-lg">05</div>'
        '<div class="riq-tile-label">Validated CrewAI agents</div></div>'
        '<div class="riq-tile riq-tile-sand">'
        '<div class="riq-metric-lg">08</div>'
        '<div class="riq-tile-label">Quality dimensions scored</div></div>'
        f"{llm_tile}"
        "</div></div>"
    )


def _llm_is_configured() -> bool:
    """True when all three LLM settings have a value. Never reveals the values."""
    load_dotenv()
    return all(os.getenv(name, "").strip() for name in REQUIRED_SETTINGS)


def _error_text(exc: Exception) -> tuple[str, str]:
    """Friendly (title, detail) for any error, including rejected input."""
    if isinstance(exc, InputError):
        return "Please check your input", str(exc)
    return describe_error(exc)


# ------------------------------------------------------------------ Overview
def render_dashboard() -> None:
    """Render the editorial Overview page."""
    report = st.session_state.get("report")

    # 1. Hero Stage (Terrain backdrop + left-aligned weight-500 display + dual pills)
    with st.container(key="riq_hero_stage"):
        st.markdown(
            '<div class="riq-hero-layer riq-hero-mist"></div>'
            '<div class="riq-hero-layer riq-hero-ridge"></div>'
            '<div class="riq-hero-copy">'
            '<h1 class="riq-hero-display">Honest Review,<br>Human Clarity.</h1>'
            '<p class="riq-hero-support">'
            "Upload a PDF or DOCX resume, optionally attach a job description, and "
            "receive structured, evidence-backed feedback without fabricated claims."
            "</p></div>",
            unsafe_allow_html=True,
        )
        with st.container(horizontal=True, gap="small", key="hero_actions"):
            if st.button("Analyze Resume", key="hero_cta_primary"):
                _navigate("Analyze Resume")
            secondary_label = (
                "View latest report" if report is not None else "Inspect workflow"
            )
            if st.button(secondary_label, key="hero_cta_secondary"):
                if report is not None:
                    _navigate("Analyze Resume")
                else:
                    st.session_state["active_agent_tab"] = 0
                    st.rerun()

        st.markdown(
            '<div class="riq-hero-rail">'
            '<span class="riq-rail-item"><span class="riq-rail-dot"></span>PDF &amp; DOCX parsing</span>'
            '<span class="riq-rail-item"><span class="riq-rail-dot"></span>Deterministic Python guardrails</span>'
            '<span class="riq-rail-item"><span class="riq-rail-dot"></span>Pydantic-validated stages</span>'
            '<span class="riq-rail-item"><span class="riq-rail-dot"></span>Markdown &amp; JSON exports</span>'
            "</div>",
            unsafe_allow_html=True,
        )

    # 2. Deep Petrol Chapter (#0b252a) + 3-row CSS marquee of outcome chips
    st.markdown(
        petrol_ticker_html(
            "Built-in guardrails",
            "Feedback grounded in what your resume actually says.",
            "Every stage passes strict Pydantic validation. Scores, skills, and job "
            "matches are copied into the report by Python—never rewritten by the model.",
            _GUARANTEE_ROWS,
        ),
        unsafe_allow_html=True,
    )

    # 3. Inset Warm Cream Product Stage (#f5ece5) with 4-column top-ruled Workflow Tabs
    active_tab = int(st.session_state.get("active_agent_tab", 0))
    if active_tab not in range(len(_WORKFLOW_STAGES)):
        active_tab = 0
    current = _WORKFLOW_STAGES[active_tab]

    with st.container(key="riq_cream_stage"):
        st.markdown(
            '<div class="riq-stage-head">'
            f"{eyebrow_html('Workflow')}"
            "<h2>Four validated stages, one honest report.</h2>"
            "<p>Select a stage below to inspect its exact responsibilities, output "
            "schema fields, and built-in code guardrails.</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            workflow_preview_html(
                active_tab,
                current["name"],
                current["role_tag"],
                current["description"],
                current["fields"],
                current["guardrail"],
            ),
            unsafe_allow_html=True,
        )
        tab_cols = st.columns(4, gap="medium")
        for idx, stage in enumerate(_WORKFLOW_STAGES):
            is_active = idx == active_tab
            btn_key = f"wf_tab_active_{idx}" if is_active else f"wf_tab_idle_{idx}"
            sub_cls = "riq-wf-tab-sub" if is_active else "riq-wf-tab-sub riq-wf-tab-sub-dim"
            with tab_cols[idx]:
                if st.button(stage["tab_label"], key=btn_key, width="stretch"):
                    st.session_state["active_agent_tab"] = idx
                    st.rerun()
                st.markdown(
                    f'<p class="{sub_cls}">{escape(stage["tab_sub"])}</p>',
                    unsafe_allow_html=True,
                )

    # 4. Session & Readiness Proof Mosaic on Results Wash
    st.markdown(
        _snapshot_mosaic_html(report, _llm_is_configured()),
        unsafe_allow_html=True,
    )

    # 5. Scenic Closing Card & Translucent Stone Footer
    with st.container(key="riq_closing_card"):
        col_copy, col_action = st.columns([3, 1], vertical_alignment="center")
        with col_copy:
            st.markdown(
                '<h2 class="riq-closing-title">Ready to test your resume?</h2>'
                '<p class="riq-closing-sub">'
                "Upload a PDF or DOCX file in the Analyze Resume workspace. Add a "
                "job description when you want requirement-by-requirement coverage."
                "</p>",
                unsafe_allow_html=True,
            )
        with col_action:
            with st.container(horizontal=True, horizontal_alignment="right"):
                if st.button("Analyze Resume", key="closing_cta_btn"):
                    _navigate("Analyze Resume")

    st.markdown(closing_footer_html(_PRIVACY_FOOTER_NOTE), unsafe_allow_html=True)


# ---------------------------------------------------------- Analyze Resume
def _run_analysis(uploaded, job_text: str, steps_slot) -> None:
    """Run the analysis, redrawing the progress stepper as each step changes."""
    state = {key: "pending" for key in STEP_KEYS}

    def draw() -> None:
        render_steps([(STEP_LABELS[k], state[k]) for k in STEP_KEYS], steps_slot)

    def on_step(key: str, new_state: str) -> None:
        state[key] = new_state
        draw()

    st.session_state.pop("report", None)
    draw()
    try:
        report = analyze_upload(uploaded.getvalue(), uploaded.name, job_text, on_step)
    except Exception as exc:  # shown to the user in friendly form
        title, detail = _error_text(exc)
        st.error(f"{title}: {detail}")
        return
    st.session_state["report"] = report


def _results_mosaic_html(report: FinalReport) -> str:
    """Build the asymmetric proof/score mosaic on the #f8f9f7 -> #d7cecc wash."""
    if report.evaluation is not None:
        score_text = f"{average_score(report.evaluation.scores)}"
        score_denom = '<span class="riq-metric-denom">/10</span>'
    else:
        score_text = "—"
        score_denom = ""

    total_skills = len(report.skills.skills)
    demonstrated = sum(1 for s in report.skills.skills if s.status == "demonstrated")
    skills_ratio = f"{demonstrated}/{total_skills}" if total_skills else "0/0"

    jm_badge = (
        badge_html("Job match included", "info")
        if report.job_match is not None
        else badge_html("No job description used", "warning")
    )

    return (
        '<div class="riq-results-wash">'
        '<div class="riq-results-head">'
        f"<div>{eyebrow_html('Results')}<h2>Analysis report</h2></div>"
        f"{jm_badge}"
        "</div>"
        '<div class="riq-mosaic">'
        # Row 1: blue score tile + teal skills ratio tile + double-width white executive summary
        '<div class="riq-tile riq-tile-blue">'
        f'<div class="riq-metric-lg">{score_text}{score_denom}</div>'
        '<div class="riq-tile-label">Overall score (8 dimensions)</div></div>'
        '<div class="riq-tile riq-tile-teal">'
        f'<div class="riq-metric-lg">{escape(skills_ratio)}</div>'
        '<div class="riq-tile-label">Skills backed by evidence</div></div>'
        '<div class="riq-tile riq-tile-white riq-tile-span2">'
        '<div><div class="riq-tile-title">Executive summary</div>'
        f'<p class="riq-tile-quote">{escape(_clean(report.executive_summary))}</p>'
        "</div></div>"
        # Row 2 (alternating): double-width strengths + sand recs count + lavender gaps count
        '<div class="riq-tile riq-tile-stack riq-tile-white riq-tile-span2">'
        '<div class="riq-tile-title">Key strengths</div>'
        f"{_clean_items_html(report.strengths, 'No strengths listed.')}</div>"
        '<div class="riq-tile riq-tile-sand">'
        f'<div class="riq-metric-lg">{len(report.recommendations)}</div>'
        '<div class="riq-tile-label">Actionable recommendations</div></div>'
        '<div class="riq-tile riq-tile-lavender">'
        f'<div class="riq-metric-lg">{len(report.weaknesses)}</div>'
        '<div class="riq-tile-label">Gaps to address</div></div>'
        # Row 3: double-width weaknesses + double-width recommendations & next steps
        '<div class="riq-tile riq-tile-stack riq-tile-white riq-tile-span2">'
        '<div class="riq-tile-title">Weaknesses &amp; gaps</div>'
        f"{_clean_items_html(report.weaknesses, 'No weaknesses listed.')}</div>"
        '<div class="riq-tile riq-tile-stack riq-tile-white riq-tile-span2">'
        '<div class="riq-tile-title">Recommendations &amp; next steps</div>'
        f"{_clean_items_html(report.recommendations + report.next_steps, 'No recommendations listed.')}</div>"
        "</div></div>"
    )


def _render_report(report: FinalReport) -> None:
    """Render the full editorial report from a FinalReport instance."""
    st.markdown(_results_mosaic_html(report), unsafe_allow_html=True)
    render_scores(report.evaluation)
    render_skills(report.skills)
    render_job_match(report.job_match)
    render_rewrites(report.bullet_rewrites)
    render_findings(report.evaluation)
    render_downloads(report)
    st.caption(
        "Results exist only in this browser session. "
        "Scores and wording can vary slightly between runs."
    )


def render_analyze() -> None:
    """Render the Analyze Resume workspace (floating upload panel + results)."""
    with st.container(key="riq_analyze_stage"):
        st.markdown(
            '<div class="riq-analyze-head">'
            f"{eyebrow_html('Workspace')}"
            "<h1>Analyze Resume</h1>"
            "<p>Upload a PDF or DOCX resume. A job description is optional.</p>"
            "</div>",
            unsafe_allow_html=True,
        )

        with st.container(key="riq_upload_panel"):
            col_upload, col_jd = st.columns([1, 1.2], gap="large")
            with col_upload:
                st.markdown(
                    '<div class="riq-panel-label">Resume file (PDF or DOCX, max 5 MB)</div>',
                    unsafe_allow_html=True,
                )
                uploaded = st.file_uploader(
                    "Resume (PDF or DOCX, max 5 MB)",
                    type=["pdf", "docx"],
                    label_visibility="collapsed",
                )
                st.markdown(
                    '<div class="riq-privacy-box">'
                    "<b>Privacy note:</b> Uploaded files are read from a temporary "
                    "folder and deleted immediately. Free-tier Gemini may use inputs "
                    "to improve its models—use your own or a synthetic resume only."
                    "</div>",
                    unsafe_allow_html=True,
                )
            with col_jd:
                st.markdown(
                    '<div class="riq-panel-label">Job description (optional)</div>',
                    unsafe_allow_html=True,
                )
                job_text = st.text_area(
                    "Job description (optional)",
                    height=180,
                    placeholder="Paste the full job description here, or leave this empty.",
                    label_visibility="collapsed",
                )
                jd_problem = validate_job_description(job_text)
                if jd_problem:
                    st.warning(jd_problem)
                with st.container(horizontal=True, horizontal_alignment="right"):
                    run = st.button(
                        "Run analysis",
                        disabled=uploaded is None or jd_problem is not None,
                        key="run_analysis_btn",
                    )

        steps_slot = st.empty()
        if run and uploaded is not None:
            _run_analysis(uploaded, job_text, steps_slot)
        elif st.session_state.get("report") is None:
            render_steps([(STEP_LABELS[k], "pending") for k in STEP_KEYS], steps_slot)

    report = st.session_state.get("report")
    if report is not None:
        _render_report(report)


# Preserved page dispatch map.
PAGES = {
    "Overview": render_dashboard,
    "Analyze Resume": render_analyze,
}
