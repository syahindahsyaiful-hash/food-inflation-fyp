"""
Plotly charts and small SVG graphs for the dashboard. Colours come from dashboard_theme.COLOURS,
text from i18n. Charts only draw what they are given; they never read or write files.
"""
import base64

import pandas as pd
import plotly.graph_objects as go

from dashboard_theme import COLOURS, FONT_STACK
from i18n import day_label, month_label, t

PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}


def _dates(months):
    """'2026-08' -> Timestamp 2026-08-01 (for the x-axis)."""
    return pd.to_datetime(pd.Series(months).astype(str) + "-01")


def _base_layout(fig, theme, height, y_title):
    c = COLOURS[theme]
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=36, b=8),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_STACK, color=c["text"], size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, bgcolor="rgba(0,0,0,0)",
                    font=dict(color=c["muted"], size=12)),
        hoverlabel=dict(bgcolor=c["card"], bordercolor=c["border"], font=dict(color=c["text"], family=FONT_STACK)),
        hovermode="x unified",
    )
    fig.update_xaxes(automargin=True, showgrid=False, linecolor=c["border"], tickcolor=c["border"], ticks="outside",
                     tickfont=dict(color=c["muted"]), dtick="M12", tickformat="%Y", tickangle=0)
    fig.update_yaxes(automargin=True, title_standoff=6, gridcolor=c["border"], zeroline=True, zerolinecolor=c["border"], zerolinewidth=1,
                     tickfont=dict(color=c["muted"]), ticksuffix="%",
                     title=dict(text=y_title, font=dict(color=c["muted"], size=12)))
    return fig


def food_chart(monthly, future, horizon, theme, lang, start, height=380):
    """
    Food inflation: actual values (from `start`), then the LSTM forecast up to the chosen horizon,
    with "same as last value" as a grey dashed line. A shaded zone marks where the forecast starts.
    """
    c = COLOURS[theme]
    actual = monthly.loc[monthly["month"] >= start, ["month", "food_yoy"]]
    last_month, last_value = actual["month"].iloc[-1], float(actual["food_yoy"].iloc[-1])
    fut = future[future["horizon_months"] <= horizon].sort_values("horizon_months")
    end = fut["target_month"].iloc[-1]

    fig = go.Figure()
    # Shaded forecast zone (from the last actual month to the chosen horizon)
    fig.add_vrect(x0=_dates([last_month])[0], x1=_dates([end])[0] + pd.Timedelta(days=20),
                  fillcolor=c["border"], opacity=0.35, line_width=0, layer="below",
                  annotation_text=t("forecast_zone", lang), annotation_position="top left",
                  annotation_font=dict(color=c["muted"], size=12))
    # Actual values
    fig.add_trace(go.Scatter(
        x=_dates(actual["month"]), y=actual["food_yoy"], name=t("legend_actual", lang),
        mode="lines", line=dict(color=c["actual"], width=2),
        customdata=[month_label(m, lang) for m in actual["month"]],
        hovertemplate="%{customdata}: %{y:.1f}%<extra>" + t("legend_actual", lang) + "</extra>"))
    # Same as last value (grey dashed, flat at the last known value)
    fig.add_trace(go.Scatter(
        x=_dates([last_month, end]), y=[last_value, last_value], name=t("legend_same_as_last", lang),
        mode="lines", line=dict(color=c["same_as_last"], width=2, dash="dash"),
        customdata=[month_label(last_month, lang), month_label(end, lang)],
        hovertemplate="%{customdata}: %{y:.1f}%<extra>" + t("legend_same_as_last", lang) + "</extra>"))
    # LSTM forecast: from the last actual value to each horizon up to the chosen one
    xs = [last_month] + list(fut["target_month"])
    ys = [last_value] + list(fut["forecast_mean"])
    spreads = [0.0] + list(fut["forecast_std"])
    labels = [month_label(m, lang) for m in xs]
    hover = [f"{lab}: {y:.1f}%" + ("" if i == 0 else f" ({t('hover_spread', lang, spread=f'{s:.1f}')})")
             for i, (lab, y, s) in enumerate(zip(labels, ys, spreads))]
    fig.add_trace(go.Scatter(
        x=_dates(xs), y=ys, name=t("legend_forecast", lang), mode="lines+markers",
        line=dict(color=c["forecast"], width=2),
        marker=dict(size=[0] + [8] * (len(xs) - 2) + [11], color=c["forecast"],
                    line=dict(color=c["background"], width=2)),
        error_y=dict(type="data", array=spreads, color=c["forecast"], thickness=1.2, width=4),
        customdata=hover, hovertemplate="%{customdata}<extra>" + t("legend_forecast", lang) + "</extra>"))
    _base_layout(fig, theme, height, t("axis_percent", lang))
    fig.update_xaxes(range=[_dates([start])[0] - pd.Timedelta(days=10), _dates([end])[0] + pd.Timedelta(days=25)])
    return fig


