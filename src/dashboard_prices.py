"""
Food item prices page (PriceCatcher; spec: "Page: Food item prices"). Graphs only: no forecast and no
comparison numbers. Uses only the tables from dashboard_data.load_all().

Shown data and where it comes from:
  - Item list, groups, English/Malay names, units -> reference/pricecatcher_items.csv
  - Monthly median prices (gaps when < 10 prices)  -> data/clean/pricecatcher_monthly_medians.csv
                                                      (columns shown_median, n_prices, partial)
  - "data up to 24 Sep 2026" for the partial month -> data/clean/pricecatcher_file_records.csv (last_date)
"""
import streamlit as st

import dashboard_charts as charts
import dashboard_data
from i18n import CARDS, GROUPS, UNITS, day_label, month_label, t

CARD_ORDER = ["Rice", "Chicken", "Eggs", "Cooking oil", "Fish", "Vegetables"]
GROUP_ORDER = ["Fresh food", "Dry goods", "Packaged goods", "Drinks", "Milk and baby products"]
RANGES = ["24", "all"]
LAST_24 = 24


def _item_name(item, lang):
    """Malay name for the 6 card items in BM, English otherwise (spec)."""
    if lang == "BM" and isinstance(item["name_bm"], str):
        return item["name_bm"]
    return item["name_en"]


def _select(code):
    """Callback for a card's Show button: put that item in the big graph."""
    st.session_state.price_item = code


def render(tables, lang, theme):
    items = tables["price_items"].copy()
    prices = tables["prices"]
    partial_month, partial_day = dashboard_data.partial_price_month(tables)
    items["group_rank"] = items["group_en"].map({g: i for i, g in enumerate(GROUP_ORDER)})
    items = items.sort_values(["group_rank", "item_code"], kind="stable")
    by_code = items.set_index("item_code")
    cards = items[items["card"].notna()].set_index("card").loc[CARD_ORDER]

    st.markdown(f'<div class="fi-chart-title">{t("prices_title", lang)}</div>'
                f'<p class="fi-note" style="margin-top:0.2rem">{t("prices_intro", lang)}</p>', unsafe_allow_html=True)

    # ---- Controls: item drop-down (grouped) and time range ------------------------------------
    left, right = st.columns([3, 2], vertical_alignment="bottom")
    with left:
        st.selectbox(t("prices_item", lang), list(items["item_code"]), key="price_item",
                     format_func=lambda code: f"{GROUPS[lang][by_code.loc[code, 'group_en']]} · "
                                              f"{_item_name(by_code.loc[code], lang)}")
    with right:
        st.segmented_control(t("prices_range", lang), RANGES, key="price_range",
                             format_func=lambda r: t("range_24" if r == "24" else "range_all", lang))

    months = sorted(prices["month"].unique())
    shown_months = months[-LAST_24:] if st.session_state.price_range == "24" else months

    # ---- One big graph for the chosen item ---------------------------------------------------------
    item = by_code.loc[st.session_state.price_item]
    unit = UNITS[lang][item["unit"]]
    series = prices[(prices["item_code"] == st.session_state.price_item) & prices["month"].isin(shown_months)]
    st.markdown(f'<div class="fi-chart-title" style="margin-top:0.6rem">'
                f'{t("prices_big_title", lang, item=_item_name(item, lang), unit=unit)}</div>', unsafe_allow_html=True)
    st.plotly_chart(charts.price_chart(series, theme, lang, partial_month), width="stretch", theme=None,
                    config=charts.PLOTLY_CONFIG, key="price_big")
    st.markdown(f'<div class="fi-caption">{t("prices_partial", lang, month=month_label(partial_month, lang), day=day_label(partial_day, lang))} '
                f'{t("prices_missing", lang)}</div>', unsafe_allow_html=True)

    # ---- Six small graphs (the six key items), each with a Show button ----------------------------
    st.markdown(f'<div class="fi-chart-title" style="margin-top:1.2rem">{t("prices_small_title", lang)}</div>'
                f'<p class="fi-note" style="margin-top:0.2rem">{t("prices_click_hint", lang)}</p>', unsafe_allow_html=True)
    for row in (CARD_ORDER[:3], CARD_ORDER[3:]):
        cols = st.columns(3, gap="small")
        for col, card in zip(cols, row):
            it = cards.loc[card]
            s = prices[(prices["item_code"] == it["item_code"]) & prices["month"].isin(shown_months)]
            selected = " fi-small-selected" if it["item_code"] == st.session_state.price_item else ""
            with col:
                st.markdown(f'<div class="fi-small-head{selected}"><div class="fi-price-label">{CARDS[lang][card]}</div>'
                            f'<div class="fi-price-item">{_item_name(it, lang)}</div>'
                            f'<div class="fi-kpi-sub">RM / {UNITS[lang][it["unit"]]}</div></div>', unsafe_allow_html=True)
                st.plotly_chart(charts.price_chart(s, theme, lang, partial_month, small=True), width="stretch",
                                theme=None, config=charts.PLOTLY_CONFIG, key=f"price_small_{card}")
                st.button(t("show_button", lang), key=f"show_{card}", on_click=_select, args=(int(it["item_code"]),),
                          width="stretch")
