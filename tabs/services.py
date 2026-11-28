"""Tab 5 - Health Services."""

import pandas as pd
import plotly.express as px
import streamlit as st

from charts import COLOR_MAPS, box_chart, show, stacked_area_chart, style_fig, sunburst_chart
from config import GREY, LABELS, SERIES
from data_utils import weighted_avg, weighted_group
from ui import fmt, kpi_row, section


def show_services(current, previous, campus, complaints, facilities, counselling, events):
    weeks = current["week_start"].unique()
    previous_weeks = previous["week_start"].unique()
    student_weeks = current["student_count"].sum()

    section("Health-centre and counselling overview")
    kpi_row([
        ("health", "Health-centre Visits", fmt(current["health_visits"].sum(), ",.0f")),
        ("bars", "Visits per 100 students / week", fmt(current["health_visits"].sum() / student_weeks * 100, ".1f")),
        ("chat", "Counselling Sessions", fmt(current["counselling_sessions"].sum(), ",.0f")),
        ("clock", "Avg Counselling Wait",
         fmt(weighted_avg(current, "counselling_wait_days", "counselling_sessions"), ".1f", " days")),
    ])

    section("Health-centre visits")
    left, right = st.columns(2)
    with left:
        weekly = current.groupby("week_start")["health_visits"].sum().reset_index()
        fig = px.bar(weekly, x="week_start", y="health_visits", color_discrete_sequence=[SERIES[0]],
                     labels={"week_start": LABELS["week_start"], "health_visits": "Health-centre visits"})
        show(style_fig(fig, "Weekly health-centre visits", events=events))
    with right:
        show(sunburst_chart(current, "health_visits", "Health-centre visits by campus and department"))

    section("Common health complaints and facility usage")
    left, right = st.columns(2)
    with left:
        if complaints is None:
            st.info("health_complaints.csv not found, so this chart is skipped.")
        else:
            data = complaints[complaints["week_start"].isin(weeks)]
            if campus != "All":
                data = data[data["campus"] == campus]
            if data.empty:
                st.info("No complaint data for the selected weeks.")
            else:
                summary = data.groupby(["complaint_type", "campus"])["case_count"].sum().reset_index()
                order = data.groupby("complaint_type")["case_count"].sum().sort_values().index.tolist()
                fig = px.bar(summary, x="case_count", y="complaint_type", color="campus", orientation="h",
                             category_orders={"complaint_type": order}, color_discrete_map=COLOR_MAPS["campus"],
                             labels={"case_count": "Number of cases", "complaint_type": "Complaint type"})
                show(style_fig(fig, "Most common health complaints"))
    with right:
        if facilities is None:
            st.info("facility_usage.csv not found, so this chart is skipped.")
        else:
            data = facilities[facilities["week_start"].isin(weeks)]
            if campus != "All" and "campus" in data.columns:
                data = data[data["campus"] == campus]
            show(stacked_area_chart(data, "facility", "visits", "Weekly facility usage (stacked)"))

    section("Counselling services")
    left, right = st.columns(2)
    if counselling is None:
        st.info("counselling_services.csv not found, so these charts are skipped.")
    else:
        if campus != "All" and "campus" in counselling.columns:
            counselling = counselling[counselling["campus"] == campus]
        now = counselling[counselling["week_start"].isin(weeks)]
        before = counselling[counselling["week_start"].isin(previous_weeks)]
        totals = [now.groupby("issue_category")["sessions"].sum().reset_index().assign(Period="Current period")]
        if not before.empty:
            totals.append(before.groupby("issue_category")["sessions"].sum().reset_index()
                          .assign(Period="Previous period"))
        with left:
            fig = px.bar(pd.concat(totals), x="issue_category", y="sessions", color="Period", barmode="group",
                         color_discrete_map={"Current period": SERIES[0], "Previous period": GREY},
                         labels={"issue_category": "Issue category", "sessions": "Counselling sessions"})
            show(style_fig(fig, "Counselling sessions by issue category and period"))
        with right:
            quality = weighted_group(now, "issue_category", ["avg_satisfaction", "followup_rate"],
                                     weight="sessions")
            quality.columns = ["Issue category", "Avg satisfaction (1-5)", "Follow-up rate (%)", "Sessions"]
            st.markdown("**Satisfaction and follow-up by issue category**")
            st.dataframe(quality.round(2), hide_index=True)

    left, right = st.columns(2)
    with left:
        weekly = weighted_group(current, "week_start", ["counselling_wait_days"], weight="counselling_sessions")
        fig = px.line(weekly, x="week_start", y="counselling_wait_days", markers=True,
                      color_discrete_sequence=[SERIES[1]],
                      labels={"week_start": LABELS["week_start"], "counselling_wait_days": LABELS["counselling_wait_days"]})
        fig.update_traces(line_width=2, marker_size=7)
        show(style_fig(fig, "Weekly counselling waiting time", hover="x unified"))
    with right:
        show(box_chart(current[current["counselling_sessions"] > 0], "department", "counselling_wait_days",
                       "Counselling waiting time by department"))
