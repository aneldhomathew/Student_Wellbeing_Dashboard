"""Chart helpers. Every function returns a styled Plotly figure."""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import (BAD, CARD, CORR_NAMES, DIVERGING, GOOD, GREY, GRID, GROUP_COLS, LABELS, MUTED,
                    SEQUENTIAL, SERIES, STRESS_NAMES, TEXT, WARN)

DIVERGING_REV = [[0, "#e76624"], [0.5, "#3A4152"], [1, "#338ced"]]   # treemap: low = orange, high = blue
from data_utils import weighted_avg, weighted_group

COLOR_MAPS = {}   # fixed colour for each department, programme, year, ...


def set_colors(df):
    """Give every department, programme, year, residence and campus one fixed colour."""
    dept = dict(zip(sorted(df["department"].unique()), SERIES))
    COLOR_MAPS["department"] = dept
    COLOR_MAPS["programme"] = {p: dept[d] for d, p in
                               df[["department", "programme"]].drop_duplicates().values}
    for column in ["year_label", "residence", "campus", "period_type", "level"]:
        COLOR_MAPS[column] = dict(zip(sorted(df[column].unique()), SERIES))


def style_fig(fig, title, height=380, hover="closest", events=None):
    """Same dark look for every chart. Optional dotted lines for campus events."""
    fig.update_layout(
        title=dict(text=title, x=0, xanchor="left", font=dict(size=15, color=TEXT)),
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT, size=12), height=height, margin=dict(l=10, r=10, t=60, b=10),
        hovermode=hover, legend=dict(title_text=""),
        hoverlabel=dict(bgcolor=CARD, font_color=TEXT))
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    if events is not None:
        for _, row in events.iterrows():
            day = row["date"].strftime("%Y-%m-%d")
            fig.add_shape(type="line", x0=day, x1=day, y0=0, y1=1, yref="paper",
                          line=dict(color=MUTED, width=1, dash="dot"))
            fig.add_annotation(x=day, y=1, yref="paper", text=row["event_type"], showarrow=False,
                               yanchor="bottom", font=dict(size=10, color=MUTED))
    return fig


def show(fig):
    """Display a chart (hover, zoom and pan are built into Plotly)."""
    st.plotly_chart(fig, key="chart_" + fig.layout.title.text, config={"displaylogo": False})


def line_chart(df, column, title, group=None, events=None):
    """Weekly weighted trend, one line per group if group is given."""
    by = ["week_start", group] if group else "week_start"
    data = weighted_group(df, by, [column])
    fig = px.line(data, x="week_start", y=column, color=group, markers=data["week_start"].nunique() <= 30,
                  color_discrete_sequence=SERIES, color_discrete_map=COLOR_MAPS.get(group),
                  labels={"week_start": LABELS["week_start"], column: LABELS.get(column, column)})
    fig.update_traces(line_width=2, marker_size=7)
    return style_fig(fig, title, hover="x unified", events=events)


def bar_chart(df, group, column, title, text_format=".1f"):
    """Weighted average per group, largest first."""
    data = weighted_group(df, group, [column]).sort_values(column, ascending=False)
    fig = px.bar(data, x=group, y=column, color=group, text_auto=text_format,
                 color_discrete_sequence=SERIES, color_discrete_map=COLOR_MAPS.get(group),
                 labels={group: group.replace("_", " ").title(), column: LABELS.get(column, column)})
    fig.update_layout(showlegend=False)
    return style_fig(fig, title)


def period_bar_chart(current, previous, group, column, title):
    """Grouped bars: previous period vs current period."""
    both = pd.concat([weighted_group(current, group, [column]).assign(Period="Current period"),
                      weighted_group(previous, group, [column]).assign(Period="Previous period")])
    fig = px.bar(both, x=group, y=column, color="Period", barmode="group",
                 color_discrete_map={"Current period": SERIES[0], "Previous period": GREY},
                 labels={group: group.replace("_", " ").title(), column: LABELS.get(column, column)})
    return style_fig(fig, title)


def histogram_chart(df, column, title, color):
    fig = px.histogram(df, x=column, nbins=20, labels={column: LABELS.get(column, column)})
    fig.update_traces(marker_color=color, marker_line_color=CARD, marker_line_width=1)
    fig.update_layout(bargap=0.05, yaxis_title="Number of group-week records")
    return style_fig(fig, title)