def factors_chart(factors, theme, lang, start, height=380):
    """12-month changes of FAO (blue) and PPI food manufacturing (purple), on one shared scale."""
    c = COLOURS[theme]
    f = factors[factors["month"] >= start]
    x, labels = _dates(f["month"]), [month_label(m, lang) for m in f["month"]]
    fig = go.Figure()
    for col, name, colour in [("fao", t("legend_fao", lang), c["fao"]),
                              ("ppi", t("legend_ppi", lang, name=t("ppi_food_mfg_name", lang)), c["ppi"])]:
        fig.add_trace(go.Scatter(x=x, y=f[col], name=name, mode="lines", line=dict(color=colour, width=2),
                                 customdata=labels, hovertemplate="%{customdata}: %{y:+.1f}%<extra>" + name + "</extra>"))
    return _base_layout(fig, theme, height, t("axis_percent_12m", lang))


FUEL_SPLIT_DATE = "2025-09-30"   # RON95 price split (docs/data_notes.md)


def fuel_price_chart(fuel, theme, lang, start="2024-01-01", height=330):
    """
    Weekly RON95 price in RM per litre ("also tested", faint). A dashed line marks 30 Sep 2025, when the price
    series changed; the two new RON95 prices (BUDI 95 and SKPS) are thin lines from that date.
    """
    c = COLOURS[theme]
    fuel = fuel[fuel["date"] >= start]          # from Jan 2024, so the split and the thin lines are clear
    x = pd.to_datetime(fuel["date"])
    labels = [day_label(d, lang) for d in fuel["date"]]
    fig = go.Figure()
    for col, key, width, dash in [("ron95", "legend_ron95_general", 2, "solid"),
                                  ("ron95_budi95", "legend_ron95_budi95", 1.2, "dot"),
                                  ("ron95_skps", "legend_ron95_skps", 1.2, "dash")]:
        name = t(key, lang)
        fig.add_trace(go.Scatter(x=x, y=fuel[col], name=name, mode="lines", connectgaps=False,
                                 line=dict(color=c["fuel_usd"], width=width, dash=dash), customdata=labels,
                                 hovertemplate="%{customdata}: RM %{y:.2f}<extra>" + name + "</extra>"))
    split = pd.Timestamp(FUEL_SPLIT_DATE)
    fig.add_vline(x=split, line=dict(color=c["muted"], width=1.5, dash="dash"))
    fig.add_annotation(x=split, y=1, yref="paper", text=t("fuel_series_changed", lang), showarrow=False,
                       xanchor="right", yanchor="top", xshift=-6, font=dict(color=c["muted"], size=12))
    _base_layout(fig, theme, height, t("axis_rm_litre", lang))
    fig.update_yaxes(ticksuffix="", tickprefix="RM ", zeroline=False)
    fig.update_xaxes(dtick="M6", tickformat="%Y-%m")
    fig.update_layout(hovermode="closest")
    return fig


