"""Editorial light theme for ResumeIQ ("11x — earthbound futures").

Palette: architectural light canvas shifting between white, warm stone, warm
cream, pale mist results wash, and a deep petrol capability chapter. Typography
uses Inter at weights 400 and 500 with tight negative tracking on display and
section headings.
"""

import base64
from pathlib import Path

import streamlit as st

# Single source of truth for colors. Legacy keys (bg, sidebar, card, border,
# primary, secondary, text, muted, success, warning, error) are preserved for
# existing modules and tests, mapped to the editorial light system.
COLORS = {
    # Legacy keys mapped to editorial tokens
    "bg": "#ffffff",
    "sidebar": "#f5ece5",
    "card": "#ffffff",
    "border": "#e2e2e2",
    "primary": "#0b252a",
    "secondary": "#406e7a",
    "text": "#000000",
    "muted": "#555555",
    "success": "#0b252a",
    "warning": "#406e7a",
    "error": "#4c312b",
    # "11x — earthbound futures" palette tokens
    "canvas": "#ffffff",
    "stone": "#d7cecc",
    "cool_stone": "#d7dedf",
    "glass_stone": "#e1dad9",
    "petrol": "#0b252a",
    "ticker_mark": "#406e7a",
    "mist": "#f8f9f7",
    "soft_card": "#f6f5f5",
    "hero_action": "#f5ece6",
    "cream": "#f5ece5",
    "edge": "#e2e2e2",
    "brown": "#4c312b",
    "ink": "#000000",
    "proof_blue": "#c5d5e8",
    "proof_teal": "#d4e6eb",
    "proof_lavender": "#efe5f9",
    "proof_sand": "#e7d3bf",
}

# Google Font Inter — weights 400 and 500 ONLY per docs/DESIGN.md.
FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500&display=swap');\n"
)
FONT_STACK = "'ES Allianz', 'Inter', Arial, sans-serif"

_ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
_TERRAIN_CACHE: dict[str, tuple[float, str]] = {}

_FALLBACK_TERRAIN = (
    "radial-gradient(ellipse 90% 60% at 75% 78%, rgba(149,130,125,0.88) 0%, transparent 65%), "
    "radial-gradient(ellipse 80% 55% at 15% 88%, rgba(76,49,43,0.95) 0%, transparent 70%), "
    "linear-gradient(180deg, #5e5046 0%, #8c6b54 38%, #6d4736 72%, #3a241d 100%)"
)


def _hero_terrain_css_url() -> str:
    """Return a CSS background-image value for the editorial terrain backdrop.

    Encodes assets/hero_terrain.png (or .jpg/.webp) as a base64 data URI when
    present, re-reading if the file changes on disk. Falls back to a muted
    ochre/rust mineral gradient when no image asset exists.
    """
    for ext, mime in (
        (".png", "image/png"),
        (".jpg", "image/jpeg"),
        (".webp", "image/webp"),
        (".svg", "image/svg+xml"),
    ):
        candidate = _ASSETS_DIR / f"hero_terrain{ext}"
        if candidate.is_file():
            mtime = candidate.stat().st_mtime
            cache_key = str(candidate)
            cached = _TERRAIN_CACHE.get(cache_key)
            if cached and cached[0] == mtime:
                return cached[1]
            encoded = base64.b64encode(candidate.read_bytes()).decode("ascii")
            value = f'url("data:{mime};base64,{encoded}")'
            _TERRAIN_CACHE[cache_key] = (mtime, value)
            return value
    return _FALLBACK_TERRAIN


def _css_variables() -> str:
    """Turn the COLORS dict into CSS custom properties (e.g. --riq-stone)."""
    lines = [f"  --riq-{name.replace('_', '-')}: {value};" for name, value in COLORS.items()]
    lines.append(f"  --riq-font: {FONT_STACK};")
    return ":root {\n" + "\n".join(lines) + "\n}\n"


