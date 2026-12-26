"""Reusable editorial UI pieces for ResumeIQ.

Every function that takes text escapes it first, so resume content or model
output can never inject HTML into the page. Blank lines are avoided inside HTML
strings so Streamlit's Markdown parser never breaks out of the HTML block.
"""

from html import escape

import streamlit as st

# Allowed badge kinds. Anything else falls back to "info".
BADGE_KINDS = ("success", "warning", "error", "info")

# Progress step states and the compact indicator shown inside each dot.
STEP_ICONS = {
    "pending": "1",
    "active": "•",
    "done": "✓",
    "failed": "!",
}


def badge_html(text: str, kind: str = "info") -> str:
    """Return the HTML for a small flat pastel status pill."""
    if kind not in BADGE_KINDS:
        kind = "info"
    return f'<span class="riq-badge riq-badge-{kind}">{escape(text)}</span>'


def eyebrow_html(text: str, dark: bool = False) -> str:
    """Return the HTML for a sentence-case stone section tag."""
    cls = "riq-eyebrow riq-eyebrow-dark" if dark else "riq-eyebrow"
    return f'<div class="{cls}">{escape(text)}</div>'


def hero_html(title: str, subtitle: str) -> str:
    """Return the HTML for an editorial page banner."""
    return (
        '<div class="riq-hero">'
        f"<h1>{escape(title)}</h1>"
        f"<p>{escape(subtitle)}</p>"
        "</div>"
    )


def card_html(title: str, body: str, badge: str = "") -> str:
    """Return the HTML for a card. `badge` is already-built badge HTML or ''."""
    return (
        '<div class="riq-card">'
        f"<h3>{escape(title)}</h3>"
        f"<p>{escape(body)}</p>"
        f"{badge}"
        "</div>"
    )


def steps_html(steps: list[tuple[str, str]]) -> str:
    """Return HTML for the warm-stone and deep-petrol horizontal progress bar.

    `steps` is a list of (label, state) pairs, where state is one of
    "pending", "active", "done" or "failed".
    """
    rows = []
    for index, (label, state) in enumerate(steps, start=1):
        if state not in STEP_ICONS:
            state = "pending"
        dot_content = str(index) if state == "pending" else STEP_ICONS[state]
        rows.append(
            f'<div class="riq-step riq-step-{state}">'
            f'<span class="riq-step-dot">{dot_content}</span>'
            f"<span>{escape(label)}</span></div>"
        )
    return '<div class="riq-steps-bar">' + "".join(rows) + "</div>"


def petrol_ticker_html(
    eyebrow: str,
    heading: str,
    support: str,
    rows: list[list[str]],
) -> str:
    """Build the Deep Petrol (#0b252a) chapter with a 3-row outcome marquee."""
    row_blocks = []
    for row_idx, items in enumerate(rows):
        chips = "".join(
            f'<span class="riq-chip"><span class="riq-chip-sq"></span>{escape(item)}</span>'
            for item in items
        )
        # Duplicate items inside the track so the -50% marquee loops seamlessly.
        row_blocks.append(
            f'<div class="riq-ticker-row riq-ticker-row-{row_idx}">'
            f'<div class="riq-ticker-track">{chips}{chips}</div>'
            "</div>"
        )
    return (
        '<section class="riq-petrol">'
        '<div class="riq-petrol-head">'
        f"{eyebrow_html(eyebrow, dark=True)}"
        f"<h2>{escape(heading)}</h2>"
        f"<p>{escape(support)}</p>"
        "</div>"
        f'<div class="riq-ticker-wrap">{"".join(row_blocks)}</div>'
        "</section>"
    )


def workflow_preview_html(
    step_index: int,
    name: str,
    role_tag: str,
    description: str,
    output_fields: list[str],
    guardrail: str,
) -> str:
    """Build the floating white product artifact card inside the cream stage."""
    fields_html = "".join(
        f'<span class="riq-wf-field">{escape(field)}</span>'
        for field in output_fields
    )
    return (
        '<div class="riq-wf-artifact">'
        "<div>"
        f'<div class="riq-wf-step-index">0{step_index + 1} · {escape(role_tag)}</div>'
        f"<h3>{escape(name)}</h3>"
        f"<p>{escape(description)}</p>"
        f'<div class="riq-wf-guardrail">{escape(guardrail)}</div>'
        "</div>"
        '<div class="riq-wf-schema">'
        '<div class="riq-wf-schema-title">Validated output fields</div>'
        f'<div class="riq-wf-fields">{fields_html}</div>'
        "</div>"
        "</div>"
    )


def closing_footer_html(privacy_note: str) -> str:
    """Build the terrain-backed translucent stone utility panels footer."""
    return (
        '<div class="riq-footer-scene">'
        '<div class="riq-footer-grid">'
        '<div class="riq-footer-panel">'
        '<div class="riq-footer-panel-title">ResumeIQ</div>'
        "<p>Editorial multi-agent resume review built on validated CrewAI pipelines "
        "and deterministic Python guardrails.</p>"
        "</div>"
        '<div class="riq-footer-panel">'
        '<div class="riq-footer-panel-title">Privacy &amp; session storage</div>'
        f"<p>{escape(privacy_note)}</p>"
        "</div>"
        "</div>"
        "</div>"
    )


