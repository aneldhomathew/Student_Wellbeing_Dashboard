"""Tab 3 - Mental Well-being."""

import plotly.express as px
import streamlit as st

from charts import box_chart, ranked_bar_chart, show, style_fig, violin_chart
from config import LABELS, SCORE_COLORS, SCORE_NAMES, STRESS_COLORS, STRESS_NAMES
from data_utils import weighted_avg, weighted_long
from ui import fmt, kpi_row, section

LEVELS = ["Low", "Moderate", "High"]


def show_mental(current, events):
    section("Mental well-being indicators")
    avg = lambda column: weighted_avg(current, column)
    kpi_row([
        ("pulse", "Avg Stress Score", fmt(avg("avg_stress_score"), ".2f", " / 10")),
        ("frown", "Avg Anxiety Score", fmt(avg("avg_anxiety_score"), ".2f", " / 10")),
        ("smile", "Avg Mood Score", fmt(avg("avg_mood_score"), ".2f", " / 10")),
        ("warning", "High Stress Students", fmt(avg("pct_high_stress"), ".1f", "%")),
    ])

    section("Weekly trends")
    left, right = st.columns(2)
    with left:
        scores = weighted_long(current, "week_start", SCORE_NAMES, "Score", "Average (1-10)")
        fig = px.line(scores, x="week_start", y="Average (1-10)", color="Score", markers=True,
                      color_discrete_map=SCORE_COLORS, labels={"week_start": LABELS["week_start"]})
        fig.update_traces(line_width=2, marker_size=7)
        show(style_fig(fig, "Weekly stress, anxiety and mood scores", hover="x unified", events=events))
    with right:
        levels = weighted_long(current, "week_start", STRESS_NAMES, "Stress level", "% of students")
        fig = px.area(levels, x="week_start", y="% of students", color="Stress level",
                      category_orders={"Stress level": LEVELS}, color_discrete_map=STRESS_COLORS,
                      labels={"week_start": LABELS["week_start"]})
        fig.update_yaxes(range=[0, 100])
        show(style_fig(fig, "Stress distribution over time (stacked)", hover="x unified", events=events))

    section("Academic-year comparison")
    years = sorted(current["year_label"].unique())
    left, right = st.columns(2)
    with left:
        levels = weighted_long(current, "year_label", STRESS_NAMES, "Stress level", "% of students")
        fig = px.bar(levels, x="year_label", y="% of students", color="Stress level", barmode="stack",
                     category_orders={"year_label": years, "Stress level": LEVELS},
                     color_discrete_map=STRESS_COLORS, labels={"year_label": "Academic year"})
        show(style_fig(fig, "Stress level mix by academic year"))
    with right:
        points = st.checkbox("Show every group-week point", key="f_year_points")
        show(violin_chart(current, "year_label", "avg_stress_score", "Stress spread by academic year", points))

    section("Exam pressure and high-stress programmes")
    left, right = st.columns(2)
    with left:
        show(box_chart(current, "period_type", "avg_stress_score", "Stress by period type",
                       [t for t in ["Regular", "Exam", "Fest", "Holiday"] if t in set(current["period_type"])]))
    with right:
        show(ranked_bar_chart(current, "programme", "pct_high_stress",
                              "Programmes with the most high-stress students (%)"))
