"""
Model performance and About pages (spec: "Other pages"). Uses only the tables from dashboard_data.load_all().
Every number is read from the files when the page is drawn (nothing is typed in by hand).

Shown numbers and where they come from:
  - Results table (MAE, RMSE, MAPE, mean and spread)   -> outputs/final_test_results.csv
  - Test chart (actual, LSTM forecasts, same as last)  -> outputs/final_test_predictions.csv
  - Near-tie in the honest note                        -> outputs/final_test_results.csv
  - Calm test period / surge (low, high, surge %)      -> data/clean/merged_all_monthly.csv (food_yoy)
  - "No clear change" table                            -> outputs/future_forecasts.csv
                                                          (expected_change, primary_test_MAE, direction)
  - Fuel quotes                                        -> i18n.FUEL_QUOTES (from data.gov.my, docs/data_notes.md)
"""
import streamlit as st

import dashboard_charts as charts
from dashboard_overview import _info   # the same "i" tooltip icon as on the Overview
from i18n import FUEL_QUOTES, ahead, t

SAME_AS_LAST = "Same as last value"
SET_ORDER = [  # (name in the results file, text key, role key)
    ("+ FAO and PPI", "model_primary", "role_primary"),
    ("Food inflation only", "set_food_only", "role_comparison"),
    ("+ FAO", "set_fao", "role_comparison"),
    ("+ PPI (12-month changes)", "set_ppi", "role_comparison"),
    ("+ fuel and USD", "set_fuel_usd", "also_tested"),
    (SAME_AS_LAST, "model_same_as_last", "role_reference"),
]
TEST_START, TEST_END = "2024-10", "2026-08"
SURGE_START, SURGE_END = "2021-10", "2022-09"      # rolling validation window 1
DIRECTION_KEY = {"Up": "direction_up", "Down": "direction_down", "Stable": "direction_no_clear_change"}


def _title(text, top="0"):
    st.markdown(f'<div class="fi-chart-title" style="margin-top:{top}">{text}</div>', unsafe_allow_html=True)


def _calm_numbers(monthly):
    """Lowest and highest food inflation in the test months, and the highest in the 2021-2022 surge window."""
    m = monthly.set_index("month")["food_yoy"]
    test = m.loc[TEST_START:TEST_END]
    return f"{test.min():.1f}", f"{test.max():.1f}", f"{m.loc[SURGE_START:SURGE_END].max():.1f}"


def _cell(mean, spread, digits):
    return f"{mean:.{digits}f}" if spread == 0 else f"{mean:.{digits}f} &plusmn; {spread:.{digits}f}"


def render_performance(tables, lang, theme):
    results, preds, monthly = tables["test_results"], tables["test_predictions"], tables["monthly"]
    _title(t("perf_page_title", lang))

    # ---- 1. Honest note (numbers filled in from the files) ---------------------------------------
    near = []
    for h, g in results.groupby("horizon_months"):
        sal = g[g["inputs"] == SAME_AS_LAST].iloc[0]
        best = g[g["inputs"] != SAME_AS_LAST].sort_values("MAE_mean").iloc[0]
        if best["MAE_mean"] < sal["MAE_mean"]:
            near.append((h, best, sal))
    assert len(near) == 1, "The honest note expects exactly one horizon where an LSTM has a smaller MAE"
    h, best, sal = near[0]
    low, high, surge = _calm_numbers(monthly)
    note = t("perf_honest_note", lang, h=h, lstm_mae=f"{best['MAE_mean']:.3f}", sal_mae=f"{sal['MAE_mean']:.3f}",
             lstm_rmse=f"{best['RMSE_mean']:.3f}", sal_rmse=f"{sal['RMSE_mean']:.3f}", low=low, high=high, surge=surge)
    st.html(f'<div class="fi-card"><div class="fi-section-title">{t("perf_honest_title", lang)}</div>'
            f'<p class="fi-body">{note}</p><p class="fi-note">{t("performance_note", lang)}</p></div>')

    # ---- 2. Chart: test forecasts vs actual vs same as last value (chosen horizon) ------------------
    _title(t("test_chart_title", lang), top="1.2rem")
    st.segmented_control(t("horizon_label", lang), [1, 3, 6, 9, 12], key="horizon",
                         format_func=lambda x: t("horizon_button", lang, horizon=x), label_visibility="collapsed")
    st.plotly_chart(charts.test_chart(preds, st.session_state.horizon, theme, lang), width="stretch", theme=None,
                    config=charts.PLOTLY_CONFIG)

    # ---- 3. Chart: error by forecast horizon (same numbers as the full table below) ------------------
    title = t("perf_table_title", lang)
    st.html(f'<div class="fi-chart-title fi-title-row" style="margin-top:1rem"><span>{title}</span>'
            f'{_info("perf_chart", lang, title)}</div>')
    if st.session_state.get("perf_metric") is None:       # default MAE (also if the button is clicked off)
        st.session_state.perf_metric = "MAE"
    st.segmented_control(t("perf_metric_label", lang), ["MAE", "RMSE", "MAPE"], key="perf_metric",
                         format_func=lambda m: t(f"metric_{m.lower()}", lang), label_visibility="collapsed")
    st.plotly_chart(charts.error_by_horizon_chart(results, st.session_state.perf_metric, theme, lang),
                    width="stretch", theme=None, config=charts.PLOTLY_CONFIG)
    st.markdown(f'<div class="fi-caption">{t("perf_chart_caption", lang)}</div>', unsafe_allow_html=True)

    # ---- 4. Full results table (unchanged), in a collapsed section -----------------------------------
    with st.expander(t("perf_table_expander", lang), expanded=False):
        rows = []
        for horizon, g in results.groupby("horizon_months"):
            g = g.set_index("inputs")
            rows.append(f'<tr class="fi-group-row"><td colspan="5">{ahead(horizon, lang)}</td></tr>')
            for name, text_key, role_key in SET_ORDER:
                r = g.loc[name]
                cls = ' class="fi-row-reference"' if name == SAME_AS_LAST else (' class="fi-row-faint"' if role_key == "also_tested" else "")
                rows.append(f'<tr{cls}><td>{t(text_key, lang)}</td><td class="fi-role">{t(role_key, lang)}</td>'
                            f'<td>{_cell(r["MAE_mean"], r["MAE_std"], 3)}</td><td>{_cell(r["RMSE_mean"], r["RMSE_std"], 3)}</td>'
                            f'<td>{_cell(r["MAPE_mean"], r["MAPE_std"], 1)}</td></tr>')
        st.html(f'<div class="fi-card"><table class="fi-table fi-table-wide"><thead><tr><th>{t("col_model", lang)}</th>'
                f'<th>{t("col_role", lang)}</th><th>{t("col_mae", lang)}</th><th>{t("col_rmse", lang)}</th>'
                f'<th>{t("col_mape", lang)}</th></tr></thead><tbody>{"".join(rows)}</tbody></table>'
                f'<p class="fi-note">{t("performance_note", lang)}</p></div>')


