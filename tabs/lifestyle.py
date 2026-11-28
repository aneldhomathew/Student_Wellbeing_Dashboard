"""Tab 2 - Health and Lifestyle."""

import streamlit as st

from charts import bar_chart, histogram_chart, line_chart, scatter_chart, show, violin_chart
from config import EXPLORER_METRICS, LIFESTYLE, SERIES
from data_utils import weighted_avg
from ui import fmt, kpi_row, section


def show_lifestyle(current, events):
    section("Lifestyle indicators")
    avg = lambda column: weighted_avg(current, column)
    kpi_row([
        ("moon", "Avg Sleep", fmt(avg("avg_sleep_hours"), ".2f", " hrs")),
        ("eye_off", "Sleep-deprived (under 6 hrs)", fmt(avg("pct_sleep_deprived"), ".1f", "%")),
        ("bolt", "Physically Active", fmt(avg("pct_physically_active"), ".1f", "%")),
        ("steps", "Avg Daily Steps", fmt(avg("avg_steps_per_day"), ",.0f")),
        ("phone", "Avg Screen Time", fmt(avg("avg_screen_time_hrs"), ".1f", " hrs")),
        ("water", "Avg Water Intake", fmt(avg("avg_water_intake_litres"), ".2f", " L")),
        ("pulse", "Avg Exercise", fmt(avg("avg_exercise_minutes"), ".0f", " min")),
    ])

    section("Explore a lifestyle metric")
    name = st.selectbox("Lifestyle metric", list(LIFESTYLE), key="f_life")
    column = LIFESTYLE[name]
    left, right = st.columns(2)
    with left:
        show(line_chart(current, column, f"Weekly trend by department: {name}", "department", events))
    with right:
        show(bar_chart(current, "department", column, f"Department average: {name}", ",.1f"))

    section("How the values are spread")
    c1, c2 = st.columns([2, 1])
    shape = c1.segmented_control("Chart type", ["Histogram", "Violin"], default="Violin", key="f_shape") or "Violin"
    if shape == "Violin":
        points = c2.checkbox("Show every group-week point", key="f_points")
        show(violin_chart(current, "department", column, f"Violin plot by department: {name}", points))
    else:
        show(histogram_chart(current, column, f"Histogram: {name}", SERIES[0]))

    section("Relationships (bubble size = number of students)")
    left, right = st.columns(2)
    with left:
        options = [m for m in EXPLORER_METRICS if EXPLORER_METRICS[m] != "avg_stress_score"]
        x_name = st.selectbox("Compare stress with", options, index=0, key="f_xmetric")
        trend = st.toggle("Show trend lines", value=True, key="f_trend_lines")
        show(scatter_chart(current, EXPLORER_METRICS[x_name], "avg_stress_score", "department",
                           f"{x_name} vs stress", trend))
    with right:
        st.markdown("&nbsp;")
        st.markdown("&nbsp;")
        show(scatter_chart(current, "avg_screen_time_hrs", "avg_mood_score", "department",
                           "Screen time vs mood", trend))
