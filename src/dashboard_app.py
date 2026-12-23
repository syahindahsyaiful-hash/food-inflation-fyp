"""
Food Inflation Forecast Dashboard (Streamlit). Start it with:

    streamlit run src/dashboard_app.py

The dashboard only READS saved files (through dashboard_data.py). It never trains a model and never
touches outputs/final_test.lock. All text comes from i18n.py (EN and BM), all colours from
dashboard_theme.py.

Built so far: the skeleton (step 5), the Overview page (step 6, dashboard_overview.py) and the
Food inflation trend and FAO and PPI factors pages (step 7, dashboard_pages.py) and the Food item
prices page (step 8, dashboard_prices.py), and the Model performance and About pages
(step 9, dashboard_info.py).

Pages and parts can be hidden (not deleted) in dashboard_settings.py. Since 3 Dec 2026 the Food item
prices page and the About and disclaimer page are hidden; the sidebar disclaimer box is always shown.

Optional web-address settings (useful for screenshots):
    ?theme=light&lang=BM&page=prices&horizon=6&item=224&range=all
"""
import streamlit as st

import dashboard_data
import dashboard_info
import dashboard_overview
import dashboard_pages
import dashboard_prices
import dashboard_settings
import dashboard_theme
from i18n import ahead, month_label, t

ALL_PAGES = ["overview", "trend", "factors", "prices", "performance", "about"]
# Pages switched off in dashboard_settings.py are left out of the side menu (their code is kept).
HIDDEN_PAGES = ({"prices"} if not dashboard_settings.SHOW_FOOD_PRICES else set()) | \
               ({"about"} if not dashboard_settings.SHOW_ABOUT_PAGE else set())
PAGES = [p for p in ALL_PAGES if p not in HIDDEN_PAGES]
DEFAULT_HORIZON = 1
HORIZONS = [1, 3, 6, 9, 12]

st.set_page_config(page_title="Food Inflation Forecast Dashboard", page_icon="📈", layout="wide",
                   initial_sidebar_state="auto")   # narrow windows: menu starts closed

# ---- Settings for this visitor (theme, language, page, horizon) ------------------------
params = st.query_params
if "started" not in st.session_state:          # first visit: read the web-address settings
    st.session_state.started = True
    st.session_state.theme = "Light" if params.get("theme", "").lower() == "light" else "Dark"
    st.session_state.lang = "BM" if params.get("lang", "").upper() == "BM" else "EN"
    st.session_state.page = params.get("page") if params.get("page") in PAGES else "overview"
    h = params.get("horizon", "")
    st.session_state.horizon = int(h) if h.isdigit() and int(h) in HORIZONS else DEFAULT_HORIZON
# A segmented control can be clicked "off" (value None); then keep the default.
if st.session_state.get("theme") is None:
    st.session_state.theme = "Dark"
if st.session_state.get("lang") is None:
    st.session_state.lang = "EN"
# A hidden page (e.g. an old link with ?page=prices) opens the Overview instead.
if st.session_state.get("page") not in PAGES:
    st.session_state.page = "overview"
# The horizon buttons are only on the Overview page; keep the choice when other pages are open.
st.session_state.horizon = st.session_state.get("horizon") or DEFAULT_HORIZON

theme = st.session_state.theme.lower()
lang = st.session_state.lang
st.html(dashboard_theme.css(theme, menu_label=t("menu", lang)))   # styles only (st.html keeps <style> intact)

# ---- Data (read only) ----------------------------------------------------------------
tables = dashboard_data.load_all()
as_of = month_label(dashboard_data.data_as_of(tables), lang)

# Food item prices page: keep the chosen item and time range when other pages are open.
# Defaults: the Rice card item and the last 24 months.
if dashboard_settings.SHOW_FOOD_PRICES:
    _items = tables["price_items"]
    if "price_item" not in st.session_state:          # first visit: optional ?item=CODE&range=all in the address
        _code = params.get("item", "")
        if _code.isdigit() and int(_code) in set(_items["item_code"]):
            st.session_state.price_item = int(_code)
        if params.get("range") in ("24", "all"):
            st.session_state.price_range = params.get("range")
    st.session_state.price_item = st.session_state.get("price_item") or int(_items.loc[_items["card"] == "Rice", "item_code"].iloc[0])
    st.session_state.price_range = st.session_state.get("price_range") or "24"

# ---- Sidebar: menu + disclaimer ----------------------------------------------------------
with st.sidebar:
    st.markdown(f'<div class="fi-menu-title">{t("menu", lang)}</div>', unsafe_allow_html=True)
    st.radio(t("menu", lang), PAGES, key="page", format_func=lambda p: t(f"page_{p}", lang),
             label_visibility="collapsed")
    st.markdown(f'<div class="fi-disclaimer"><b>{t("disclaimer_title", lang)}</b>'
                f'{t("disclaimer_text", lang)}</div>', unsafe_allow_html=True)

# ---- Header -------------------------------------------------------------------------------
left, right = st.columns([5, 3], vertical_alignment="top")
with left:
    st.markdown(f'<p class="fi-title">{t("title", lang)}</p>'
                f'<p class="fi-subtitle">{t("subtitle", lang)}</p>'
                f'<div class="fi-meta">'
                f'<span class="fi-chip">{t("data_as_of", lang, month=f"<b>{as_of}</b>")}</span>'
                f'<span class="fi-chip">{t("forecast_horizon", lang, ahead=ahead(st.session_state.horizon, lang))}</span>'
                f'</div>', unsafe_allow_html=True)
with right:
    c1, c2 = st.columns(2)
    with c1:
        st.segmented_control("Theme", ["Dark", "Light"], key="theme", label_visibility="collapsed",
                             format_func=lambda v: t(f"theme_{v.lower()}", lang))
    with c2:
        st.segmented_control("Language", ["EN", "BM"], key="lang", label_visibility="collapsed")

# ---- Page -------------------------------------------------------------------------------------
page = st.session_state.page
if page == "overview":
    dashboard_overview.render(tables, lang, theme)
    st.stop()
if page == "trend":
    dashboard_pages.render_trend(tables, lang, theme)
    st.stop()
if page == "factors":
    dashboard_pages.render_factors(tables, lang, theme)
    st.stop()
if page == "prices":
    dashboard_prices.render(tables, lang, theme)
    st.stop()
if page == "performance":
    dashboard_info.render_performance(tables, lang, theme)
    st.stop()
if page == "about":
    dashboard_info.render_about(tables, lang, theme)
    st.stop()