def usd_chart(monthly, theme, lang, height=330):
    """Monthly average USD/MYR exchange rate (RM per 1 USD), "also tested", faint."""
    c = COLOURS[theme]
    name = t("legend_usd", lang)
    fig = go.Figure(go.Scatter(
        x=_dates(monthly["month"]), y=monthly["usd_mean"], name=name, mode="lines",
        line=dict(color=c["fuel_usd"], width=2), customdata=[month_label(m, lang) for m in monthly["month"]],
        hovertemplate="%{customdata}: RM %{y:.3f}<extra>" + name + "</extra>"))
    _base_layout(fig, theme, height, t("axis_rm_usd", lang))
    fig.update_yaxes(ticksuffix="", tickprefix="RM ", zeroline=False)
    fig.update_layout(showlegend=False)
    return fig


def test_chart(predictions, horizon, theme, lang, primary="+ FAO and PPI", height=420):
    """
    Test months for one horizon: actual values, the primary LSTM forecast (mean of the 5 runs, with a shaded band of
    mean +- spread) and "same as last value". All from outputs/final_test_predictions.csv.
    """
    c = COLOURS[theme]
    p = predictions[predictions["horizon_months"] == horizon]
    sal = p[p["inputs"] == "Same as last value"].sort_values("target_month")
    lstm = (p[p["inputs"] == primary].groupby("target_month")["forecast"]
            .agg(mean="mean", spread=lambda s: s.std(ddof=0)).reset_index().sort_values("target_month"))
    x_sal, x_lstm = _dates(sal["target_month"]), _dates(lstm["target_month"])
    labels = [month_label(m, lang) for m in lstm["target_month"]]
    fig = go.Figure()
    # Shaded band: mean +- spread across the 5 training runs
    fig.add_trace(go.Scatter(x=list(x_lstm) + list(x_lstm[::-1]),
                             y=list(lstm["mean"] + lstm["spread"]) + list((lstm["mean"] - lstm["spread"])[::-1]),
                             fill="toself", fillcolor=c["forecast"], opacity=0.18, line=dict(width=0),
                             name=t("legend_spread_band", lang), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=x_sal, y=sal["actual"], name=t("legend_actual", lang), mode="lines+markers",
                             line=dict(color=c["actual"], width=2), marker=dict(size=6),
                             customdata=[month_label(m, lang) for m in sal["target_month"]],
                             hovertemplate="%{customdata}: %{y:.1f}%<extra>" + t("legend_actual", lang) + "</extra>"))
    fig.add_trace(go.Scatter(x=x_sal, y=sal["forecast"], name=t("legend_same_as_last", lang), mode="lines",
                             line=dict(color=c["same_as_last"], width=2, dash="dash"),
                             customdata=[month_label(m, lang) for m in sal["target_month"]],
                             hovertemplate="%{customdata}: %{y:.1f}%<extra>" + t("legend_same_as_last", lang) + "</extra>"))
    hover = [f"{lab}: {m:.2f}% ({t('hover_spread', lang, spread=f'{s:.2f}')})"
             for lab, m, s in zip(labels, lstm["mean"], lstm["spread"])]
    fig.add_trace(go.Scatter(x=x_lstm, y=lstm["mean"], name=t("legend_forecast_primary", lang), mode="lines+markers",
                             line=dict(color=c["forecast"], width=2), marker=dict(size=6), customdata=hover,
                             hovertemplate="%{customdata}<extra>" + t("legend_forecast_primary", lang) + "</extra>"))
    _base_layout(fig, theme, height, t("axis_percent", lang))
    fig.update_xaxes(dtick="M3", tickformat="%Y-%m")
    return fig


# Error-by-horizon chart: drawn in this order (background lines first, the reference line last = on top).
# (name in outputs/final_test_results.csv, text key, style)
ERROR_LINES = [
    ("+ FAO", "set_fao", "background-diamond"),
    ("+ PPI (12-month changes)", "set_ppi", "background-x"),
    ("+ fuel and USD", "set_fuel_usd", "background-star"),
    ("Food inflation only", "set_food_only", "food"),
    ("+ FAO and PPI", "model_primary", "primary"),
    ("Same as last value", "model_same_as_last", "reference"),
]
LSTM_BLUE = {"dark": "#62A8F5", "light": "#2F6DB5"}


