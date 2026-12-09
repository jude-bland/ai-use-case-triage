"""GOV.UK Design System styling for the Streamlit app.

Colours, typography, focus states and component patterns follow the GOV.UK Design
System (https://design-system.service.gov.uk). The GDS Transport typeface is licensed
for gov.uk services only, so this falls back to Arial, as the Design System advises.
"""

from __future__ import annotations

from html import escape

BLACK, WHITE = "#0b0c0c", "#ffffff"
BLUE, DARK_BLUE = "#1d70b8", "#003078"
GREY_TEXT, GREY_BORDER, GREY_BG = "#505a5f", "#b1b4b6", "#f3f2f1"
YELLOW = "#ffdd00"
RED, ORANGE, GREEN = "#d4351c", "#f47738", "#00703c"

# Rating -> (strong colour, tag background, tag text), taken from the GOV.UK tag component.
RATING_STYLE = {
    "RED": (RED, "#f4cdc6", "#942514"),
    "AMBER": (ORANGE, "#fcd6c3", "#6e3619"),
    "GREEN": (GREEN, "#cce2d8", "#005a30"),
}

CSS = f"""
<style>
.stApp, .stApp *:not(svg):not(path) {{ font-family: "GDS Transport", arial, helvetica, sans-serif !important; }}
.stApp [data-testid="stIconMaterial"], .stApp [class*="material-symbols"] {{
  font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important; }}
.stApp {{ color: {BLACK}; }}
.stApp {{ background: {WHITE}; }}
header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"] {{ display: none !important; }}
.block-container {{ max-width: 1100px; padding: 0 30px 60px !important; }}

/* Header band */
.govuk-header {{ background: {BLACK}; border-bottom: 10px solid {BLUE}; margin: 0 -30px 20px;
  padding: 14px 30px 10px; color: {WHITE}; }}
.govuk-header .service {{ font-size: 24px; font-weight: 700; color: {WHITE}; }}
.govuk-header .org {{ font-size: 16px; color: #b1b4b6; margin-bottom: 2px; }}
.govuk-phase {{ border-bottom: 1px solid {GREY_BORDER}; padding: 10px 0; margin-bottom: 20px; font-size: 16px; }}
.govuk-phase .tag {{ background: {BLUE}; color: {WHITE}; font-weight: 700; font-size: 14px;
  text-transform: uppercase; padding: 2px 8px; margin-right: 10px; letter-spacing: 1px; }}

/* Typography */
h1, h2, h3, h4 {{ color: {BLACK}; font-weight: 700 !important; letter-spacing: 0 !important; }}
h1 {{ font-size: 36px !important; line-height: 1.1 !important; margin-bottom: 20px !important; }}
h2, [data-testid="stHeading"] h3 {{ font-size: 27px !important; line-height: 1.15 !important; }}
h4 {{ font-size: 24px !important; margin-top: 30px !important; }}
p, li, label, .stMarkdown, [data-testid="stCaptionContainer"] {{ font-size: 19px; line-height: 1.32; }}
[data-testid="stCaptionContainer"] {{ color: {GREY_TEXT}; }}
a {{ color: {BLUE}; }} a:hover {{ color: {DARK_BLUE}; }}

/* Tabs */
[role="tablist"] {{ gap: 4px; border-bottom: 1px solid {GREY_BORDER}; }}
[role="tab"] {{ background: {GREY_BG}; padding: 10px 20px; border-radius: 0; height: auto; }}
[role="tab"] p {{ font-size: 19px !important; color: {BLUE}; text-decoration: underline; }}
[role="tab"][aria-selected="true"] {{ background: {WHITE}; border: 1px solid {GREY_BORDER};
  border-bottom: 1px solid {WHITE}; margin-bottom: -1px; }}
[role="tab"][aria-selected="true"] p {{ color: {BLACK}; text-decoration: none; }}
[data-testid="stTabs"] [role="tablist"] + div, [data-testid="stTabs"] [data-baseweb="tab-highlight"] {{ background: transparent; }}
[role="tab"][aria-selected="true"]::after, [role="tab"]::after {{ display: none !important; }}

/* Inputs */
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div {{
  border: 2px solid {BLACK} !important; border-radius: 0 !important; background: {WHITE} !important; }}
[data-testid="stTextInputRootElement"] > div, [data-testid="stTextAreaRootElement"] > div {{ background: {WHITE} !important; }}
input, textarea {{ font-size: 19px !important; background: {WHITE} !important; }}
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within,
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {{
  outline: 3px solid {YELLOW} !important; outline-offset: 0; box-shadow: inset 0 0 0 2px {BLACK} !important; }}
[data-testid="stWidgetLabel"] p {{ font-weight: 700; font-size: 19px; }}

/* Checkboxes (square, thick border, like govuk-checkboxes) */
[data-testid="stCheckbox"] label > div:first-of-type {{ width: 34px !important; height: 34px !important;
  border-radius: 0 !important; border: 2px solid {BLACK} !important; background: {WHITE} !important;
  box-sizing: border-box; flex: none; }}
[data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type {{
  background: {WHITE} !important; box-shadow: inset 0 0 0 0 transparent;
  background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 34 34'><path d='M9 17l6 6 11-12' fill='none' stroke='%230b0c0c' stroke-width='4'/></svg>") !important;
  background-size: cover !important; }}
[data-testid="stCheckbox"] label > div:first-of-type svg {{ display: none !important; }}
[data-testid="stCheckbox"] label:has(input:focus-visible) > div:first-of-type {{
  outline: 3px solid {YELLOW}; box-shadow: 0 0 0 4px {BLACK}; }}
[data-testid="stCheckbox"] p {{ font-weight: 400; }}

/* Buttons */
.stButton > button {{ border-radius: 0 !important; font-size: 19px !important; font-weight: 400; padding: 8px 14px;
  background: {GREY_BG}; color: {BLACK}; border: 2px solid transparent; box-shadow: 0 2px 0 #929191; }}
.stButton > button[kind="primary"] {{ background: {GREEN}; color: {WHITE}; box-shadow: 0 2px 0 #002d18; }}
.stButton > button[kind="primary"]:hover {{ background: #005a30; color: {WHITE}; }}
.stButton > button:hover {{ background: #dbdad9; border-color: transparent; color: {BLACK}; }}
.stButton > button:focus-visible {{ outline: 3px solid {YELLOW}; background: {YELLOW}; color: {BLACK};
  box-shadow: 0 2px 0 {BLACK}; }}
.stButton > button:active {{ top: 2px; position: relative; box-shadow: none; }}

/* Details / expanders */
[data-testid="stExpander"] {{ border: 0; border-left: 5px solid {GREY_BORDER}; border-radius: 0; margin-bottom: 10px; }}
[data-testid="stExpander"] summary {{ color: {BLUE}; }}
[data-testid="stExpander"] summary p {{ color: {BLUE}; text-decoration: underline; font-weight: 700; }}
[data-testid="stExpander"] summary:hover p {{ color: {DARK_BLUE}; }}
[data-testid="stExpander"] summary:focus-visible {{ outline: 3px solid {YELLOW}; background: {YELLOW}; }}

/* Alerts -> notification banner / inset text */
[data-testid="stAlert"] {{ border-radius: 0; background: {WHITE}; border: 5px solid {BLUE}; color: {BLACK}; }}
[data-testid="stAlert"] svg {{ display: none; }}
[data-testid="stAlertContainer"] {{ padding: 4px 8px; }}

/* Summary cards for the register */
[data-testid="stMetric"] {{ background: {GREY_BG}; border-bottom: 5px solid {BLUE}; padding: 15px 20px; }}
[data-testid="stMetricLabel"] p {{ font-size: 19px; font-weight: 700; }}
[data-testid="stMetricValue"] {{ font-size: 48px; font-weight: 700; }}

[data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {{ border-bottom-color: {RED}; }}
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {{ border-bottom-color: {ORANGE}; }}
[data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {{ border-bottom-color: {GREEN}; }}

/* Our own components */
.govuk-tag {{ display: inline-block; padding: 2px 8px; font-size: 16px; font-weight: 700;
  text-transform: uppercase; letter-spacing: 1px; line-height: 1.25; }}
.govuk-panel {{ border-left: 10px solid var(--c); padding: 15px 20px; margin-bottom: 20px; background: {WHITE};
  border-top: 1px solid {GREY_BORDER}; border-right: 1px solid {GREY_BORDER}; border-bottom: 1px solid {GREY_BORDER}; }}
.govuk-panel .caption {{ color: {GREY_TEXT}; font-size: 19px; margin-bottom: 5px; }}
.govuk-panel .rating {{ font-size: 48px; font-weight: 700; line-height: 1.1; margin-bottom: 10px; }}
.govuk-summary {{ width: 100%; border-collapse: collapse; font-size: 19px; }}
.govuk-summary, .govuk-summary th, .govuk-summary td {{ border-left: 0; border-right: 0; border-bottom: 0; background: transparent; }}
.govuk-summary th {{ text-align: left; width: 38%; font-weight: 700; padding: 10px 20px 10px 0; border-top: 1px solid {GREY_BORDER};
  vertical-align: top; }}
.govuk-summary td {{ padding: 10px 0; border-top: 1px solid {GREY_BORDER}; }}
.govuk-warning {{ display: flex; gap: 15px; font-weight: 700; font-size: 19px; margin: 20px 0; }}
.govuk-warning .icon {{ flex: none; width: 35px; height: 35px; border-radius: 50%; background: {BLACK}; color: {WHITE};
  text-align: center; line-height: 35px; font-size: 26px; }}
.govuk-inset {{ border-left: 10px solid {GREY_BORDER}; padding: 15px; margin: 20px 0; font-size: 19px; }}

[data-testid="stDataFrame"] {{ border: 1px solid {GREY_BORDER}; }}
:focus-visible {{ outline-color: {YELLOW}; }}
</style>
"""


def tag(rating_name: str, text: str | None = None) -> str:
    """A GOV.UK tag in the colour for a rating ('RED', 'AMBER' or 'GREEN')."""
    _, bg, fg = RATING_STYLE[rating_name]
    return f'<span class="govuk-tag" style="background:{bg};color:{fg}">{escape(text or rating_name)}</span>'


def header(service_name: str) -> str:
    return (
        f'<div class="govuk-header"><div class="org">AI governance</div>'
        f'<div class="service">{escape(service_name)}</div></div>'
    )


def phase_banner(text: str) -> str:
    return f'<div class="govuk-phase"><span class="tag">Beta</span>{escape(text)}</div>'


def summary_list(rows: list[tuple[str, str]]) -> str:
    body = "".join(f"<tr><th>{escape(k)}</th><td>{escape(v)}</td></tr>" for k, v in rows)
    return f'<table class="govuk-summary">{body}</table>'