def scatter_chart(df, x, y, color, title, trend=True):
    """Bubble size = student_count, with an optional dashed trend line."""
    fig = px.scatter(
        df, x=x, y=y, size="student_count", color=color, size_max=16, opacity=0.85,
        color_discrete_map=COLOR_MAPS.get(color),
        hover_data={"department": True, "programme": True, "year_label": True, "residence": True,
                    "week_start": "|%d %b %Y", "student_count": True},
        labels={x: LABELS.get(x, x), y: LABELS.get(y, y), "year_label": "Year",
                "student_count": "Students"})
    fig.update_traces(marker=dict(line=dict(width=1, color=CARD)))
    if trend and len(df) >= 3 and df[x].nunique() > 1:
        slope, intercept = np.polyfit(df[x], df[y], 1)
        xs = np.array([df[x].min(), df[x].max()])
        fig.add_trace(go.Scatter(x=xs, y=slope * xs + intercept, mode="lines", name="Trend line",
                                 line=dict(color=MUTED, dash="dash", width=2)))
    return style_fig(fig, title)


def violin_chart(df, group, column, title, show_points=False):
    """Spread of the weekly group averages for each group (box inside each violin)."""
    fig = px.violin(df, x=group, y=column, color=group, box=True,
                    points="all" if show_points else False,
                    color_discrete_sequence=SERIES, color_discrete_map=COLOR_MAPS.get(group),
                    hover_data=["department", "week_start"],
                    labels={group: group.replace("_", " ").title(), column: LABELS.get(column, column)})
    fig.update_layout(showlegend=False)
    return style_fig(fig, title)


def area_chart(df, group, column, window, title, events=None):
    """Weekly weighted values as overlapping areas, smoothed with a rolling average."""
    data = weighted_group(df, ["week_start", group], [column])
    data[column] = data.groupby(group)[column].transform(lambda s: s.rolling(window, min_periods=1).mean())
    fig = go.Figure()
    for name, part in data.groupby(group):
        fig.add_trace(go.Scatter(x=part["week_start"], y=part[column], name=str(name), mode="lines",
                                 fill="tozeroy", line=dict(width=2, color=COLOR_MAPS.get(group, {}).get(name))))
    fig.update_xaxes(title_text=LABELS["week_start"])
    fig.update_yaxes(title_text=LABELS.get(column, column))
    return style_fig(fig, title, hover="x unified", events=events)


def donut_chart(df):
    """Low / Moderate / High stress share, weighted by student count."""
    values = [weighted_avg(df, column) for column in STRESS_NAMES]
    fig = go.Figure(go.Pie(
        labels=list(STRESS_NAMES.values()), values=values, hole=0.58, sort=False,
        marker=dict(colors=[GOOD, WARN, BAD], line=dict(color=CARD, width=2)),
        textinfo="label+percent", hovertemplate="%{label}: %{value:.1f}% of students<extra></extra>"))
    fig.add_annotation(x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
                       text=f"{values[2]:.1f}%<br>high stress", font=dict(size=14, color=TEXT))
    return style_fig(fig, "Stress distribution (student-weighted)", height=420)


def heatmap_chart(df):
    """Average stress: department (rows) vs week (columns)."""
    long = df["week_start"].nunique() > 14                 # long windows are shown month by month
    data = df.assign(slot=df["week_start"].dt.to_period("M").dt.to_timestamp() if long else df["week_start"])
    heat = weighted_group(data, ["department", "slot"], ["avg_stress_score"])
    table = heat.pivot(index="department", columns="slot", values="avg_stress_score")
    table.columns = [d.strftime("%b %Y" if long else "%d %b") for d in table.columns]
    fig = px.imshow(table, aspect="auto", color_continuous_scale=SEQUENTIAL,
                    text_auto=".1f" if table.shape[1] <= 14 else False,
                    labels={"x": "Month" if long else "Week starting", "y": "Department", "color": "Avg stress"})
    return style_fig(fig, "Average stress score: department vs " + ("month" if long else "week"), height=360)


def correlation_chart(df):
    """Correlation between the main indicators."""
    corr = df[list(CORR_NAMES)].corr().rename(index=CORR_NAMES, columns=CORR_NAMES)
    fig = px.imshow(corr, zmin=-1, zmax=1, aspect="auto", text_auto=".2f",
                    color_continuous_scale=DIVERGING, labels={"color": "Correlation"})
    return style_fig(fig, "Correlation between indicators (group-week averages)", height=650)


