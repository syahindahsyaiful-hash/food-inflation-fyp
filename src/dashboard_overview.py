"""
Overview page (spec: "Page: Overview"). Uses only the tables from dashboard_data.load_all().

Shown numbers and where they come from:
  - Latest forecast, spread, direction        -> outputs/future_forecasts.csv (chosen horizon)
  - "No clear change" rule (test MAE)         -> outputs/future_forecasts.csv column primary_test_MAE,
                                                 which was copied from outputs/final_test_results.csv
  - FAO index, PPI food manufacturing (+12m)  -> data/clean/merged_all_monthly.csv (last month)
  - Model error on test months (both models)  -> outputs/final_test_results.csv
  - Food prices (hidden since 3 Dec 2026)     -> data/clean/pricecatcher_monthly_medians.csv (shown_median)
                                                 shown only if dashboard_settings.SHOW_FOOD_PRICES is True
"""
import html

import streamlit as st

import dashboard_charts as charts
import dashboard_data
import dashboard_settings
from i18n import CARDS, TOOLTIPS, UNITS, ahead, month_label, t

PRIMARY = "+ FAO and PPI"
SAME_AS_LAST = "Same as last value"
CHART_START = "2023-09"          # charts show the last 36 actual months (Sep 2023 - Aug 2026)
CARD_ORDER = ["Rice", "Chicken", "Eggs", "Cooking oil", "Fish", "Vegetables"]
SPARK_MONTHS = 24
DIRECTION_KEY = {"Up": "direction_up", "Down": "direction_down", "Stable": "direction_no_clear_change"}
DIRECTION_ARROW = {"Up": "&#8599;", "Down": "&#8600;", "Stable": "&#8594;"}   # neutral arrows, not colours


def _info(key, lang, name, corner=False, left=False):
    """Small "i" icon with a tooltip (text from i18n.TOOLTIPS). Shows on hover, and on tap or keyboard focus."""
    cls = "fi-info" + (" fi-info-corner" if corner else "") + (" fi-tip-left" if left else "")
    label = html.escape(t("info_label", lang, name=name), quote=True)
    return (f'<span class="{cls}" tabindex="0" role="button" aria-label="{label}" aria-describedby="fi-tip-{key}">i'
            f'<span class="fi-tip" role="tooltip" id="fi-tip-{key}">{html.escape(TOOLTIPS[lang][key])}</span></span>')


def _kpi(label, value, sub_lines, note=None, word=False, info=""):
    subs = "".join(f'<div class="fi-kpi-sub">{s}</div>' for s in sub_lines if s)
    note_html = f'<div class="fi-kpi-note">{note}</div>' if note else ""
    return (f'<div class="fi-card fi-kpi">{info}<div class="fi-kpi-label">{label}</div>'
            f'<div class="fi-kpi-value{" fi-kpi-word" if word else ""}">{value}</div>{subs}{note_html}</div>')


def _signed(x, digits=1):
    return f"{x:+.{digits}f}"


