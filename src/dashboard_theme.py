"""
Dashboard colours and styling (from docs/dashboard_design_spec.md).

Same colour = same meaning on every page. Dark is the default; Light is the alternative.
The colours are used in two places: the page style (CSS below) and, later, the Plotly charts.
"""

COLOURS = {
    "dark": {
        "background": "#0E1620", "card": "#16212D", "border": "#26364A", "text": "#E8EEF4",
        "muted": "#A3B3C2", "accent": "#3DBE8D", "actual": "#E8EEF4", "forecast": "#F5A04A",
        "same_as_last": "#8FA0AF", "fao": "#62A8F5", "ppi": "#B093E6", "fuel_usd": "#7A8896",
    },
    "light": {
        "background": "#F4F7F5", "card": "#FFFFFF", "border": "#DCE5E0", "text": "#1E2A32",
        "muted": "#5B6770", "accent": "#1F6B4F", "actual": "#1E2A32", "forecast": "#C26A12",
        "same_as_last": "#7D8A94", "fao": "#2F6DB5", "ppi": "#7A5AA6", "fuel_usd": "#9AA6AE",
    },
}

FONT_URL = "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap"
# Plus Jakarta Sans as @font-face rules (Streamlit removes <link> and @import), from Google Fonts.
# One variable font file per character set covers weights 400-700. Fallback: system sans-serif.
FONT_FACES = """
  @font-face { font-family: 'Plus Jakarta Sans'; font-style: normal; font-weight: 400 700; font-display: swap; src: url(https://fonts.gstatic.com/s/plusjakartasans/v12/LDIoaomQNQcsA88c7O9yZ4KMCoOg4Ko40yyygA.woff2) format('woff2'); unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF; }
  @font-face { font-family: 'Plus Jakarta Sans'; font-style: normal; font-weight: 400 700; font-display: swap; src: url(https://fonts.gstatic.com/s/plusjakartasans/v12/LDIoaomQNQcsA88c7O9yZ4KMCoOg4Ko20yw.woff2) format('woff2'); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }
"""
FONT_STACK = ("'Plus Jakarta Sans', system-ui, -apple-system, 'Segoe UI', Roboto, "
              "'Helvetica Neue', Arial, sans-serif")
TOUCH_TARGET = 44   # px, minimum height of buttons and menu items


