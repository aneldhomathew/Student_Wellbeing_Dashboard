"""Student Health and Well-being Monitoring Dashboard - CHRIST University.
Group-level aggregate data only. Run with:  python -m streamlit run wellbeing_dashboard.py
"""

import streamlit as st

from charts import set_colors
from config import METRICS, PERIOD_WEEKS
from data_utils import count_students, load_main_data, load_optional_csv, split_periods
from filters import apply_filters, sidebar_filters
from tabs.assistant import show_assistant
from tabs.departments import show_departments
from tabs.insights import show_insights
from tabs.lifestyle import show_lifestyle
from tabs.mental import show_mental
from tabs.overview import show_overview
from tabs.services import show_services
from ui import apply_style, show_header

apply_style()

# ---- Load data ----
try:
    data, info = load_main_data()
except FileNotFoundError:
    st.error("Could not find **wellbeing_weekly.csv**. Put it in the same folder as this file.")
    st.info("No dataset? Create a CSV with the 30 required columns (see README) using SIMULATED "
            "aggregate data, and label it as sample data, not real CHRIST University figures.")
    st.stop()
if info["missing_columns"]:
    st.error("wellbeing_weekly.csv is missing: " + ", ".join(info["missing_columns"]))
    st.stop()

complaints = load_optional_csv("health_complaints.csv")
facilities = load_optional_csv("facility_usage.csv")
counselling = load_optional_csv("counselling_services.csv")
events = load_optional_csv("campus_events.csv")
set_colors(data)

# ---- Filters and periods ----
filters = sidebar_filters(data)
filtered = apply_filters(data, filters)
latest_week = data["week_start"].max()
current, previous, start = split_periods(filtered, latest_week, PERIOD_WEEKS[filters["period"]])
metric_col = METRICS[filters["metric"]]
if events is not None:
    events = events[(events["date"] > start) & (events["date"] <= latest_week)]
if not filters["show_events"] or PERIOD_WEEKS[filters["period"]] > 52:   # too many lines on long windows
    events = None

# ---- Header ----
show_header()
if current.empty:
    st.warning("No records match the filters. Change a filter or press **Reset filters**.")
    st.stop()

st.info(f"Reporting window: {current['week_start'].min():%d %b %Y} to {current['week_start'].max():%d %b %Y} · "
        f"{current['week_start'].nunique()} weeks · {len(current):,} group-week records · "
        f"{count_students(current):,} students represented", icon=":material/date_range:")

# ---- Tabs ----
tabs = st.tabs([":material/dashboard: Overall Overview", ":material/self_improvement: Health and Lifestyle",
                ":material/psychology: Mental Well-being", ":material/groups: Department Comparison",
                ":material/local_hospital: Health Services", ":material/insights: Insights and Data",
                ":material/smart_toy: Guide and Assistant"])
with tabs[0]:
    show_overview(current, previous, metric_col, events)
with tabs[1]:
    show_lifestyle(current, events)
with tabs[2]:
    show_mental(current, events)
with tabs[3]:
    show_departments(current, metric_col, events)
with tabs[4]:
    show_services(current, previous, filters["campus"], complaints, facilities, counselling, events)
with tabs[5]:
    show_insights(current, previous)
with tabs[6]:
    show_assistant(current, previous)
