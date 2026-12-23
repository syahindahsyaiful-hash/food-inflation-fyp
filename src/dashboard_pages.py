"""
Food inflation trend and FAO and PPI factors pages (spec: "Other pages"). Uses only the tables from
dashboard_data.load_all().

Shown data and where it comes from:
  - Food inflation since Apr 2017          -> data/clean/merged_all_monthly.csv (food_yoy)
  - Forecast and same as last value        -> outputs/future_forecasts.csv
  - FAO and PPI 12-month changes           -> data/clean/merged_all_monthly.csv (fao_all_12m, ppi_food_mfg_12m)
  - RON95 weekly prices (also tested)      -> data/clean/fuel_weekly_dashboard.csv (07d_fuel_weekly_for_dashboard.py)
  - USD/MYR monthly average (also tested)  -> data/clean/merged_all_monthly.csv (usd_mean)
"""
import streamlit as st

import dashboard_charts as charts
import dashboard_data
from i18n import t

FULL_START = "2017-04"


def _title(key, lang):
    st.markdown(f'<div class="fi-chart-title">{t(key, lang)}</div>', unsafe_allow_html=True)


def _caption(text):
    st.markdown(f'<div class="fi-caption">{text}</div>', unsafe_allow_html=True)


def render_trend(tables, lang, theme):
    """Bigger version of the Overview food inflation chart, with the full history since April 2017."""
    _title("chart_food_full_title", lang)
    st.segmented_control(t("horizon_label", lang), [1, 3, 6, 9, 12], key="horizon",
                         format_func=lambda h: t("horizon_button", lang, horizon=h), label_visibility="collapsed")
    fig = charts.food_chart(tables["monthly"], tables["future"], st.session_state.horizon, theme, lang,
                            FULL_START, height=520)
    st.plotly_chart(fig, width="stretch", theme=None, config=charts.PLOTLY_CONFIG)
    _caption(t("forecast_bars_note", lang))


def render_factors(tables, lang, theme):
    """Bigger FAO and PPI chart (full history), then fuel and USD/MYR in their own small charts ("also tested")."""
    _title("chart_factors_full_title", lang)
    fig = charts.factors_chart(dashboard_data.factor_changes(tables), theme, lang, FULL_START, height=460)
    st.plotly_chart(fig, width="stretch", theme=None, config=charts.PLOTLY_CONFIG)

    left, right = st.columns(2, gap="medium")
    with left:
        _title("fuel_chart_title", lang)
        st.plotly_chart(charts.fuel_price_chart(tables["fuel_weekly"], theme, lang),
                        width="stretch", theme=None, config=charts.PLOTLY_CONFIG)
        _caption(t("fuel_note", lang))
    with right:
        _title("usd_chart_title", lang)
        st.plotly_chart(charts.usd_chart(tables["monthly"], theme, lang),
                        width="stretch", theme=None, config=charts.PLOTLY_CONFIG)