def render(tables, lang, theme):
    monthly, future, test = tables["monthly"], tables["future"], tables["test_results"]
    horizon = st.session_state.horizon
    fc = future[future["horizon_months"] == horizon].iloc[0]
    last_month = monthly["month"].iloc[-1]
    last_value = float(monthly["food_yoy"].iloc[-1])
    latest = monthly.iloc[-1]
    test_h = test[test["horizon_months"] == horizon].set_index("inputs")
    target = month_label(fc["target_month"], lang)
    direction = fc["direction"]

    # ---- 1. Five number cards (one grid, so all cards have the same height in both languages) ----
    cards = [
        _kpi(t("card_latest_forecast", lang), f"{fc['forecast_mean']:.1f}%",
             [t("card_latest_forecast_sub", lang, month=target, ahead=ahead(horizon, lang)),
              t("card_forecast_spread", lang, spread=f"{fc['forecast_std']:.1f}")],
             info=_info("latest_forecast", lang, t("card_latest_forecast", lang), corner=True, left=True)),
        _kpi(t("card_direction", lang), f'{DIRECTION_ARROW[direction]} {t(DIRECTION_KEY[direction], lang)}',
             [t("card_direction_sub", lang, month=month_label(last_month, lang), value=f"{last_value:.1f}")],
             note=t("direction_note", lang) if direction == "Stable" else None, word=True,
             info=_info("direction", lang, t("card_direction", lang), corner=True)),
        _kpi(t("card_fao", lang), f"{latest['fao_all']:.1f}",
             [t("card_fao_sub", lang, month=month_label(last_month, lang)),
              t("change_12m", lang, value=_signed(latest["fao_all_12m"]))],
             info=_info("fao", lang, t("card_fao", lang), corner=True)),
        _kpi(t("card_ppi", lang), f"{latest['ppi_food_mfg']:.1f}",
             [t("card_ppi_sub", lang, month=month_label(last_month, lang)),
              t("change_12m", lang, value=_signed(latest["ppi_food_mfg_12m"]))],
             info=_info("ppi", lang, t("card_ppi", lang), corner=True)),
        _kpi(t("card_test_mae", lang), f"{test_h.loc[PRIMARY, 'MAE_mean']:.3f}",
             [t("card_test_mae_sub", lang, ahead=ahead(horizon, lang)) + " · " + t("unit_points", lang),
              t("card_test_mae_compare", lang, value=f"{test_h.loc[SAME_AS_LAST, 'MAE_mean']:.3f}")],
             info=_info("test_mae", lang, t("card_test_mae", lang), corner=True)),
    ]
    st.html(f'<div class="fi-kpi-grid">{"".join(cards)}</div>')

    # ---- 2 + 3. Charts ------------------------------------------------------------------------
    left, right = st.columns(2, gap="medium")
    with left:
        st.html(f'<div class="fi-chart-title fi-title-row"><span>{t("chart_food_title", lang)}</span>'
                f'{_info("food_chart", lang, t("chart_food_title", lang))}</div>')
        st.segmented_control(t("horizon_label", lang), [1, 3, 6, 9, 12], key="horizon",
                             format_func=lambda h: t("horizon_button", lang, horizon=h),
                             label_visibility="collapsed")
        st.plotly_chart(charts.food_chart(monthly, future, horizon, theme, lang, CHART_START),
                        width="stretch", theme=None, config=charts.PLOTLY_CONFIG)
        st.markdown(f'<div class="fi-caption">{t("forecast_bars_note", lang)}</div>', unsafe_allow_html=True)
    with right:
        st.html(f'<div class="fi-chart-title fi-title-row"><span>{t("chart_factors_title", lang)}</span>'
                f'{_info("factors_chart", lang, t("chart_factors_title", lang))}</div>'
                f'<div class="fi-chart-title-pad"></div>')
        st.plotly_chart(charts.factors_chart(dashboard_data.factor_changes(tables), theme, lang, CHART_START),
                        width="stretch", theme=None, config=charts.PLOTLY_CONFIG)

    # ---- 4. Bottom row: (food prices,) model table, early awareness summary ----------------------
    key = {"Up": "summary_up", "Down": "summary_down", "Stable": "summary_no_clear_change"}[direction]
    summary = (f'<div class="fi-card fi-tip-card">{_info("summary", lang, t("summary_title", lang), corner=True)}'
               f'<div class="fi-section-title">{t("summary_title", lang)}</div>'
               f'<p class="fi-body">{t("summary_text", lang, last=f"{last_value:.1f}", month=month_label(last_month, lang), forecast=f"{fc["forecast_mean"]:.1f}", target=target, ahead=ahead(horizon, lang))}</p>'
               f'<p class="fi-body">{t(key, lang)}</p></div>')
    if dashboard_settings.SHOW_FOOD_PRICES:      # original layout: price cards | model table | summary
        a, b, c = st.columns([2.2, 1.6, 1.2], gap="medium")
        with a:
            st.html(_price_cards(tables, lang, theme))
        with b:
            st.html(_model_table(test_h, horizon, lang))
        with c:
            st.html(summary)
    else:                                         # price cards hidden: two equal cards under the two charts
        st.html(f'<div class="fi-bottom-grid">{_model_table(test_h, horizon, lang)}{summary}</div>')

    # ---- 5. Footer -------------------------------------------------------------------------------
    st.html(f'<div class="fi-footer"><div><b>{t("footer_sources_title", lang)}</b>{t("footer_sources", lang)}</div>'
            f'<div><b>{t("footer_model_title", lang)}</b>{t("footer_model", lang)}</div></div>')


def _price_cards(tables, lang, theme):
    prices, items = tables["prices"], tables["price_items"]
    month = dashboard_data.latest_full_price_month(tables)
    cards = items[items["card"].notna()].set_index("card").loc[CARD_ORDER]
    html = [f'<div class="fi-section-title fi-title-row"><span>{t("prices_cards_title", lang)}</span>'
            f'{_info("food_prices", lang, t("prices_cards_title", lang))}</div><div class="fi-price-grid">']
    for card, item in cards.iterrows():
        series = prices[(prices["item_code"] == item["item_code"]) & (prices["month"] <= month)].sort_values("month")
        value = series.loc[series["month"] == month, "shown_median"].iloc[0]
        name = item["name_bm"] if lang == "BM" else item["name_en"]
        unit = UNITS[lang][item["unit"]]
        html.append(
            f'<div class="fi-card fi-price"><div class="fi-price-label">{CARDS[lang][card]}</div>'
            f'<div class="fi-price-item">{name}</div>'
            f'<div class="fi-price-value">RM {value:.2f}</div>'
            f'<div class="fi-kpi-sub">{t("price_per", lang, unit=unit, month=month_label(month, lang))}</div>'
            f'{charts.sparkline_svg(series["shown_median"].tail(SPARK_MONTHS), theme)}</div>')
    html.append("</div>")
    return "".join(html)


def _model_table(test_h, horizon, lang):
    rows = [(t("model_primary", lang), test_h.loc[PRIMARY]), (t("model_same_as_last", lang), test_h.loc[SAME_AS_LAST])]
    body = "".join(f'<tr><td>{name}</td><td>{r["MAE_mean"]:.3f}</td><td>{r["RMSE_mean"]:.3f}</td>'
                   f'<td>{r["MAPE_mean"]:.1f}</td></tr>' for name, r in rows)
    title = t("performance_table_title", lang, ahead=ahead(horizon, lang))
    return (f'<div class="fi-card fi-tip-card">{_info("error_table", lang, title, corner=True)}'
            f'<div class="fi-section-title">{title}</div>'
            f'<table class="fi-table"><thead><tr><th>{t("col_model", lang)}</th><th>{t("col_mae", lang)}</th>'
            f'<th>{t("col_rmse", lang)}</th><th>{t("col_mape", lang)}</th></tr></thead><tbody>{body}</tbody></table>'
            f'<p class="fi-note">{t("performance_note", lang)}</p>'
            f'<p class="fi-note">{t("performance_result", lang)}</p></div>')