def _base_css(terrain_url: str) -> str:
    terrain_var = f"  --riq-terrain: {terrain_url};"
    hero_bg = "linear-gradient(rgba(0, 0, 0, 0.42), rgba(0, 0, 0, 0.42)), var(--riq-terrain)"
    footer_bg = "linear-gradient(rgba(0, 0, 0, 0.28), rgba(0, 0, 0, 0.36)), var(--riq-terrain)"
    return f"""
:root {{
{terrain_var}
}}

/* ---------- Fonts & reset ---------- */
html, body, .stApp, p, h1, h2, h3, h4, label, li, button, input, textarea,
[data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"],
[data-testid="stFileUploader"] {{
  font-family: var(--riq-font);
}}

html, body, [data-testid="stAppViewContainer"], .stApp {{
  background-color: var(--riq-canvas) !important;
  color: var(--riq-ink);
  overflow-x: clip;
}}

/* Hide default Streamlit chrome & sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
[data-testid="stHeader"],
#MainMenu,
footer {{
  display: none !important;
}}

.block-container {{
  max-width: 1360px !important;
  padding: 2rem 3rem 4rem 3rem !important;
  margin: 0 auto !important;
}}

/* ---------- Typography (Inter 400 / 500 only) ---------- */
h1, h2, h3, h4 {{
  color: var(--riq-ink);
  font-weight: 500 !important;
  letter-spacing: -0.04em;
  line-height: 1.05;
}}
h2 {{ font-size: clamp(2rem, 3.6vw, 3.5rem); margin: 0 0 0.75rem 0; }}
h3 {{ font-size: clamp(1.35rem, 2vw, 2rem); letter-spacing: -0.02em; line-height: 1.2; }}
p, li {{
  font-size: 16px;
  font-weight: 400;
  line-height: 1.45;
  color: var(--riq-ink);
}}
strong, b {{ font-weight: 500; }}

[data-testid="stCaptionContainer"] p {{
  color: var(--riq-muted) !important;
  font-size: 14px !important;
  line-height: 1.4 !important;
}}

/* ---------- Top Navigation Bar ---------- */
.st-key-riq_navbar {{
  min-height: 72px;
  border-bottom: 1px solid var(--riq-edge);
  padding: 14px 0 !important;
  margin-bottom: 28px !important;
  background: var(--riq-canvas);
}}
.st-key-riq_navbar [data-testid="stHorizontalBlock"] {{
  align-items: center !important;
}}
.riq-nav-brand {{
  font-size: 20px;
  font-weight: 500;
  letter-spacing: -0.03em;
  color: var(--riq-ink);
  display: inline-flex;
  align-items: center;
  gap: 8px;
  line-height: 1;
}}
.riq-nav-mark {{
  display: inline-block;
  width: 10px;
  height: 10px;
  border-radius: 2px;
  background: var(--riq-petrol);
}}
[class*="st-key-navlink_"] .stButton,
[class*="st-key-navlink_"] [data-testid="stButton"] {{
  display: inline-flex !important;
  width: auto !important;
}}
[class*="st-key-navlink_"] button {{
  background: transparent !important;
  border: none !important;
  border-radius: 0 !important;
  height: 36px !important;
  min-height: 36px !important;
  padding: 6px 2px !important;
  box-shadow: none !important;
  transition: opacity 0.15s ease !important;
}}
[class*="st-key-navlink_"] button p {{
  color: var(--riq-ink) !important;
  font-size: 16px !important;
  font-weight: 400 !important;
  line-height: 1.4 !important;
  margin: 0 !important;
}}
[class*="st-key-navlink_"][class*="_idle"] button {{
  opacity: 0.5 !important;
  border-bottom: 1.5px solid transparent !important;
}}
[class*="st-key-navlink_"][class*="_idle"] button:hover {{
  opacity: 1 !important;
  background: transparent !important;
}}
[class*="st-key-navlink_"][class*="_active"] button {{
  opacity: 1 !important;
  border-bottom: 1.5px solid var(--riq-ink) !important;
}}
.st-key-nav_cta {{
  display: flex;
  justify-content: flex-end;
}}
.st-key-nav_cta_btn button {{
  background: var(--riq-ink) !important;
  color: #ffffff !important;
  border: 1px solid var(--riq-ink) !important;
  border-radius: 999px !important;
  height: 45px !important;
  min-height: 45px !important;
  padding: 12px 24px !important;
  width: auto !important;
}}
.st-key-nav_cta_btn button p,
.st-key-nav_cta_btn button span {{
  color: #ffffff !important;
}}

/* ---------- Standard Pill Buttons ---------- */
.stButton button,
.stDownloadButton button,
[data-testid="stBaseButton-secondary"],
[data-testid="stBaseButton-primary"] {{
  background: var(--riq-ink) !important;
  color: #ffffff !important;
  border: 1px solid var(--riq-ink) !important;
  border-radius: 999px !important;
  height: 45px !important;
  min-height: 45px !important;
  padding: 12px 24px !important;
  font-weight: 400 !important;
  font-size: 16px !important;
  line-height: 1.2 !important;
  width: auto !important;
  white-space: nowrap !important;
  box-shadow: none !important;
  transition: background-color 0.15s ease, color 0.15s ease, opacity 0.15s ease !important;
}}
.stButton button p,
.stButton button span,
.stDownloadButton button p,
.stDownloadButton button span,
[data-testid="stBaseButton-secondary"] p,
[data-testid="stBaseButton-primary"] p {{
  color: #ffffff !important;
  font-size: 16px !important;
  font-weight: 400 !important;
  line-height: 1.2 !important;
  margin: 0 !important;
}}
.stButton button:hover,
.stDownloadButton button:hover {{
  background: #222222 !important;
  border-color: #222222 !important;
  opacity: 0.94;
}}
.stButton button:disabled,
[data-testid="stBaseButton-secondary"]:disabled {{
  background: var(--riq-stone) !important;
  border-color: var(--riq-stone) !important;
  cursor: not-allowed;
}}
.stButton button:disabled p,
.stButton button:disabled span,
[data-testid="stBaseButton-secondary"]:disabled p {{
  color: var(--riq-muted) !important;
}}

/* ---------- Hero Stage (Terrain + Left-aligned Display) ---------- */
.st-key-riq_hero_stage {{
  background-color: #4c312b !important;
  background-image: {hero_bg} !important;
  background-size: cover !important;
  background-position: center !important;
  border-radius: 24px !important;
  padding: 72px 56px 36px 56px !important;
  min-height: 560px !important;
  margin-bottom: 48px !important;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  overflow: hidden;
}}
.riq-hero-copy {{
  max-width: 780px;
  padding-bottom: 28px;
}}
.riq-hero-display {{
  color: #ffffff !important;
  font-size: clamp(3.1rem, 6.8vw, 6.25rem) !important;
  font-weight: 500 !important;
  line-height: 0.98 !important;
  letter-spacing: -0.03em !important;
  margin: 0 0 24px 0 !important;
}}
.riq-hero-support {{
  color: rgba(255, 255, 255, 0.92) !important;
  font-size: clamp(1.1rem, 1.8vw, 1.5rem) !important;
  font-weight: 400 !important;
  line-height: 1.25 !important;
  letter-spacing: -0.02em !important;
  margin: 0 !important;
  max-width: 580px;
}}
.st-key-hero_actions {{
  margin-top: 4px;
  margin-bottom: 48px;
}}
.st-key-hero_cta_primary button {{
  background: var(--riq-hero-action) !important;
  border: 1px solid var(--riq-hero-action) !important;
  border-radius: 800px !important;
  height: 46px !important;
  min-height: 46px !important;
  padding: 10px 24px !important;
}}
.st-key-hero_cta_primary button p,
.st-key-hero_cta_primary button span {{
  color: var(--riq-ink) !important;
}}
.st-key-hero_cta_primary button:hover {{
  background: #95827d !important;
  border-color: #95827d !important;
}}
.st-key-hero_cta_primary button:hover p,
.st-key-hero_cta_primary button:hover span {{
  color: #ffffff !important;
}}
.st-key-hero_cta_secondary button {{
  background: rgba(255, 255, 255, 0.14) !important;
  border: 1px solid rgba(255, 255, 255, 0.34) !important;
  backdrop-filter: blur(10px) !important;
  -webkit-backdrop-filter: blur(10px) !important;
  border-radius: 800px !important;
  height: 46px !important;
  min-height: 46px !important;
  padding: 10px 24px !important;
}}
.st-key-hero_cta_secondary button p,
.st-key-hero_cta_secondary button span {{
  color: #ffffff !important;
}}
.st-key-hero_cta_secondary button:hover {{
  background: rgba(255, 255, 255, 0.24) !important;
  border-color: rgba(255, 255, 255, 0.5) !important;
}}
.riq-hero-rail {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 16px 28px;
  padding-top: 24px;
  margin-top: 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.22);
}}
.riq-rail-item {{
  color: rgba(255, 255, 255, 0.88) !important;
  font-size: 14px;
  font-weight: 400;
  letter-spacing: 0.01em;
  display: inline-flex;
  align-items: center;
  gap: 8px;
}}
.riq-rail-dot {{
  width: 6px;
  height: 6px;
  border-radius: 1px;
  background: rgba(255, 255, 255, 0.72);
  display: inline-block;
}}

/* ---------- Generic Editorial Hero (for inner views / fallback) ---------- */
.riq-hero {{
  background: var(--riq-cream);
  border: 1px solid var(--riq-edge);
  border-radius: 24px;
  padding: 40px 44px;
  margin-bottom: 24px;
}}
.riq-hero h1 {{
  font-size: clamp(2.1rem, 3.6vw, 3.5rem);
  font-weight: 500;
  line-height: 1;
  letter-spacing: -0.04em;
  margin: 0 0 12px 0;
  color: var(--riq-ink);
}}
.riq-hero p {{
  color: var(--riq-muted);
  font-size: 18px;
  line-height: 1.4;
  margin: 0;
  max-width: 640px;
}}

/* ---------- Section Eyebrow & Badges ---------- */
.riq-eyebrow {{
  display: inline-block;
  background: var(--riq-stone);
  color: var(--riq-brown);
  border-radius: 9999px;
  padding: 8px 16px;
  font-size: 16px;
  font-weight: 500;
  line-height: 1.2;
  margin-bottom: 16px;
}}
.riq-eyebrow-dark {{
  background: rgba(255, 255, 255, 0.12);
  color: #ffffff;
}}
.riq-badge {{
  display: inline-block;
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 500;
  line-height: 1.3;
  letter-spacing: normal;
  white-space: nowrap;
}}
.riq-badge-success {{ background: var(--riq-proof-teal); color: var(--riq-petrol); }}
.riq-badge-info    {{ background: var(--riq-proof-blue); color: var(--riq-petrol); }}
.riq-badge-warning {{ background: var(--riq-proof-sand); color: var(--riq-brown); }}
.riq-badge-error   {{ background: var(--riq-stone);      color: var(--riq-brown); }}
.riq-card .riq-badge {{ margin-top: 12px; }}

/* ---------- Deep Petrol Chapter + 3-Row Outcome Ticker ---------- */
.riq-petrol {{
  background: var(--riq-petrol);
  color: #ffffff;
  border-radius: 24px;
  padding: 80px 0 72px 0;
  margin-bottom: 48px;
  overflow: hidden;
}}
.riq-petrol-head {{
  max-width: 820px;
  margin: 0 auto 48px auto;
  padding: 0 32px;
  text-align: center;
}}
.riq-petrol-head h2 {{
  color: #ffffff !important;
  font-size: clamp(2.1rem, 4vw, 3.5rem);
  font-weight: 500;
  line-height: 1.03;
  letter-spacing: -0.04em;
  margin: 0 0 20px 0;
}}
.riq-petrol-head p {{
  color: rgba(255, 255, 255, 0.78) !important;
  font-size: 18px;
  line-height: 1.45;
  margin: 0 auto;
  max-width: 640px;
}}
.riq-ticker-wrap {{
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 8px;
  width: 100%;
  overflow: hidden;
}}
.riq-ticker-wrap::before,
.riq-ticker-wrap::after {{
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  width: 110px;
  z-index: 2;
  pointer-events: none;
}}
.riq-ticker-wrap::before {{
  left: 0;
  background: linear-gradient(90deg, var(--riq-petrol) 0%, rgba(11, 37, 42, 0) 100%);
}}
.riq-ticker-wrap::after {{
  right: 0;
  background: linear-gradient(270deg, var(--riq-petrol) 0%, rgba(11, 37, 42, 0) 100%);
}}
.riq-ticker-row {{
  display: flex;
  overflow: hidden;
  width: 100%;
}}
.riq-ticker-track {{
  display: flex;
  gap: 8px;
  width: max-content;
  will-change: transform;
  animation: riq-marquee 30s linear infinite;
}}
.riq-ticker-row-1 .riq-ticker-track {{
  animation-duration: 34s;
  animation-direction: reverse;
}}
.riq-ticker-row-2 .riq-ticker-track {{
  animation-duration: 32s;
  animation-delay: -8s;
}}
@keyframes riq-marquee {{
  0%   {{ transform: translateX(0); }}
  100% {{ transform: translateX(-50%); }}
}}
@media (prefers-reduced-motion: reduce) {{
  .riq-ticker-track {{ animation: none; }}
}}
.riq-chip {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 38px;
  padding: 8px 16px;
  border-radius: 8px;
  background: rgba(243, 244, 246, 0.1);
  color: #ffffff;
  font-size: 16px;
  font-weight: 400;
  line-height: 1.4;
  white-space: nowrap;
  flex-shrink: 0;
}}
.riq-chip-sq {{
  width: 10px;
  height: 10px;
  border-radius: 2px;
  background: var(--riq-ticker-mark);
  display: inline-block;
  flex-shrink: 0;
}}

/* ---------- Inset Warm Cream Product Stage & Workflow Tabs ---------- */
.st-key-riq_cream_stage {{
  background: var(--riq-cream) !important;
  border-radius: 24px !important;
  padding: 48px 40px 40px 40px !important;
  margin-bottom: 48px !important;
}}
.riq-stage-head {{
  max-width: 780px;
  margin-bottom: 32px;
}}
.riq-stage-head h2 {{
  font-size: clamp(2rem, 3.6vw, 3.5rem);
  font-weight: 500;
  line-height: 1.08;
  letter-spacing: -0.04em;
  color: var(--riq-ink);
  margin: 0 0 12px 0;
}}
.riq-stage-head p {{
  font-size: 18px;
  color: var(--riq-muted);
  margin: 0;
  max-width: 640px;
}}
.riq-wf-artifact {{
  background: #ffffff;
  border: 1px solid var(--riq-edge);
  border-radius: 20px;
  padding: 32px;
  margin-bottom: 28px;
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 32px;
  align-items: start;
}}
.riq-wf-step-index {{
  font-size: 13px;
  font-weight: 500;
  color: var(--riq-brown);
  letter-spacing: 0.02em;
  margin-bottom: 10px;
}}
.riq-wf-artifact h3 {{
  font-size: 32px;
  font-weight: 500;
  line-height: 1.15;
  letter-spacing: -0.02em;
  margin: 0 0 12px 0;
  color: var(--riq-ink);
}}
.riq-wf-artifact p {{
  color: var(--riq-muted);
  margin: 0 0 16px 0;
  font-size: 16px;
  line-height: 1.5;
}}
.riq-wf-guardrail {{
  background: var(--riq-soft-card);
  border-radius: 12px;
  padding: 12px 16px;
  font-size: 14px;
  color: var(--riq-petrol);
  line-height: 1.45;
}}
.riq-wf-schema {{
  background: var(--riq-mist);
  border: 1px solid var(--riq-edge);
  border-radius: 16px;
  padding: 20px 22px;
}}
.riq-wf-schema-title {{
  font-size: 13px;
  font-weight: 500;
  color: var(--riq-muted);
  margin-bottom: 12px;
}}
.riq-wf-fields {{
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}}
.riq-wf-field {{
  display: inline-block;
  padding: 6px 12px;
  border-radius: 8px;
  background: #ffffff;
  border: 1px solid var(--riq-edge);
  font-size: 14px;
  color: var(--riq-ink);
}}

/* 4-column top-ruled workflow tabs */
.st-key-riq_cream_stage [class*="st-key-wf_tab_"] button {{
  background: transparent !important;
  border: none !important;
  border-top: 1px solid rgba(0, 0, 0, 0.22) !important;
  border-radius: 0 !important;
  height: auto !important;
  min-height: 0 !important;
  padding: 16px 12px 10px 0 !important;
  width: 100% !important;
  justify-content: flex-start !important;
  text-align: left !important;
  white-space: normal !important;
  opacity: 0.5 !important;
  transition: opacity 0.15s ease, border-color 0.15s ease !important;
}}
.st-key-riq_cream_stage [class*="st-key-wf_tab_"] button p {{
  color: var(--riq-ink) !important;
  font-size: 20px !important;
  font-weight: 500 !important;
  letter-spacing: -0.02em !important;
  line-height: 1.2 !important;
  text-align: left !important;
}}
.st-key-riq_cream_stage [class*="st-key-wf_tab_"] button:hover {{
  background: transparent !important;
  opacity: 0.85 !important;
}}
.st-key-riq_cream_stage [class*="st-key-wf_tab_active_"] button {{
  border-top: 1.5px solid var(--riq-ink) !important;
  opacity: 1 !important;
}}
.riq-wf-tab-sub {{
  font-size: 14px;
  color: var(--riq-muted);
  line-height: 1.4;
  margin: 0;
  padding-right: 12px;
}}
.riq-wf-tab-sub-dim {{
  opacity: 0.55;
}}

/* ---------- Analyze Upload Stage & Floating Panel ---------- */
.st-key-riq_analyze_stage {{
  background: var(--riq-cream) !important;
  border-radius: 24px !important;
  padding: 40px 32px !important;
  margin-bottom: 32px !important;
}}
.riq-analyze-head {{
  max-width: 720px;
  margin: 0 auto 28px auto;
  text-align: center;
}}
.riq-analyze-head h1 {{
  font-size: clamp(2.1rem, 3.8vw, 3.5rem);
  font-weight: 500;
  letter-spacing: -0.04em;
  line-height: 1.05;
  margin: 0 0 12px 0;
  color: var(--riq-ink);
}}
.riq-analyze-head p {{
  font-size: 18px;
  color: var(--riq-muted);
  margin: 0;
}}
.st-key-riq_upload_panel {{
  max-width: 1024px !important;
  margin: 0 auto !important;
  background: #ffffff !important;
  border: 1px solid var(--riq-edge) !important;
  border-radius: 20px !important;
  padding: 32px !important;
}}
.riq-panel-label {{
  font-size: 14px;
  font-weight: 500;
  color: var(--riq-ink);
  margin-bottom: 8px;
}}
.riq-privacy-box {{
  background: var(--riq-soft-card);
  border-radius: 12px;
  padding: 14px 16px;
  margin-top: 14px;
  font-size: 13.5px;
  line-height: 1.45;
  color: var(--riq-muted);
}}
.riq-privacy-box b {{
  color: var(--riq-ink);
  font-weight: 500;
}}

/* Streamlit uploader & textarea light editorial styling */
textarea, input {{
  background-color: #ffffff !important;
  color: var(--riq-ink) !important;
  border: 1px solid var(--riq-edge) !important;
  border-radius: 12px !important;
  font-size: 15px !important;
}}
textarea:focus, input:focus {{
  border-color: var(--riq-ink) !important;
  box-shadow: none !important;
}}
[data-testid="stFileUploaderDropzone"] {{
  background-color: var(--riq-mist) !important;
  border: 1px dashed var(--riq-stone) !important;
  border-radius: 14px !important;
  padding: 24px 16px !important;
  color: var(--riq-ink) !important;
}}
[data-testid="stFileUploaderDropzone"] button {{
  background: #ffffff !important;
  color: var(--riq-ink) !important;
  border: 1px solid var(--riq-edge) !important;
  border-radius: 999px !important;
  height: 36px !important;
  min-height: 36px !important;
  padding: 6px 16px !important;
}}
[data-testid="stFileUploaderDropzone"] button p {{
  color: var(--riq-ink) !important;
  font-size: 14px !important;
}}

/* ---------- Progress Stepper (Warm Stone & Deep Petrol) ---------- */
.riq-steps-bar {{
  max-width: 1024px;
  margin: 20px auto 0 auto;
  background: #ffffff;
  border: 1px solid var(--riq-edge);
  border-radius: 16px;
  padding: 18px 24px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}}
.riq-step {{
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 6px 4px;
  color: var(--riq-muted);
  font-size: 14.5px;
  font-weight: 400;
}}
.riq-step-dot {{
  width: 26px;
  height: 26px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  flex-shrink: 0;
  background: var(--riq-stone);
  color: var(--riq-brown);
}}
.riq-step-done {{
  color: var(--riq-petrol);
  font-weight: 500;
}}
.riq-step-done .riq-step-dot {{
  background: var(--riq-petrol);
  color: #ffffff;
}}
.riq-step-active {{
  color: var(--riq-petrol);
  font-weight: 500;
}}
.riq-step-active .riq-step-dot {{
  background: var(--riq-ticker-mark);
  color: #ffffff;
}}
.riq-step-failed {{
  color: var(--riq-brown);
  font-weight: 500;
}}
.riq-step-failed .riq-step-dot {{
  background: var(--riq-brown);
  color: #ffffff;
}}

/* ---------- Results Wash & Asymmetric Proof Mosaic ---------- */
.riq-results-wash {{
  background: linear-gradient(180deg, var(--riq-mist) 0%, var(--riq-stone) 100%);
  border-radius: 24px;
  padding: 48px 32px;
  margin-bottom: 40px;
}}
.riq-results-head {{
  max-width: 1024px;
  margin: 0 auto 28px auto;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px;
}}
.riq-results-head h2 {{
  font-size: clamp(2rem, 3.4vw, 3.2rem);
  font-weight: 500;
  letter-spacing: -0.04em;
  line-height: 1.05;
  margin: 0;
  color: var(--riq-ink);
}}
.riq-mosaic {{
  max-width: 1024px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}}
.riq-tile {{
  border-radius: 16px;
  padding: 24px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 168px;
}}
.riq-tile-span2 {{ grid-column: span 2; }}
.riq-tile-span4 {{ grid-column: span 4; }}
.riq-tile-blue     {{ background: var(--riq-proof-blue);     color: var(--riq-ink); }}
.riq-tile-teal     {{ background: var(--riq-proof-teal);     color: var(--riq-ink); }}
.riq-tile-sand     {{ background: var(--riq-proof-sand);     color: var(--riq-ink); }}
.riq-tile-lavender {{ background: var(--riq-proof-lavender); color: var(--riq-ink); }}
.riq-tile-white    {{ background: #ffffff; border: 1px solid var(--riq-edge); color: var(--riq-ink); }}
.riq-tile-stone    {{ background: var(--riq-cool-stone);     color: var(--riq-ink); }}
.riq-metric-lg {{
  font-size: 46.1px;
  line-height: 1;
  letter-spacing: -0.04em;
  font-weight: 500;
  color: var(--riq-ink);
  margin: 0 0 8px 0;
}}
.riq-metric-sm {{
  font-size: 36px;
  line-height: 1;
  letter-spacing: -0.04em;
  font-weight: 500;
  color: var(--riq-ink);
  margin: 0 0 8px 0;
}}
.riq-metric-denom {{
  font-size: 18px;
  color: var(--riq-muted);
  font-weight: 400;
  letter-spacing: normal;
}}
.riq-tile-label {{
  font-size: 14px;
  color: var(--riq-brown);
  font-weight: 400;
  line-height: 1.35;
}}
.riq-tile-quote {{
  font-size: 20px;
  font-weight: 500;
  line-height: 1.3;
  letter-spacing: -0.02em;
  color: var(--riq-ink);
  margin: 0;
}}
.riq-tile-title {{
  font-size: 18px;
  font-weight: 500;
  line-height: 1.25;
  letter-spacing: -0.02em;
  color: var(--riq-ink);
  margin: 0 0 12px 0;
}}
.riq-clean-list {{
  list-style: none;
  padding: 0;
  margin: 0;
}}
.riq-clean-list li {{
  padding: 10px 0;
  border-bottom: 1px solid var(--riq-edge);
  font-size: 15px;
  line-height: 1.5;
  color: var(--riq-ink);
}}
.riq-clean-list li:last-child {{
  border-bottom: none;
  padding-bottom: 0;
}}
.riq-clean-list li:first-child {{
  padding-top: 0;
}}

/* ---------- Standard Editorial Cards & Score Mosaic ---------- */
.riq-card {{
  background: #ffffff;
  border: 1px solid var(--riq-edge);
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 16px;
}}
.riq-card h3 {{
  font-size: 24px;
  font-weight: 500;
  letter-spacing: -0.02em;
  line-height: 1.2;
  margin: 0 0 8px 0;
  color: var(--riq-ink);
}}
.riq-card p {{
  color: var(--riq-muted);
  margin: 0 0 12px 0;
  line-height: 1.5;
  font-size: 15.5px;
}}
.riq-card p:last-child {{ margin-bottom: 0; }}
.riq-card ul {{
  list-style: none;
  padding: 0;
  margin: 12px 0 0 0;
}}
.riq-card ul li {{
  padding: 12px 0;
  border-bottom: 1px solid var(--riq-edge);
  line-height: 1.5;
  font-size: 15px;
  color: var(--riq-ink);
}}
.riq-card ul li:last-child {{
  border-bottom: none;
  padding-bottom: 0;
}}

.riq-stats {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-top: 16px;
}}
.riq-stat {{
  border-radius: 16px;
  padding: 20px 22px;
  background: var(--riq-soft-card);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 112px;
}}
.riq-stat b {{
  display: block;
  font-size: 46.1px;
  font-weight: 500;
  line-height: 1;
  letter-spacing: -0.04em;
  color: var(--riq-ink);
  margin-bottom: 8px;
}}
.riq-stat span {{
  color: var(--riq-brown);
  font-size: 14px;
  line-height: 1.3;
}}
.riq-stat-blue     {{ background: var(--riq-proof-blue); }}
.riq-stat-teal     {{ background: var(--riq-proof-teal); }}
.riq-stat-sand     {{ background: var(--riq-proof-sand); }}
.riq-stat-lavender {{ background: var(--riq-proof-lavender); }}
.riq-stat-white    {{ background: #ffffff; border: 1px solid var(--riq-edge); }}

.riq-scores-mosaic {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-top: 20px;
}}
.riq-score-lead {{
  grid-column: span 2;
  grid-row: span 2;
  background: var(--riq-proof-blue);
  border-radius: 16px;
  padding: 28px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.riq-score-lead-num {{
  font-size: clamp(3.5rem, 6vw, 5.2rem);
  font-weight: 500;
  line-height: 0.95;
  letter-spacing: -0.04em;
  color: var(--riq-petrol);
  margin: 12px 0;
}}
.riq-score-lead-meta {{
  font-size: 15px;
  color: var(--riq-brown);
  line-height: 1.4;
}}
.riq-score-tile {{
  border-radius: 16px;
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 108px;
}}
.riq-score-tile b {{
  font-size: 36px;
  font-weight: 500;
  line-height: 1;
  letter-spacing: -0.04em;
  color: var(--riq-ink);
  margin-bottom: 6px;
}}
.riq-score-tile span {{
  font-size: 13.5px;
  color: var(--riq-brown);
  line-height: 1.3;
}}

/* Chart frames */
.st-key-riq_chart_left,
.st-key-riq_chart_right,
.st-key-riq_chart_skills,
.st-key-riq_chart_match {{
  background: #ffffff;
  border: 1px solid var(--riq-edge);
  border-radius: 16px;
  padding: 20px 20px 8px 20px;
  margin-bottom: 16px;
}}
.riq-chart-caption {{
  font-size: 14px;
  font-weight: 500;
  color: var(--riq-ink);
  margin: 0 0 4px 0;
  letter-spacing: -0.01em;
}}

/* ---------- 2-Column Before/After Rewrite Cards ---------- */
.riq-rewrite-item {{
  margin-bottom: 18px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--riq-edge);
}}
.riq-rewrite-item:last-child {{
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}}
.riq-rewrite-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}}
.riq-rewrite-before {{
  background: var(--riq-soft-card);
  border-radius: 12px;
  padding: 18px 20px;
}}
.riq-rewrite-after {{
  background: #ffffff;
  border: 1px solid var(--riq-edge);
  border-left: 3px solid var(--riq-petrol);
  border-radius: 12px;
  padding: 18px 20px;
}}
.riq-rw-tag {{
  font-size: 12px;
  font-weight: 500;
  letter-spacing: 0.04em;
  color: var(--riq-muted);
  margin-bottom: 8px;
}}
.riq-rw-tag-after {{
  color: var(--riq-petrol);
}}
.riq-rw-text {{
  font-size: 15px;
  line-height: 1.5;
  color: var(--riq-ink);
}}
.riq-rw-note {{
  font-size: 13.5px;
  color: var(--riq-muted);
  margin-top: 10px;
  line-height: 1.45;
}}

/* ---------- Downloads Warm Cream Card ---------- */
.st-key-riq_downloads_card {{
  background: var(--riq-cream);
  border-radius: 24px;
  padding: 36px 40px;
  margin-top: 24px;
  margin-bottom: 16px;
}}
.riq-dl-head h3 {{
  font-size: 28px;
  font-weight: 500;
  letter-spacing: -0.03em;
  margin: 0 0 8px 0;
  color: var(--riq-ink);
}}
.riq-dl-head p {{
  color: var(--riq-muted);
  font-size: 15.5px;
  margin: 0 0 20px 0;
  max-width: 620px;
}}

/* ---------- Closing Card & Translucent Stone Footer ---------- */
.st-key-riq_closing_card {{
  background: #ffffff;
  border: 1px solid var(--riq-edge);
  border-radius: 24px;
  padding: 48px 56px;
  margin-top: 16px;
  margin-bottom: -48px;
  position: relative;
  z-index: 3;
}}
.riq-closing-title {{
  font-size: clamp(2.2rem, 4.4vw, 4rem);
  font-weight: 500;
  line-height: 1;
  letter-spacing: -0.04em;
  color: var(--riq-ink);
  margin: 0 0 16px 0;
}}
.riq-closing-sub {{
  font-size: 18px;
  color: var(--riq-muted);
  line-height: 1.45;
  margin: 0 0 24px 0;
  max-width: 560px;
}}
.riq-footer-scene {{
  background-color: #4c312b;
  background-image: {footer_bg};
  background-size: cover;
  background-position: center bottom;
  border-radius: 24px;
  padding: 96px 40px 40px 40px;
  margin-top: 0;
  position: relative;
  z-index: 1;
}}
.riq-footer-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  max-width: 1024px;
  margin: 0 auto;
}}
.riq-footer-panel {{
  background: rgba(215, 206, 204, 0.78);
  backdrop-filter: blur(25px);
  -webkit-backdrop-filter: blur(25px);
  border-radius: 16px;
  padding: 20px 24px;
  color: var(--riq-ink);
}}
.riq-footer-panel-title {{
  font-size: 16px;
  font-weight: 500;
  color: var(--riq-ink);
  margin: 0 0 8px 0;
}}
.riq-footer-panel p {{
  font-size: 14px;
  line-height: 1.5;
  color: var(--riq-brown);
  margin: 0;
}}

/* ---------- Alerts & Dividers ---------- */
[data-testid="stAlert"] {{
  border-radius: 14px !important;
  border: 1px solid var(--riq-edge) !important;
  background: var(--riq-soft-card) !important;
  color: var(--riq-ink) !important;
}}
[data-testid="stAlert"] p,
[data-testid="stAlert"] svg {{
  color: var(--riq-ink) !important;
  fill: var(--riq-petrol) !important;
}}
hr {{
  border-color: var(--riq-edge) !important;
}}

/* ---------- Responsive ---------- */
@media (max-width: 991px) {{
  .block-container {{
    padding: 0 24px 48px 24px !important;
  }}
  .st-key-riq_hero_stage {{
    padding: 48px 32px 28px 32px !important;
    min-height: 440px !important;
  }}
  .st-key-riq_cream_stage {{
    padding: 32px 24px !important;
  }}
  .riq-wf-artifact {{
    grid-template-columns: 1fr;
  }}
  .riq-mosaic {{
    grid-template-columns: repeat(2, 1fr);
  }}
  .riq-tile-span4 {{ grid-column: span 2; }}
  .riq-scores-mosaic {{
    grid-template-columns: repeat(2, 1fr);
  }}
  .riq-score-lead {{
    grid-column: span 2;
    grid-row: span 1;
  }}
  .riq-stats {{
    grid-template-columns: repeat(2, 1fr);
  }}
  .st-key-riq_closing_card {{
    padding: 36px 28px;
  }}
}}

@media (max-width: 640px) {{
  .block-container {{
    padding: 0 16px 40px 16px !important;
  }}
  .st-key-nav_cta {{
    justify-content: flex-start;
  }}
  .st-key-riq_hero_stage {{
    padding: 36px 22px 24px 22px !important;
    min-height: 380px !important;
  }}
  .riq-petrol {{
    padding: 56px 0 48px 0;
  }}
  .riq-ticker-wrap::before,
  .riq-ticker-wrap::after {{
    width: 44px;
  }}
  .st-key-riq_analyze_stage,
  .st-key-riq_upload_panel,
  .riq-results-wash {{
    padding: 20px 16px !important;
  }}
  .riq-steps-bar {{
    grid-template-columns: 1fr;
    gap: 8px;
  }}
  .riq-mosaic,
  .riq-scores-mosaic,
  .riq-rewrite-grid,
  .riq-footer-grid {{
    grid-template-columns: 1fr;
  }}
  .riq-tile-span2,
  .riq-tile-span4,
  .riq-score-lead {{
    grid-column: span 1;
  }}
  .riq-footer-scene {{
    padding: 72px 16px 20px 16px;
  }}
  .st-key-riq_closing_card {{
    margin-bottom: -36px;
    padding: 28px 20px;
  }}
}}
"""