def box_chart(df, group, column, title, order=None):
    """Box plot of the weekly group averages for each group."""
    fig = px.box(df, x=group, y=column, color=group, points="outliers",
                 category_orders={group: order} if order else None,
                 color_discrete_map=COLOR_MAPS.get(group),
                 labels={group: group.replace("_", " ").title(), column: LABELS.get(column, column)})
    fig.update_layout(showlegend=False)
    return style_fig(fig, title)


def ranked_bar_chart(df, group, column, title, top=10):
    """Horizontal bars: the highest groups first (weighted average)."""
    data = weighted_group(df, group, [column]).sort_values(column, ascending=False).head(top)
    fig = px.bar(data.sort_values(column), x=column, y=group, orientation="h", text_auto=".1f",
                 color=group, color_discrete_map=COLOR_MAPS.get(group),
                 labels={group: group.replace("_", " ").title(), column: LABELS.get(column, column)})
    fig.update_layout(showlegend=False)
    return style_fig(fig, title, height=420)


def radar_chart(df, title):
    """One shape per department on a common 0-100 scale (higher = better for every spoke)."""
    spokes = {"Well-being": ("wellbeing_index", lambda v: v),
              "Low stress": ("pct_high_stress", lambda v: 100 - v),
              "Physically active": ("pct_physically_active", lambda v: v),
              "Attendance": ("avg_attendance_pct", lambda v: v),
              "Sleep (8 h = 100)": ("avg_sleep_hours", lambda v: v / 8 * 100),
              "Mood (x10)": ("avg_mood_score", lambda v: v * 10)}
    data = weighted_group(df, "department", [c for c, _ in spokes.values()])
    fig = go.Figure()
    for _, row in data.iterrows():
        values = [min(fn(row[col]), 100) for col, fn in spokes.values()]
        color = COLOR_MAPS["department"].get(row["department"])
        fig.add_trace(go.Scatterpolar(r=values + values[:1], theta=list(spokes) + [list(spokes)[0]],
                                      name=row["department"], line=dict(color=color, width=2),
                                      fill="toself", opacity=0.45))
    fig.update_layout(polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(range=[30, 100], gridcolor=GRID),
                                 angularaxis=dict(gridcolor=GRID)))
    return style_fig(fig, title, height=440, hover="closest")


def treemap_chart(df, title="Students and well-being by department and programme"):
    """Department > programme boxes: size = students, colour = well-being index."""
    latest = df.sort_values("week_start").drop_duplicates(GROUP_COLS, keep="last")
    size = latest.groupby(["department", "programme"])["student_count"].sum().reset_index()
    wellbeing = weighted_group(df, ["department", "programme"], ["wellbeing_index"])
    data = size.merge(wellbeing[["department", "programme", "wellbeing_index"]])
    fig = px.treemap(data, path=[px.Constant("All"), "department", "programme"], values="student_count",
                     color="wellbeing_index", color_continuous_scale=DIVERGING_REV,
                     labels={"student_count": "Students", "wellbeing_index": "Well-being"})
    fig.update_traces(marker_line_color=CARD, marker_line_width=2)
    return style_fig(fig, title, height=440, hover="closest")


def sunburst_chart(df, column, title):
    """Campus > department ring chart for a summed column (for example health visits)."""
    data = df.groupby(["campus", "department"])[column].sum().reset_index()
    fig = px.sunburst(data, path=["campus", "department"], values=column)
    fig.update_traces(marker_line_color=CARD, marker_line_width=2)
    fig.update_layout(colorway=SERIES)
    return style_fig(fig, title, height=420, hover="closest")


def gauge_chart(value, title):
    """Half-circle gauge for the overall well-being index."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, number=dict(suffix=" / 100", font=dict(size=34, color=TEXT)),
        gauge=dict(axis=dict(range=[0, 100], tickcolor=MUTED), bar=dict(color=SERIES[0]),
                   bgcolor=GRID, borderwidth=0,
                   steps=[dict(range=[0, 60], color="#4A2A2F"), dict(range=[60, 75], color="#4A3F22"),
                          dict(range=[75, 100], color="#1F4A2B")])))
    return style_fig(fig, title, height=340, hover="closest")


def stacked_area_chart(df, group, column, title, events=None):
    """Weekly totals stacked by group (for example facility visits by facility)."""
    data = df.groupby(["week_start", group])[column].sum().reset_index()
    fig = px.area(data, x="week_start", y=column, color=group, color_discrete_sequence=SERIES,
                  labels={"week_start": LABELS["week_start"]})
    return style_fig(fig, title, hover="x unified", events=events)