def error_by_horizon_chart(results, metric, theme, lang, height=460):
    """
    Test error of every model by forecast horizon (one line per model), from outputs/final_test_results.csv, the
    same file as the full table. metric = "MAE", "RMSE" or "MAPE". LSTM lines get +- spread (5 training runs) bars.
    The hover says how much better or worse each LSTM point is than "same as last value", using the rounded
    numbers the table shows (3 decimals; 1 for MAPE).
    """
    c = COLOURS[theme]
    digits = 1 if metric == "MAPE" else 3
    horizons = sorted(results["horizon_months"].unique())
    x = [t("horizon_button", lang, horizon=h) for h in horizons]
    by = {name: results[results["inputs"] == name].set_index("horizon_months").loc[horizons]
          for name, _, _ in ERROR_LINES}
    ref = by["Same as last value"][f"{metric}_mean"].round(digits)

    fig = go.Figure()
    for name, key, style in ERROR_LINES:
        mean = by[name][f"{metric}_mean"].round(digits)
        spread = by[name][f"{metric}_std"].round(digits)
        label = t(key, lang)
        if name == "+ fuel and USD":                       # honesty rule: fuel and USD always labelled "also tested"
            label = f"{label} ({t('also_tested', lang)})"
        if style == "reference":
            line = dict(color=c["muted"], width=3.5, dash="dash")
            marker = dict(symbol="circle", size=9, color=c["muted"])
            error_y = None
            hover = [f"<b>{label}</b><br>{xx}: {m:.{digits}f}" for xx, m in zip(x, mean)]
        else:
            if style == "primary":
                colour, line, marker = c["forecast"], dict(width=3.2), dict(symbol="square", size=10)
            elif style == "food":
                colour, line, marker = LSTM_BLUE[theme], dict(width=3.2), dict(symbol="triangle-up", size=11)
            else:
                colour = c["fuel_usd"]
                line, marker = dict(width=1.4), dict(symbol=style.split("-")[1], size=8)
            line["color"] = colour
            marker["color"] = colour
            error_y = dict(type="data", array=list(spread), visible=True, color=colour,
                           thickness=1.4 if style in ("primary", "food") else 1, width=5)
            hover = []
            for xx, m, s, r in zip(x, mean, spread, ref):
                diff = round(m - r, digits)
                if diff > 0:
                    compare = t("hover_worse", lang, diff=f"{diff:.{digits}f}")
                elif diff < 0:
                    compare = t("hover_better", lang, diff=f"{-diff:.{digits}f}")
                else:
                    compare = t("hover_equal", lang)
                hover.append(f"<b>{label}</b><br>{xx}: {m:.{digits}f} ± {s:.{digits}f}<br>{compare}")
        fig.add_trace(go.Scatter(
            x=x, y=list(mean), name=label, mode="lines+markers", line=line, marker=marker, error_y=error_y,
            opacity=0.8 if style.startswith("background") else 1.0, customdata=hover,
            hovertemplate="%{customdata}<extra></extra>"))

    _base_layout(fig, theme, height, t("axis_error", lang))
    fig.update_layout(hovermode="closest", margin=dict(l=8, r=8, t=16, b=8),
                      legend=dict(orientation="h", yanchor="top", y=-0.2, x=0, xanchor="left",
                                  font=dict(color=c["text"], size=12), itemclick="toggle", itemdoubleclick="toggleothers"))
    fig.update_xaxes(type="category", dtick=None, tickformat=None, ticks="", showgrid=False,
                     title=dict(text=t("horizon_label", lang), font=dict(color=c["muted"], size=12)),
                     tickfont=dict(color=c["text"], size=12))
    fig.update_yaxes(ticksuffix="", rangemode="tozero", zeroline=False)
    return fig


