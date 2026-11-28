"""Tab 1 - Overall Overview."""

import streamlit as st

from charts import area_chart, bar_chart, donut_chart, gauge_chart, line_chart, period_bar_chart, show
from config import LABELS
from data_utils import period_stats, weighted_avg
from ui import fmt, kpi_row, make_delta, section


def show_overview(current, previous, metric_col, events):
    label = LABELS[metric_col]
    now, before = period_stats(current), period_stats(previous)

    section("Key indicators")
    # icon, title, key, number format, suffix, change unit, higher is better?, change as %?
    kpis = [
        ("users", "Total Students Monitored", "students", ",.0f", "", "", None, True),
        ("heart", "Overall Well-being Index", "wellbeing", ".1f", " / 100", " pts", True, False),
        ("moon", "Avg Sleep Duration", "sleep", ".2f", " hrs", " hrs", True, False),
        ("pulse", "Avg Stress Score", "stress", ".2f", " / 10", " pts", False, False),
        ("warning", "High Stress Students", "high_stress", ".1f", "%", " pts", False, False),
        ("health", "Total Health-centre Visits", "visits", ",.0f", "", "", None, True),
        ("chat", "Total Counselling Sessions", "counselling", ",.0f", "", "", None, True),
        ("bolt", "Avg Physical Activity", "active", ".1f", "%", " pts", True, False),
    ]
    cards = []
    for icon, title, key, spec, suffix, unit, better, as_pct in kpis:
        delta, css = make_delta(now[key], before[key], unit, better, as_pct)
        cards.append((icon, title, fmt(now[key], spec, suffix), delta, css))
    kpi_row(cards)

    section("Trends and stress distribution")
    left, right = st.columns([3, 2])
    with left:
        c1, c2 = st.columns(2)
        style = c1.segmented_control("Trend style", ["Line", "Area"], default="Line", key="f_trend_style") or "Line"
        view = c2.radio("Trend view", ["Overall", "By department"], horizontal=True, key="f_trend_view")
        group = "department" if view == "By department" else None
        first, last = current["week_start"].min().date(), current["week_start"].max().date()
        dates = st.date_input("Date range", value=(first, last), min_value=first, max_value=last,
                              key=f"f_trend_dates_{first}_{last}")
        data = current
        if len(dates) == 2:
            data = current[(current["week_start"].dt.date >= dates[0]) & (current["week_start"].dt.date <= dates[1])]
        if data.empty:
            st.warning("No records in this date range.")
        elif style == "Area":
            window = st.select_slider("Smoothing (weeks)", options=[1, 2, 3, 4, 6, 8], value=1, key="f_trend_window")
            show(area_chart(data.assign(overall="All students"), group or "overall", metric_col, window,
                            f"Weekly trend: {label}", events))
        else:
            show(line_chart(data, metric_col, f"Weekly trend: {label}", group, events))
    with right:
        show(donut_chart(current))

    section("Department comparison")
    left, right = st.columns(2)
    with left:
        show(bar_chart(current, "department", metric_col, f"Department comparison: {label}"))
    with right:
        if previous.empty:
            show(gauge_chart(weighted_avg(current, "wellbeing_index"), "Overall well-being index"))
        else:
            show(period_bar_chart(current, previous, "department", metric_col,
                                  f"Previous vs current period: {label}"))
