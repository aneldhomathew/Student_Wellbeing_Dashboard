"""Tab 4 - Department Comparison."""

import plotly.express as px
import streamlit as st

from charts import (COLOR_MAPS, bar_chart, heatmap_chart, line_chart, radar_chart,
                    show, style_fig, treemap_chart)
from config import BAD, GOOD, GROUP_OPTIONS, LABELS, WARN
from data_utils import count_students, weighted_avg, weighted_group
from ui import section


def show_departments(current, metric_col, events):
    label = LABELS[metric_col]

    section("Choose what to compare")
    options = sorted(current["department"].unique())
    chosen = st.pills("Departments (click to select)", options, selection_mode="multi", default=options,
                      key="f_dept_pills_" + "".join(options))
    data = current[current["department"].isin(chosen)] if chosen else current

    group_name = st.segmented_control("Rank by", list(GROUP_OPTIONS), default="Department",
                                      key="f_rank_by") or "Department"
    group = GROUP_OPTIONS[group_name]
    by_group = weighted_group(data, group, [metric_col])
    average, overall = weighted_avg(data, metric_col), weighted_avg(current, metric_col)
    top = by_group.loc[by_group[metric_col].idxmax()]
    a, b, c, d = st.columns(4)
    a.metric("Groups compared", len(by_group))
    b.metric("Students represented", f"{count_students(data):,}")
    c.metric(f"Average: {label.split(' (')[0]}", f"{average:.2f}", f"{average - overall:+.2f} vs all departments",
             delta_color="off")
    d.metric("Highest group", str(top[group]), f"{top[metric_col]:.2f}", delta_color="off")

    left, right = st.columns(2)
    with left:
        show(bar_chart(data, group, metric_col, f"{group_name} ranked: {label}"))
    with right:
        show(radar_chart(data, "Department profile (0-100 scale, higher is better)"))

    left, right = st.columns(2)
    with left:
        show(treemap_chart(data))
    with right:
        risk = data.groupby(["department", "risk_level"])["student_count"].sum().reset_index()
        risk["share"] = risk["student_count"] / risk.groupby("department")["student_count"].transform("sum") * 100
        fig = px.bar(risk, x="share", y="department", color="risk_level", barmode="stack", orientation="h",
                     category_orders={"risk_level": ["Low", "Medium", "High"]},
                     color_discrete_map={"Low": GOOD, "Medium": WARN, "High": BAD},
                     labels={"share": "% of student-weeks", "department": "Department"})
        show(style_fig(fig, "Share of students in Low / Medium / High risk groups"))

    section("Department vs time heatmap")
    show(heatmap_chart(data))

    section("Trend by department")
    show(line_chart(data, metric_col, f"Selected departments over time: {label}", "department", events))