def css(theme, menu_label="Menu"):
    """The page style for 'dark' or 'light'. menu_label is the text on the button that reopens the side menu."""
    c = COLOURS[theme]
    return f"""<style>
{FONT_FACES}
  :root {{
    --bg: {c['background']}; --card: {c['card']}; --border: {c['border']};
    --text: {c['text']}; --muted: {c['muted']}; --accent: {c['accent']};
  }}
  html, body, [class*="st-"], .stApp, button, input, select, textarea {{
    font-family: {FONT_STACK} !important;
  }}
  /* Keep Streamlit's icon font for its own small icons */
  [data-testid="stIconMaterial"], .material-symbols-rounded {{
    font-family: 'Material Symbols Rounded' !important;
  }}
  .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
    background: var(--bg) !important; color: var(--text) !important;
  }}
  [data-testid="stSidebar"], [data-testid="stSidebar"] > div {{
    background: var(--card) !important; border-right: 1px solid var(--border);
  }}
  .stApp p, .stApp li, .stApp label, .stApp span, .stApp h1, .stApp h2, .stApp h3 {{
    color: var(--text);
  }}
  .block-container {{ padding-top: 4.2rem; max-width: 1400px; }}   /* below Streamlit's 60 px top bar */

  /* Header */
  .stApp .fi-title {{ font-size: 1.65rem !important; font-weight: 700; margin: 0; line-height: 1.25; color: var(--text); }}
  .stApp .fi-subtitle {{ font-size: 0.98rem !important; color: var(--muted) !important; margin: 0.2rem 0 0.6rem 0; }}
  .fi-meta {{ display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.4rem; }}
  .fi-chip {{
    background: var(--card); border: 1px solid var(--border); border-radius: 999px;
    padding: 0.3rem 0.8rem; font-size: 0.85rem; color: var(--muted);
  }}
  .fi-chip b {{ color: var(--text); font-weight: 600; }}

  /* Cards */
  .fi-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 1.1rem 1.2rem; color: var(--text);
  }}

  /* "i" information tooltips (Overview). CSS only: the tooltip shows on mouse hover, and on tap or keyboard
     focus (the icon has tabindex="0"); it disappears when the mouse moves away or focus leaves. */
  .fi-kpi, .fi-tip-card {{ position: relative; }}
  .fi-kpi-label, .fi-tip-card .fi-section-title {{ padding-right: 1.9rem; }}
  .fi-title-row {{ display: flex; align-items: center; justify-content: space-between; gap: 0.5rem; }}
  .fi-info {{
    position: relative; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
    width: 22px; height: 22px; box-sizing: border-box; border-radius: 50%; border: 1.5px solid var(--muted);
    background: var(--card); color: var(--muted); font-size: 12px; font-weight: 700; font-style: normal;
    line-height: 1; cursor: help; user-select: none;
  }}
  .fi-info::before {{ content: ""; position: absolute; inset: -11px; }}   /* 44 px touch area */
  .fi-info-corner {{ position: absolute; top: 12px; right: 12px; z-index: 5; }}
  .fi-info:hover, .fi-info:focus {{ border-color: var(--accent); color: var(--accent); outline: none; }}
  .fi-info:focus-visible {{ outline: 2px solid var(--text) !important; outline-offset: 2px; }}
  .fi-tip {{
    visibility: hidden; opacity: 0; position: absolute; top: calc(100% + 8px); right: -8px; z-index: 1000;
    width: max-content; max-width: 280px; box-sizing: border-box; padding: 0.6rem 0.75rem; border-radius: 10px;
    background: var(--card); color: var(--text); border: 1px solid var(--border);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25); font-size: 0.82rem; font-weight: 400; line-height: 1.45;
    text-align: left; white-space: normal; text-transform: none; letter-spacing: normal; pointer-events: none;
    transition: opacity 0.12s ease;
  }}
  .fi-tip-left .fi-tip {{ right: auto; left: -8px; }}            /* for an icon near the left edge */
  .fi-info:hover .fi-tip, .fi-info:focus .fi-tip {{ visibility: visible; opacity: 1; }}

  /* Overview: number cards */
  .fi-kpi-grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 1rem; align-items: stretch; margin-bottom: 0.6rem; }}
  .fi-kpi {{ height: 100%; box-sizing: border-box; }}
  .fi-kpi-label {{ font-size: 0.85rem; color: var(--muted); font-weight: 500; }}
  .fi-kpi-value {{ font-size: 1.9rem; font-weight: 700; color: var(--text); margin: 0.25rem 0 0.35rem 0; line-height: 1.15; }}
  .fi-kpi-value.fi-kpi-word {{ font-size: 1.3rem; }}
  .fi-kpi-sub {{ font-size: 0.8rem; color: var(--muted); line-height: 1.4; }}
  .fi-kpi-note {{ font-size: 0.78rem; color: var(--text); margin-top: 0.45rem; padding-top: 0.45rem;
                  border-top: 1px solid var(--border); line-height: 1.4; }}

  /* Overview: chart titles and captions */
  .fi-chart-title {{ font-size: 1rem; font-weight: 600; color: var(--text); }}
  .fi-chart-title-pad {{ height: {TOUCH_TARGET + 16}px; }}   /* same height as the horizon buttons on the left */
  .fi-caption {{ font-size: 0.8rem; color: var(--muted); margin-top: -0.4rem; }}
  .fi-section-title {{ font-size: 1rem; font-weight: 600; color: var(--text); margin-bottom: 0.6rem; }}
  .fi-body {{ font-size: 0.92rem; color: var(--text); line-height: 1.55; margin: 0 0 0.6rem 0; }}
  .fi-note {{ font-size: 0.8rem; color: var(--muted); line-height: 1.45; margin: 0.6rem 0 0 0; }}
  .stApp p.fi-note {{ font-size: 0.85rem !important; color: var(--muted) !important; line-height: 1.45; }}

  /* Overview: bottom row when the food price cards are hidden (dashboard_settings.SHOW_FOOD_PRICES = False).
     Two cards of equal width and equal height, lined up under the two charts; one below the other on phones. */
  .fi-bottom-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; align-items: stretch; }}
  .fi-bottom-grid > .fi-card {{ height: 100%; box-sizing: border-box; }}
  @media (max-width: 760px) {{ .fi-bottom-grid {{ grid-template-columns: 1fr; }} }}

  /* Overview: food price cards with tiny graphs */
  .fi-price-grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.6rem; }}
  .fi-price {{ padding: 0.75rem 0.85rem; }}
  .fi-price-label {{ font-size: 0.9rem; font-weight: 600; color: var(--text); }}
  .fi-price-item {{ font-size: 0.75rem; color: var(--muted); min-height: 2.7em; line-height: 1.35;
                    display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }}
  .fi-spark {{ display: block; width: 100%; height: 36px; margin-top: 0.45rem; }}
  .fi-price-row {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 0.4rem; margin-top: 0.3rem; }}
  .fi-price-value {{ font-size: 1.15rem; font-weight: 700; color: var(--text); margin-top: 0.35rem; white-space: nowrap; }}

  /* Overview: model table */
  .fi-table {{ width: 100%; border-collapse: collapse; font-size: 0.88rem; }}
  .fi-table th {{ text-align: right; color: var(--muted); font-weight: 500; padding: 0.35rem 0.3rem;
                  border-bottom: 1px solid var(--border); }}
  .fi-table td {{ text-align: right; color: var(--text); padding: 0.45rem 0.3rem; border-bottom: 1px solid var(--border);
                  font-variant-numeric: tabular-nums; }}
  .fi-table th:first-child, .fi-table td:first-child {{ text-align: left; }}

  /* Drop-down (select box, React Aria combobox) and its option list in the theme colours */
  [data-testid="stSelectbox"] [role="group"] {{ background: var(--card) !important; border-color: var(--border) !important;
                                               min-height: {TOUCH_TARGET}px; }}
  [data-testid="stSelectbox"] input {{ color: var(--text) !important; -webkit-text-fill-color: var(--text) !important; }}
  [data-testid="stSelectbox"] button, [data-testid="stSelectbox"] svg {{ color: var(--text) !important; }}
  [role="listbox"] {{ background: var(--card) !important; border: 1px solid var(--border) !important; }}
  [role="listbox"] [role="option"] {{ background: var(--card) !important; color: var(--text) !important; }}
  [role="listbox"] [role="option"]:hover, [role="listbox"] [role="option"][data-focused="true"],
  [role="listbox"] [role="option"][aria-selected="true"] {{ background: var(--border) !important; }}

  /* Food item prices: small-graph card headers (selected item has an accent edge) */
  .fi-small-head {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px;
                    padding: 0.65rem 0.8rem; margin-top: 0.4rem; }}
  .fi-small-selected {{ border-color: var(--accent); box-shadow: inset 0 3px 0 var(--accent); }}

  /* Collapsed section (st.expander, e.g. "Show full table"): same card style as the rest of the dashboard */
  [data-testid="stExpander"] details {{
    background: var(--card) !important; border: 1px solid var(--border) !important; border-radius: 14px !important;
  }}
  [data-testid="stExpander"] summary {{ min-height: {TOUCH_TARGET}px; display: flex; align-items: center; }}
  [data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {{ color: var(--text) !important; font-weight: 600; }}
  [data-testid="stExpander"] summary:hover, [data-testid="stExpander"] summary:hover * {{ color: var(--accent) !important; }}
  [data-testid="stExpander"] .fi-card {{ border: none; padding: 0.2rem 0.2rem 0.6rem 0.2rem; }}

  /* Model performance and About: wide results table, group rows, list */
  .fi-table-wide td, .fi-table-wide th {{ padding: 0.4rem 0.6rem; }}
  .fi-group-row td {{ text-align: left !important; font-weight: 600; color: var(--text); padding-top: 0.9rem !important;
                      border-bottom: 1px solid var(--border); }}
  .fi-row-reference td {{ color: var(--muted); font-style: italic; }}
  .fi-row-faint td {{ color: var(--muted); }}
  .fi-role {{ color: var(--muted) !important; font-size: 0.8rem; text-align: left !important; }}
  .fi-list {{ margin: 0; padding-left: 1.1rem; }}
  .fi-list li {{ font-size: 0.9rem; color: var(--text); line-height: 1.55; margin-bottom: 0.55rem; }}

  /* Footer */
  .fi-footer {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin-top: 1.2rem; padding-top: 1rem;
                border-top: 1px solid var(--border); font-size: 0.8rem; color: var(--muted); line-height: 1.5; }}
  .fi-footer b {{ display: block; color: var(--text); margin-bottom: 0.2rem; }}

  /* Sidebar menu: large touch targets */
  [data-testid="stSidebar"] [role="radiogroup"] label {{
    min-height: {TOUCH_TARGET}px; display: flex; align-items: center;
    padding: 0.25rem 0.6rem; border-radius: 10px; margin-bottom: 2px;
  }}
  [data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: var(--border); }}
  .fi-menu-title {{
    font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted);
    margin: 0.4rem 0 0.2rem 0.2rem;
  }}

  /* Disclaimer box at the bottom of the sidebar */
  .fi-disclaimer {{
    margin-top: 2rem; background: var(--bg); border: 1px solid var(--border);
    border-left: 4px solid var(--accent); border-radius: 10px; padding: 0.8rem 0.9rem;
    font-size: 0.85rem; color: var(--muted);
  }}
  .fi-disclaimer b {{ color: var(--text); display: block; margin-bottom: 0.25rem; }}

  /* Buttons and segmented controls: at least 44 px, theme colours */
  .stButton button, button[data-variant="segmented_control"] {{
    min-height: {TOUCH_TARGET}px; min-width: {TOUCH_TARGET}px;
    background: var(--card) !important; color: var(--text) !important;
    border: 1px solid var(--border) !important;
  }}
  button[data-variant="segmented_control"] {{ padding: 0 0.85rem !important; white-space: nowrap; }}
  button[data-variant="segmented_control"] p {{ color: var(--text) !important; }}
  button[data-variant="segmented_control"][data-selected="true"] {{
    background: var(--accent) !important; border-color: var(--accent) !important;
  }}
  button[data-variant="segmented_control"][data-selected="true"] p {{
    color: {c['background']} !important; font-weight: 600;
  }}

  /* Menu circles (radio buttons) in the theme colours */
  [data-testid="stRadioOption"] > div > div:first-child {{
    background: var(--card) !important; border: 2px solid var(--muted) !important;
  }}
  [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child {{
    background: var(--accent) !important; border-color: var(--accent) !important;
  }}
  [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child > div {{
    background: var(--card) !important;
  }}
  [data-testid="stRadioOption"][data-selected="true"] p {{ font-weight: 600; }}

  /* Hide Streamlit's own top-right menu and footer. The toolbar stays hidden EXCEPT the button that reopens
     the side menu (a child can be visible inside a hidden parent). */
  #MainMenu, footer, [data-testid="stToolbar"] {{ visibility: hidden; }}

  /* Side menu toggles (Streamlit's own two buttons, restyled, never removed):
     - close button at the top of the open menu (an "<<" icon), on every window width;
     - "Menu" button at the top-left of the page when the menu is closed (icon + the word Menu).
     Both at least 44 px, theme colours with good contrast, and a clear focus ring for keyboard users. */
  [data-testid="stSidebarCollapseButton"] {{ visibility: visible !important; display: block !important; }}
  [data-testid="stSidebarCollapseButton"] button {{
    min-height: {TOUCH_TARGET}px; min-width: {TOUCH_TARGET}px; border-radius: 10px !important;
    background: var(--bg) !important; border: 1px solid var(--border) !important;
  }}
  [data-testid="stSidebarCollapseButton"] button, [data-testid="stSidebarCollapseButton"] button * {{
    color: var(--text) !important;
  }}
  [data-testid="stSidebarCollapseButton"] button:hover {{ border-color: var(--accent) !important; }}
  [data-testid="stExpandSidebarButton"] {{
    visibility: visible !important; display: inline-flex !important; align-items: center; gap: 0.35rem;
    min-height: {TOUCH_TARGET}px; min-width: {TOUCH_TARGET}px; padding: 0 0.9rem !important;
    background: var(--accent) !important; color: {c['background']} !important; border: none !important;
    border-radius: 10px !important; font-weight: 600; font-size: 0.95rem; cursor: pointer;
  }}
  [data-testid="stExpandSidebarButton"] * {{ color: {c['background']} !important; }}
  [data-testid="stExpandSidebarButton"]::after {{ content: "{menu_label}"; }}
  [data-testid="stSidebarCollapseButton"] button:focus-visible, [data-testid="stExpandSidebarButton"]:focus-visible {{
    outline: 3px solid var(--text) !important; outline-offset: 2px !important;
  }}
</style>
"""