def render_sidebar_brand() -> None:
    """Preserved public helper: renders brand text when called directly."""
    st.sidebar.markdown(
        '<div class="riq-nav-brand"><span class="riq-nav-mark"></span>ResumeIQ</div>',
        unsafe_allow_html=True,
    )


def render_hero(title: str, subtitle: str) -> None:
    """Draw a page banner."""
    st.markdown(hero_html(title, subtitle), unsafe_allow_html=True)


def render_card(title: str, body: str, badge: str = "") -> None:
    """Draw one card."""
    st.markdown(card_html(title, body, badge), unsafe_allow_html=True)


def render_steps(steps: list[tuple[str, str]], placeholder=None) -> None:
    """Draw the progress stepper. Pass a Streamlit placeholder to update in place."""
    target = placeholder if placeholder is not None else st
    target.markdown(steps_html(steps), unsafe_allow_html=True)


_MOTION_JS = """
<script>
(function () {
  var P; try { P = window.parent; var D = P.document; } catch (e) { return; }
  if (P.__riqMotionInit) return;
  P.__riqMotionInit = true;
  var root = D.documentElement; root.classList.add('riq-js');
  var SEL = ['.riq-card','.riq-tile','.riq-stat','.riq-score-tile','.riq-score-lead',
    '.riq-wf-artifact','.riq-footer-panel','.riq-steps-bar','.riq-results-head',
    '.st-key-riq_chart_left','.st-key-riq_chart_right','.st-key-riq_chart_skills',
    '.st-key-riq_chart_match','.st-key-riq_downloads_card','.st-key-riq_closing_card'].join(',');
  var io = new P.IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      var el = e.target, i = Array.prototype.indexOf.call(el.parentNode ? el.parentNode.children : [], el);
      if (!el.style.getPropertyValue('--riq-delay')) el.style.setProperty('--riq-delay', Math.min(i, 8) * 70 + 'ms');
      el.classList.add('is-visible'); io.unobserve(el);
    });
  }, { threshold: 0.08, rootMargin: '0px 0px -6% 0px' });
  function scan() {
    D.querySelectorAll(SEL).forEach(function (el) {
      if (el.__riq) return; el.__riq = 1; el.classList.add('riq-reveal'); io.observe(el);
    });
    D.querySelectorAll('.riq-reveal').forEach(function (el) {
      if (el.__riqo) return; el.__riqo = 1; io.observe(el);
    });
    D.querySelectorAll('.riq-hscroll').forEach(setupRail);
  }
  var t; new P.MutationObserver(function () { P.clearTimeout(t); t = P.setTimeout(scan, 80); })
    .observe(D.body, { childList: true, subtree: true });
  scan();

  // Parallax on hero layers
  var ticking = false;
  function par() {
    ticking = false;
    var y = P.scrollY || root.scrollTop || 0;
    var s = D.querySelector('.st-key-riq_hero_stage'); if (!s) return;
    s.style.setProperty('--riq-par', (y * 0.12).toFixed(1) + 'px');
    s.style.setProperty('--riq-par2', (y * 0.2).toFixed(1) + 'px');
  }
  function onScroll() { if (!ticking) { ticking = true; P.requestAnimationFrame(par); } }
  P.addEventListener('scroll', onScroll, { passive: true });
  D.addEventListener('scroll', onScroll, { passive: true, capture: true });

  // Horizontal rails
  function edges(r) {
    var max = r.scrollWidth - r.clientWidth;
    r.style.setProperty('--riq-fl', r.scrollLeft > 4 ? '36px' : '0px');
    r.style.setProperty('--riq-fr', r.scrollLeft < max - 4 ? '48px' : '0px');
  }
  function setupRail(r) {
    if (r.__riqRail) return; r.__riqRail = 1; edges(r);
    r.addEventListener('scroll', function () { edges(r); }, { passive: true });
    r.addEventListener('wheel', function (e) {
      if (e.shiftKey && Math.abs(e.deltaY) > 0) { e.preventDefault(); r.scrollLeft += e.deltaY; }
      else if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { /* native */ }
    }, { passive: false });
    var down = false, sx = 0, sl = 0, moved = false;
    r.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'touch') return;
      down = true; moved = false; sx = e.clientX; sl = r.scrollLeft;
    });
    P.addEventListener('pointermove', function (e) {
      if (!down) return; var dx = e.clientX - sx;
      if (Math.abs(dx) > 4) { moved = true; r.classList.add('is-dragging'); }
      if (moved) r.scrollLeft = sl - dx;
    });
    P.addEventListener('pointerup', function () {
      if (!down) return; down = false; r.classList.remove('is-dragging');
    });
    r.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') step(r, 1); if (e.key === 'ArrowLeft') step(r, -1);
    });
    r.setAttribute('tabindex', '0');
  }
  function step(r, dir) {
    var c = r.querySelector('.riq-hs-card');
    var w = c ? c.getBoundingClientRect().width + 16 : r.clientWidth * 0.8;
    r.scrollBy({ left: dir * w, behavior: 'smooth' });
  }
  D.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.riq-hs-btn'); if (!b) return;
    var card = b.closest('.riq-card'); var r = card && card.querySelector('.riq-hscroll');
    if (r) step(r, parseInt(b.getAttribute('data-dir'), 10) || 1);
  });
})();
</script>
"""


def inject_motion() -> None:
    """Mount the tiny idempotent parent-DOM motion bridge (zero-height iframe)."""
    import streamlit.components.v1 as components

    components.html(_MOTION_JS, height=0)
