"""Sidebar filters."""

import streamlit as st

from config import CAMPUS_OPTIONS, METRICS, PERIOD_WEEKS, PROGRAMME_ORDER, YEAR_OPTIONS


def reset_filters():
    """Delete the saved value of every filter (keys start with f_)."""
    for key in list(st.session_state.keys()):
        if key.startswith("f_"):
            del st.session_state[key]


def year_text(value):
    return value if value == "All" else f"Year {value}"


def sidebar_filters(df):
    """Draw the filters and return the chosen values."""
    sb = st.sidebar
    sb.markdown("## Filters")

    campus = sb.selectbox("Campus", ["All"] + CAMPUS_OPTIONS, key="f_campus")
    options = df if campus == "All" else df[df["campus"] == campus]

    # Keys contain the parent choice, so lists refresh when a parent filter changes
    school = sb.selectbox("School", ["All"] + sorted(options["school"].unique()),
                          key="f_school_" + campus)
    if school != "All":
        options = options[options["school"] == school]

    departments = sb.multiselect("Department", sorted(options["department"].unique()),
                                 key="f_dept_" + campus + school)
    if departments:
        options = options[options["department"].isin(departments)]

    level = sb.radio("Programme level", ["All", "UG", "PG"], horizontal=True, key="f_level")
    if level != "All":
        options = options[options["level"] == level]
    found = options["programme"].unique()
    listed = [p for p in PROGRAMME_ORDER if p in found] + sorted(p for p in found if p not in PROGRAMME_ORDER)
    programmes = sb.multiselect("Programme", listed,
                                key="f_prog_" + campus + school + level + "".join(departments))

    year = sb.selectbox("Academic year", ["All"] + YEAR_OPTIONS, format_func=year_text, key="f_year")
    semester = sb.radio("Semester", ["All"] + sorted(df["semester"].unique()),
                        horizontal=True, key="f_semester")
    residence = sb.selectbox("Residence", ["All"] + sorted(df["residence"].unique()),
                             key="f_residence")
    period = sb.selectbox("Period", list(PERIOD_WEEKS), index=1, key="f_period")
    types = [t for t in ["Regular", "Exam", "Fest", "Holiday"] if t in df["period_type"].unique()]
    period_types = sb.multiselect("Period type", types, key="f_period_type")
    metric = sb.radio("Focus metric", list(METRICS), index=4, key="f_metric")
    show_events = sb.toggle("Show campus events on charts", value=True, key="f_events")

    sb.button("Reset filters", on_click=reset_filters, icon=":material/restart_alt:")

    return {"campus": campus, "school": school, "departments": departments,
            "level": level, "programmes": programmes, "year": year, "semester": semester,
            "residence": residence, "period": period, "period_types": period_types,
            "metric": metric, "show_events": show_events}


def apply_filters(df, f):
    """Keep only the rows that match the chosen filters."""
    if f["campus"] != "All":
        df = df[df["campus"] == f["campus"]]
    if f["school"] != "All":
        df = df[df["school"] == f["school"]]
    if f["departments"]:
        df = df[df["department"].isin(f["departments"])]
    if f["level"] != "All":
        df = df[df["level"] == f["level"]]
    if f["programmes"]:
        df = df[df["programme"].isin(f["programmes"])]
    if f["year"] != "All":
        df = df[df["year_of_study"] == f["year"]]
    if f["semester"] != "All":
        df = df[df["semester"] == f["semester"]]
    if f["residence"] != "All":
        df = df[df["residence"] == f["residence"]]
    if f["period_types"]:
        df = df[df["period_type"].isin(f["period_types"])]
    return df