_MOTION_CSS = """
/* ================= Motion & layout overhaul ================= */
:root { --riq-ease: cubic-bezier(0.22, 1, 0.36, 1); }

@keyframes fadeUp { from { opacity: 0; translate: 0 28px; } to { opacity: 1; translate: 0 0; } }
@keyframes heroReveal { from { opacity: 0; translate: 0 36px; filter: blur(6px); } to { opacity: 1; translate: 0 0; filter: blur(0); } }
@keyframes barGrow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@keyframes softFloat { 0%,100% { transform: translate3d(0,0,0); } 50% { transform: translate3d(0,-8px,0); } }
@keyframes tabSwap { from { opacity: 0; translate: 24px 0; } to { opacity: 1; translate: 0 0; } }
@keyframes mistDrift {
  0%   { transform: translate3d(-4%, 0, 0) scale(1); opacity: 0.75; }
  50%  { transform: translate3d(4%, -3%, 0) scale(1.08); opacity: 1; }
  100% { transform: translate3d(-4%, 0, 0) scale(1); opacity: 0.75; }
}
@keyframes arrowNudge { 0%,100% { transform: translateY(0); } 50% { transform: translateY(5px); } }

/* Sticky glass navbar */
.st-key-riq_navbar {
  position: sticky; top: 0; z-index: 100;
  background: rgba(255,255,255,0.72) !important;
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  padding-left: 4px !important; padding-right: 4px !important;
}
.st-key-nav_cta_btn button {
  background: var(--riq-petrol) !important; border-color: var(--riq-petrol) !important;
}

/* Page-load entrances */
.st-key-riq_analyze_stage, .st-key-riq_cream_stage { animation: tabSwap 0.7s var(--riq-ease) both; }
.riq-hero-display { animation: heroReveal 0.9s var(--riq-ease) 0.05s both; }
.riq-hero-support { animation: heroReveal 0.9s var(--riq-ease) 0.22s both; }
.st-key-hero_actions { animation: heroReveal 0.9s var(--riq-ease) 0.4s both; }
.riq-hero-rail { animation: fadeUp 0.9s var(--riq-ease) 0.55s both; }
.riq-wf-artifact { animation: tabSwap 0.55s var(--riq-ease) both; }

/* Hero atmosphere */
.st-key-riq_hero_stage { position: relative; isolation: isolate; background-position: center calc(50% + var(--riq-par2, 0px)) !important; }
.st-key-riq_hero_stage > div, .st-key-riq_hero_stage [data-testid="stVerticalBlock"] > * { position: relative; z-index: 2; }
.riq-hero-layer { position: absolute; pointer-events: none; z-index: 1; }
.riq-hero-mist {
  inset: -20% -10% -10% -10%;
  background:
    radial-gradient(ellipse 45% 38% at 28% 30%, rgba(255,214,170,0.34), transparent 70%),
    radial-gradient(ellipse 40% 34% at 78% 22%, rgba(255,236,210,0.22), transparent 70%);
  mix-blend-mode: screen;
  animation: mistDrift 22s ease-in-out infinite;
  translate: 0 calc(var(--riq-par, 0px) * -1);
}
.riq-hero-ridge {
  left: 0; right: 0; bottom: 0; height: 46%;
  background: linear-gradient(180deg, transparent 0%, rgba(58,36,29,0.38) 55%, rgba(30,18,14,0.62) 100%);
  translate: 0 calc(var(--riq-par, 0px) * 0.5);
}

/* Pill button hover physics */
.stButton button, .stDownloadButton button {
  transition: transform 0.22s var(--riq-ease), background-color 0.22s var(--riq-ease), color 0.22s var(--riq-ease), border-color 0.22s var(--riq-ease), box-shadow 0.22s var(--riq-ease) !important;
}
.stButton button:hover, .stDownloadButton button:hover {
  transform: scale(1.02); box-shadow: 0 8px 20px rgba(11,37,42,0.16) !important;
}
.stButton button:active { transform: scale(0.98); }
[class*="st-key-navlink_"] button:hover { transform: none; box-shadow: none !important; }

/* Workflow active tab rule */
.st-key-riq_cream_stage [class*="st-key-wf_tab_"] button { position: relative; }
.st-key-riq_cream_stage [class*="st-key-wf_tab_active_"] button::before {
  content: ""; position: absolute; left: 0; right: 0; top: -2px; height: 3px;
  background: #000; transform-origin: left center; animation: barGrow 0.6s var(--riq-ease) both;
}

/* Card, tile & panel hover lift */
.riq-card, .riq-tile, .riq-stat, .riq-score-tile, .riq-score-lead, .riq-wf-artifact,
.riq-footer-panel, .riq-rewrite-item, .riq-hs-card, .st-key-riq_upload_panel,
.st-key-riq_chart_left, .st-key-riq_chart_right, .st-key-riq_chart_skills, .st-key-riq_chart_match {
  transition: transform 0.28s var(--riq-ease), box-shadow 0.28s var(--riq-ease), border-color 0.28s var(--riq-ease);
}
.riq-card:hover, .riq-tile:hover, .riq-stat:hover, .riq-score-tile:hover, .riq-score-lead:hover,
.riq-wf-artifact:hover, .riq-footer-panel:hover, .riq-hs-card:hover,
.st-key-riq_chart_left:hover, .st-key-riq_chart_right:hover, .st-key-riq_chart_skills:hover, .st-key-riq_chart_match:hover {
  transform: translateY(-4px);
  box-shadow: 0 14px 34px rgba(11,37,42,0.10);
  border-color: rgba(11,37,42,0.28);
}
.riq-card:has(.riq-hscroll):hover { transform: none; }

/* Reveal fallback (JS adds .riq-js + .is-visible) */
.riq-js .riq-reveal:not(.is-visible) { opacity: 0; translate: 0 28px; }
.riq-reveal { transition: opacity 0.7s var(--riq-ease) var(--riq-delay, 0ms), translate 0.7s var(--riq-ease) var(--riq-delay, 0ms), transform 0.28s var(--riq-ease), box-shadow 0.28s var(--riq-ease), border-color 0.28s var(--riq-ease); }
.riq-reveal.is-visible { opacity: 1; translate: 0 0; }

/* Native scroll-driven reveal where supported */
@supports (animation-timeline: view()) {
  .riq-js .riq-reveal, .riq-js .riq-reveal:not(.is-visible) {
    opacity: 1; translate: 0 0; transition: transform 0.28s var(--riq-ease), box-shadow 0.28s var(--riq-ease), border-color 0.28s var(--riq-ease);
    animation: fadeUp linear backwards; animation-timeline: view(); animation-range: entry 0% entry 55%;
  }
}

/* Results card voids */
.riq-tile-stack { justify-content: flex-start !important; gap: 16px; }
.riq-tile-stack .riq-tile-title { margin-bottom: 0; }

/* Ticker: pause on hover, middle row reversed */
.riq-ticker-wrap:hover .riq-ticker-track { animation-play-state: paused; }
.riq-ticker-row-1 .riq-ticker-track { animation-direction: reverse; }
.riq-chip { transition: background-color 0.22s var(--riq-ease), transform 0.22s var(--riq-ease); }
.riq-chip:hover { background: rgba(243,244,246,0.2); transform: scale(1.04); }

/* Horizontal rails */
.riq-hs-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 8px; }
.riq-hs-head h3 { margin: 0 !important; }
.riq-hs-ctrl { display: inline-flex; gap: 8px; }
.riq-hs-btn {
  width: 38px; height: 38px; border-radius: 999px; border: 1px solid var(--riq-edge);
  background: #fff; color: var(--riq-ink); font-size: 16px; cursor: pointer; line-height: 1;
  transition: transform 0.22s var(--riq-ease), background-color 0.22s var(--riq-ease), color 0.22s var(--riq-ease);
}
.riq-hs-btn:hover { background: var(--riq-ink); color: #fff; transform: scale(1.06); }
.riq-hscroll {
  display: flex; gap: 16px; overflow-x: auto; overscroll-behavior-x: contain;
  scroll-snap-type: x mandatory; scroll-behavior: smooth; padding: 8px 2px 16px 2px;
  cursor: grab; outline: none;
  scrollbar-width: thin; scrollbar-color: var(--riq-stone) transparent;
  -webkit-mask-image: linear-gradient(90deg, transparent 0, #000 var(--riq-fl, 0px), #000 calc(100% - var(--riq-fr, 48px)), transparent 100%);
  mask-image: linear-gradient(90deg, transparent 0, #000 var(--riq-fl, 0px), #000 calc(100% - var(--riq-fr, 48px)), transparent 100%);
}
.riq-hscroll.is-dragging { cursor: grabbing; scroll-snap-type: none; scroll-behavior: auto; user-select: none; }
.riq-hscroll::-webkit-scrollbar { height: 6px; }
.riq-hscroll::-webkit-scrollbar-thumb { background: var(--riq-stone); border-radius: 999px; }
.riq-hscroll::-webkit-scrollbar-track { background: transparent; }
.riq-hs-card {
  flex: 0 0 min(380px, 82%); scroll-snap-align: start; background: var(--riq-soft-card);
  border: 1px solid var(--riq-edge); border-radius: 16px; padding: 22px; display: flex; flex-direction: column; gap: 12px;
}
.riq-hs-kicker { font-size: 12px; letter-spacing: 0.06em; color: var(--riq-muted); font-weight: 500; }
.riq-hs-title { font-size: 22px; font-weight: 500; letter-spacing: -0.02em; line-height: 1.15; }
.riq-skill-list { display: flex; flex-direction: column; gap: 12px; }
.riq-skill-row { padding-top: 12px; border-top: 1px solid var(--riq-edge); }
.riq-skill-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 4px; }
.riq-skill-top b { font-size: 15px; }
.riq-skill-ev { font-size: 13.5px; line-height: 1.45; color: var(--riq-muted); }
.riq-pill { font-size: 12px; font-weight: 500; padding: 3px 10px; border-radius: 999px; white-space: nowrap; flex-shrink: 0; }
.riq-pill-demo { background: #0b252a; color: #fff; }
.riq-pill-mention { background: #e7d3bf; color: #4c312b; }
.riq-rw-track .riq-hs-card { flex-basis: min(560px, 84%); background: #fff; }
.riq-rw-track .riq-rewrite-item { border-bottom: 1px solid var(--riq-edge); margin: 0; padding: 22px; }
.riq-rw-track .riq-rewrite-grid { grid-template-columns: 1fr; gap: 8px; }
.riq-rw-arrow { text-align: center; font-size: 20px; color: var(--riq-petrol); animation: arrowNudge 1.8s var(--riq-ease) infinite; }
.riq-rw-track .riq-rewrite-after { background: rgba(212,230,235,0.45); border-left-color: var(--riq-ticker-mark); }

@media (max-width: 991px) { .block-container { padding: 1.25rem 1.25rem 3rem 1.25rem !important; } }
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; transition-duration: 0.001ms !important; scroll-behavior: auto !important; }
  .riq-js .riq-reveal:not(.is-visible) { opacity: 1; translate: none; }
}
"""


def build_css() -> str:
    """Return the complete stylesheet as one string (easy to test)."""
    terrain_url = _hero_terrain_css_url()
    return (
        "<style>\n"
        + FONT_IMPORT
        + _css_variables()
        + _base_css(terrain_url)
        + _MOTION_CSS
        + "\n</style>"
    )


def inject_styles() -> None:
    """Apply the light editorial theme to the current Streamlit page."""
    st.markdown(build_css(), unsafe_allow_html=True)
