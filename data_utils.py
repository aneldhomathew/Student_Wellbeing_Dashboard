"""Loading, cleaning and calculations (no charts here)."""

import numpy as np
import pandas as pd
import streamlit as st

from config import (CAMPUS_NAMES, EXCLUDED, GROUP_COLS, NUMERIC_COLUMNS, PROGRAMME_LEVELS,
                    REQUIRED_COLUMNS, TEXT_COLUMNS)


def clean_data(df):
    """Basic cleaning. Valid data is never changed or removed."""
    info = {"rows_loaded": len(df), "missing_values": int(df.isna().sum().sum())}

    df = df.drop_duplicates().copy()                    # remove duplicate rows
    info["duplicates"] = info["rows_loaded"] - len(df)

    df["week_start"] = pd.to_datetime(df["week_start"], errors="coerce")
    info["bad_dates"] = int(df["week_start"].isna().sum())
    df = df.dropna(subset=["week_start"]).copy()        # drop unreadable dates

    for col in NUMERIC_COLUMNS:                         # missing numbers -> median
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())
    for col in TEXT_COLUMNS:                            # missing text -> "Unknown"
        df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    df["campus"] = df["campus"].replace(CAMPUS_NAMES)   # show the real campus names
    keep = ~(df["school"].isin(EXCLUDED) | df["department"].isin(EXCLUDED))
    info["excluded"] = int((~keep).sum())               # rows of left-out schools / departments
    df = df[keep].copy()

    df["year_label"] = "Year " + df["year_of_study"].astype(int).astype(str)
    df["level"] = df["programme"].map(PROGRAMME_LEVELS).fillna("Other")   # UG or PG
    info["rows_used"] = len(df)
    return df.reset_index(drop=True), info


@st.cache_data
def load_main_data():
    """Read wellbeing_weekly.csv, check the columns, then clean it."""
    raw = pd.read_csv("wellbeing_weekly.csv")
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        return None, {"missing_columns": missing}
    df, info = clean_data(raw)
    info["missing_columns"] = []
    return df, info


@st.cache_data
def load_optional_csv(filename):
    """Read a supporting CSV. Returns None if the file is not there."""
    try:
        data = pd.read_csv(filename)
    except FileNotFoundError:
        return None
    if "campus" in data.columns:
        data["campus"] = data["campus"].replace(CAMPUS_NAMES)
    date_col = "week_start" if "week_start" in data.columns else "date"
    data[date_col] = pd.to_datetime(data[date_col], errors="coerce")
    return data.drop_duplicates().dropna(subset=[date_col])


# ---------- weighted calculations ----------

def weighted_avg(df, column, weight="student_count"):
    """Average weighted by group size (not a plain average of averages)."""
    total = df[weight].sum()
    if total == 0:
        return np.nan
    return (df[column] * df[weight]).sum() / total


def weighted_group(df, group_cols, value_cols, weight="student_count"):
    """Weighted average of value_cols for each group."""
    temp = df.copy()
    for col in value_cols:
        temp[col] = temp[col] * temp[weight]            # value x group size
    grouped = temp.groupby(group_cols)[value_cols + [weight]].sum()
    for col in value_cols:
        grouped[col] = grouped[col] / grouped[weight]   # divide by total size
    return grouped.reset_index().rename(columns={weight: "weight"})


def weighted_long(df, group_col, names, var_name, value_name):
    """Weighted averages in long format (one row per group and measure) for charts."""
    data = weighted_group(df, group_col, list(names))
    long = data.melt(id_vars=group_col, value_vars=list(names),
                     var_name=var_name, value_name=value_name)
    long[var_name] = long[var_name].map(names)
    return long


def count_students(df):
    """Total students: only the latest record of each group, so the same
    students are not added up again every week."""
    if df.empty:
        return 0
    latest = df.sort_values("week_start").drop_duplicates(GROUP_COLS, keep="last")
    return int(latest["student_count"].sum())


def period_stats(df):
    """The 8 KPI values for one period."""
    keys = ["students", "wellbeing", "sleep", "stress", "high_stress",
            "visits", "counselling", "active"]
    if df.empty:
        return dict.fromkeys(keys, np.nan)
    return {
        "students": count_students(df),
        "wellbeing": weighted_avg(df, "wellbeing_index"),
        "sleep": weighted_avg(df, "avg_sleep_hours"),
        "stress": weighted_avg(df, "avg_stress_score"),
        "high_stress": weighted_avg(df, "pct_high_stress"),
        "visits": df["health_visits"].sum(),
        "counselling": df["counselling_sessions"].sum(),
        "active": weighted_avg(df, "pct_physically_active"),
    }


def split_periods(df, latest_week, weeks):
    """Current window and the equal-length window just before it."""
    start = latest_week - pd.Timedelta(weeks=weeks)
    current = df[df["week_start"] > start]
    previous = df[(df["week_start"] > start - pd.Timedelta(weeks=weeks))
                  & (df["week_start"] <= start)]
    if previous["week_start"].nunique() != current["week_start"].nunique():
        previous = previous.iloc[0:0]                   # not a fair comparison
    return current, previous, start