def price_chart(series, theme, lang, partial_month, small=False, height=420):
    """
    Monthly median price of one PriceCatcher item (RM). `series` has month, shown_median, n_prices.
    Months with fewer than 10 prices (shown_median empty) are gaps in the line. The partial month is drawn
    separately: a dashed step from the last full month and an open marker labelled "partial".
    """
    c = COLOURS[theme]
    series = series.sort_values("month")
    full = series[series["month"] != partial_month]
    part = series[series["month"] == partial_month]
    fig = go.Figure()
    hover = [f"{month_label(m, lang)}: RM {v:.2f} ({t('hover_n_prices', lang, n=f'{n:,}')})" if pd.notna(v)
             else f"{month_label(m, lang)}: -" for m, v, n in zip(full["month"], full["shown_median"], full["n_prices"])]
    fig.add_trace(go.Scatter(
        x=_dates(full["month"]), y=full["shown_median"], mode="lines+markers" if not small else "lines",
        connectgaps=False, line=dict(color=c["actual"], width=2 if not small else 1.6),
        marker=dict(size=5, color=c["actual"]), customdata=hover, hovertemplate="%{customdata}<extra></extra>",
        showlegend=False))
    if len(part) and pd.notna(part["shown_median"].iloc[0]):
        last_full = full.dropna(subset=["shown_median"]).iloc[-1]
        p = part.iloc[0]
        label = f"{month_label(p['month'], lang)}: RM {p['shown_median']:.2f} ({t('partial_marker', lang)}, " \
                f"{t('hover_n_prices', lang, n=f'{p.n_prices:,}')})"
        fig.add_trace(go.Scatter(
            x=_dates([last_full["month"], p["month"]]), y=[last_full["shown_median"], p["shown_median"]],
            mode="lines+markers", line=dict(color=c["muted"], width=1.6, dash="dot"),
            marker=dict(size=[0, 9 if not small else 7], color=c["card"], line=dict(color=c["actual"], width=2)),
            customdata=["", label], hovertemplate="%{customdata}<extra></extra>", showlegend=False))
        if not small:
            fig.add_annotation(x=_dates([p["month"]])[0], y=p["shown_median"], text=t("partial_marker", lang),
                               showarrow=False, yshift=16, font=dict(color=c["muted"], size=12))
    if small:
        fig.update_layout(height=110, margin=dict(l=4, r=4, t=4, b=4), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", hovermode="closest",
                          hoverlabel=dict(bgcolor=c["card"], bordercolor=c["border"],
                                          font=dict(color=c["text"], family=FONT_STACK, size=12)))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(visible=False)
        return fig
    _base_layout(fig, theme, height, t("axis_rm", lang))
    fig.update_yaxes(ticksuffix="", tickprefix="RM ", zeroline=False)
    fig.update_layout(hovermode="closest")
    if series["month"].nunique() <= 30:
        fig.update_xaxes(dtick="M3", tickformat="%Y-%m")
    return fig


def sparkline_svg(values, theme, width=120, height=36):
    """A tiny line graph (SVG inside an <img>, because Streamlit removes inline <svg>), dot on the last value."""
    c = COLOURS[theme]
    v = [float(x) for x in values if pd.notna(x)]
    if len(v) < 2:
        return ""
    lo, hi = min(v), max(v)
    span = (hi - lo) or 1.0
    step = (width - 8) / (len(v) - 1)
    pts = [(4 + i * step, height - 4 - (y - lo) / span * (height - 8)) for i, y in enumerate(v)]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    lx, ly = pts[-1]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" preserveAspectRatio="none">'
            f'<polyline points="{path}" fill="none" stroke="{c["actual"]}" stroke-width="1.6" '
            f'stroke-linejoin="round" stroke-linecap="round"/>'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3" fill="{c["accent"]}" stroke="{c["card"]}" stroke-width="1.5"/>'
            f'</svg>')
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="fi-spark" src="data:image/svg+xml;base64,{data}" width="{width}" height="{height}" alt="">'