def render_about(tables, lang, theme):
    future, monthly = tables["future"], tables["monthly"]
    low, high, _ = _calm_numbers(monthly)
    st.markdown(f'<div class="fi-chart-title">{t("about_title", lang)}</div>', unsafe_allow_html=True)

    # Direction table from the saved future forecasts
    rows = "".join(
        f'<tr><td>{ahead(r["horizon_months"], lang)}</td><td>{r["expected_change"]:+.2f}</td>'
        f'<td>{r["primary_test_MAE"]:.3f}</td><td>{t(DIRECTION_KEY[r["direction"]], lang)}</td></tr>'
        for _, r in future.sort_values("horizon_months").iterrows())
    direction_table = (f'<table class="fi-table"><thead><tr><th>{t("col_horizon", lang)}</th><th>{t("col_expected_change", lang)}</th>'
                       f'<th>{t("col_usual_error", lang)}</th><th>{t("col_shown", lang)}</th></tr></thead><tbody>{rows}</tbody></table>')
    limits = [t("limit_small_data", lang), t("limit_calm_test", lang, low=low, high=high), t("limit_long_horizons", lang),
              t("limit_fuel", lang, q1=FUEL_QUOTES[0], q2=FUEL_QUOTES[1]), t("limit_future", lang), t("limit_prices", lang),
              t("disclaimer_text", lang)]

    left, right = st.columns(2, gap="medium")
    with left:
        st.html(f'<div class="fi-card"><div class="fi-section-title">{t("about_data_title", lang)}</div>'
                f'<p class="fi-body">{t("about_data", lang)}</p><p class="fi-body">{t("about_ppi_note", lang)}</p>'
                f'<p class="fi-note">{t("about_prices_note", lang)}</p></div>')
        st.html(f'<div class="fi-card" style="margin-top:1rem"><div class="fi-section-title">{t("about_sources_title", lang)}</div>'
                f'<p class="fi-body">{t("about_sources", lang)}</p></div>')
        st.html(f'<div class="fi-card" style="margin-top:1rem"><div class="fi-section-title">{t("about_method_title", lang)}</div>'
                f'<p class="fi-body">{t("about_method", lang)}</p></div>')
    with right:
        st.html(f'<div class="fi-card"><div class="fi-section-title">{t("about_direction_title", lang)}</div>'
                f'<p class="fi-body">{t("about_direction", lang)}</p>{direction_table}</div>')
        items = "".join(f"<li>{x}</li>" for x in limits)
        st.html(f'<div class="fi-card" style="margin-top:1rem"><div class="fi-section-title">{t("about_limits_title", lang)}</div>'
                f'<ul class="fi-list">{items}</ul></div>')
