"""Tab 6 - Insights and Data."""

import pandas as pd
import streamlit as st

from charts import correlation_chart, show
from config import REQUIRED_COLUMNS
from data_utils import weighted_avg, weighted_group
from ui import section


def make_observations(cur, prev):
    """Plain-English observations calculated from the filtered data."""
    notes = []

    dept = weighted_group(cur, "department", ["wellbeing_index"])
    if len(dept) > 1:
        best, worst = dept.loc[dept["wellbeing_index"].idxmax()], dept.loc[dept["wellbeing_index"].idxmin()]
        notes.append(f"**Well-being:** {best['department']} has the highest index ({best['wellbeing_index']:.1f}) "
                     f"and {worst['department']} the lowest ({worst['wellbeing_index']:.1f}).")

    year = weighted_group(cur, "year_label", ["avg_stress_score"])
    if len(year) > 1:
        top = year.loc[year["avg_stress_score"].idxmax()]
        notes.append(f"**Stress by year:** {top['year_label']} has the highest average stress "
                     f"({top['avg_stress_score']:.2f} / 10).")

    r = cur["avg_sleep_hours"].corr(cur["avg_stress_score"]) if len(cur) > 2 else None
    if pd.notna(r):
        strength = "weak" if abs(r) < 0.2 else ("moderate" if abs(r) < 0.5 else "strong")
        direction = "negative (more sleep goes with lower stress)" if r < 0 else "positive"
        notes.append(f"**Sleep and stress:** the relationship between groups is {strength} and "
                     f"{direction}, r = {r:.2f}. This is association, not cause.")

    notes.append(f"**Sleep deprivation:** about {weighted_avg(cur, 'pct_sleep_deprived'):.1f}% of students "
                 f"in the selected groups sleep under 6 hours.")

    if {"Exam", "Regular"} <= set(cur["period_type"]):
        exam = weighted_avg(cur[cur["period_type"] == "Exam"], "avg_stress_score")
        regular = weighted_avg(cur[cur["period_type"] == "Regular"], "avg_stress_score")
        notes.append(f"**Exam weeks:** average stress is {exam:.2f} in exam weeks vs {regular:.2f} in regular weeks.")

    hostel, day = cur[cur["residence"] == "Hostel"], cur[cur["residence"] == "Day scholar"]
    if not hostel.empty and not day.empty:
        notes.append(f"**Residence:** hostel groups average {weighted_avg(hostel, 'avg_sleep_hours'):.2f} hrs sleep "
                     f"and {weighted_avg(hostel, 'avg_stress_score'):.2f} stress; day scholars "
                     f"{weighted_avg(day, 'avg_sleep_hours'):.2f} hrs and {weighted_avg(day, 'avg_stress_score'):.2f}.")

    high = cur.loc[cur["risk_level"] == "High", "student_count"].sum() / cur["student_count"].sum() * 100
    notes.append(f"**Risk level:** {high:.1f}% of student-weeks are in groups flagged High risk.")

    if not prev.empty:
        wellbeing = weighted_avg(cur, "wellbeing_index") - weighted_avg(prev, "wellbeing_index")
        stress = weighted_avg(cur, "avg_stress_score") - weighted_avg(prev, "avg_stress_score")
        notes.append(f"**Versus previous period:** well-being changed by {wellbeing:+.1f} points "
                     f"and stress by {stress:+.2f}.")
    return notes


def show_insights(current, previous):
    section("Important observations")
    for note in make_observations(current, previous):
        st.markdown("- " + note)

    section("Correlation heatmap")
    if len(current) >= 3:
        show(correlation_chart(current))
    else:
        st.info("Not enough records for a correlation heatmap.")

    section("Department summary (weighted)")
    summary = weighted_group(current, "department", ["wellbeing_index", "avg_sleep_hours", "avg_stress_score",
                                                     "pct_high_stress", "pct_physically_active"])
    st.dataframe(summary.drop(columns="weight").round(2), hide_index=True)

    section("Filtered dataset")
    table = current[REQUIRED_COLUMNS].sort_values(["week_start", "department"]).copy()
    table["week_start"] = table["week_start"].dt.strftime("%Y-%m-%d")
    if st.checkbox("Show data table", value=True, key="f_table"):
        st.dataframe(table, hide_index=True, height=400)
    if hasattr(st, "menu_button"):                  # newer Streamlit versions
        choice = st.menu_button("Export filtered data", options=["CSV", "JSON"], icon=":material/download:")
    else:
        choice = "CSV"
    if choice == "CSV":
        st.download_button("Download CSV", table.to_csv(index=False).encode("utf-8"),
                           file_name="filtered_wellbeing_data.csv", mime="text/csv")
    elif choice == "JSON":
        st.download_button("Download JSON", table.to_json(orient="records"),
                           file_name="filtered_wellbeing_data.json", mime="application/json")
    if choice:
        st.success(f"{choice} file is ready. Press the download button.")
