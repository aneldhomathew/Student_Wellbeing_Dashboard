"""Page look: CSS styling, header banner with logo, KPI cards with icons."""

import base64
import os

import pandas as pd
import streamlit as st

from config import LOGO_FILE, SERIES

CSS = """
<style>
.stApp {background: radial-gradient(circle at 85% 0%, #17223D 0%, #0E1117 42%) fixed;}
.block-container {max-width: 1450px; padding-top: 2.2rem; padding-bottom: 3rem;}
[data-testid="stHeader"] {background: transparent;}
footer {visibility: hidden;}
.stApp, [data-testid="stWidgetLabel"] p, [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {color: #EFEFEF;}
[data-testid="stCaptionContainer"] {color: #9C9C9C;}
[data-testid="stSidebar"] {background: #101521; border-right: 1px solid #262E3F;}
[data-testid="stSidebar"] h2 {font-size: 1.2rem; padding-bottom: 8px; border-bottom: 2px solid #338ced;}
.stButton > button {width: 100%; background: #1B2540; color: #EFEFEF; border: 1px solid #338ced; border-radius: 8px;}
.stButton > button:hover {background: #338ced; color: #FFFFFF; border-color: #338ced;}
.hero {display: flex; align-items: center; justify-content: space-between; gap: 24px;
 background: linear-gradient(120deg, #1B2A4E 0%, #2A2160 60%, #3B2A6B 100%); border: 1px solid #34406A;
 border-radius: 16px; padding: 22px 28px; margin-bottom: 18px; box-shadow: 0 10px 30px rgba(0,0,0,.35);}
.hero-title {font-size: 1.9rem; font-weight: 800; color: #FFFFFF; line-height: 1.2;}
.hero-sub {color: #C5CBE0; margin-top: 6px; font-size: .95rem;}
.hero-logo {height: 62px; background: #FFFFFF; border-radius: 12px; padding: 8px 16px;}
.stTabs [data-baseweb="tab-list"] {gap: 8px; border-bottom: 1px solid #262E3F;}
.stTabs [data-baseweb="tab"] {background: #161B26; color: #9C9C9C; border-radius: 10px 10px 0 0; padding: 8px 18px;}
.stTabs [aria-selected="true"] {background: #1F2C4D; color: #FFFFFF;}
.section-title {font-size: 1.15rem; font-weight: 700; color: #EFEFEF; margin: 1.4rem 0 .6rem 0;
 padding-left: 12px; border-left: 4px solid #338ced;}
.kpi {background: linear-gradient(160deg, #1B2336, #141A27); border: 1px solid #262E3F; border-top: 3px solid var(--accent);
 border-radius: 12px; padding: 14px 16px; margin-bottom: 14px; transition: transform .15s, box-shadow .15s;}
.kpi:hover {transform: translateY(-3px); box-shadow: 0 10px 22px rgba(0,0,0,.4);}
.kpi-label {display: flex; align-items: center; gap: 8px; color: #9C9C9C; font-size: .74rem;
 text-transform: uppercase; letter-spacing: .06em;}
.kpi-icon {display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px; border-radius: 8px;}
.kpi-icon img {width: 17px; height: 17px;}
.kpi-value {color: #FFFFFF; font-size: 1.8rem; font-weight: 800; line-height: 1.3;}
.kpi-delta {display: inline-block; font-size: .78rem; padding: 1px 8px; border-radius: 999px; margin-top: 2px;}
.kpi-delta:empty {display: none;}
.good {color: #0aac23; background: rgba(10,172,35,.14);}
.bad {color: #eb6263; background: rgba(235,98,99,.14);}
.neutral {color: #9C9C9C; background: rgba(156,156,156,.12);}
[data-testid="stPlotlyChart"] {background: #161B26; border: 1px solid #262E3F; border-radius: 12px; padding: 8px;}
[data-testid="stPlotlyChart"]:hover {border-color: #338ced;}
[data-testid="stMetric"] {background: #161B26; border: 1px solid #262E3F; border-radius: 12px; padding: 12px 16px;}
</style>
"""

# Icon shapes (24 x 24 line icons, Feather icon set, MIT licence)
ICONS = {
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
             '<path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "heart": '<path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>',
    "moon": '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>',
    "pulse": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    "warning": '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
               '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "health": '<rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="12" y1="8" x2="12" y2="16"/>'
              '<line x1="8" y1="12" x2="16" y2="12"/>',
    "chat": '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>',
    "bolt": '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
    "eye_off": '<path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24"/>'
               '<line x1="1" y1="1" x2="23" y2="23"/>',
    "steps": '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/>',
    "phone": '<rect x="5" y="2" width="14" height="20" rx="2" ry="2"/><line x1="12" y1="18" x2="12.01" y2="18"/>',
    "water": '<path d="M12 2.69l5.66 5.66a8 8 0 1 1-11.31 0z"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "smile": '<circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/>'
             '<line x1="9" y1="9" x2="9.01" y2="9"/><line x1="15" y1="9" x2="15.01" y2="9"/>',
    "frown": '<circle cx="12" cy="12" r="10"/><path d="M16 16s-1.5-2-4-2-4 2-4 2"/>'
             '<line x1="9" y1="9" x2="9.01" y2="9"/><line x1="15" y1="9" x2="15.01" y2="9"/>',
    "bars": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/>'
            '<line x1="6" y1="20" x2="6" y2="14"/>',
}


def icon_html(name, color):
    """A small coloured SVG icon, wrapped in a tinted square."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
           f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')
    data = base64.b64encode(svg.encode()).decode()
    return f'<span class="kpi-icon" style="background:{color}26"><img src="data:image/svg+xml;base64,{data}"></span>'


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def logo_html():
    """The CHRIST logo as an <img> tag (empty if the file is missing)."""
    if not os.path.exists(LOGO_FILE):
        return ""
    with open(LOGO_FILE, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f'<img class="hero-logo" src="data:image/png;base64,{data}">'


def show_header():
    st.markdown(
        '<div class="hero"><div><div class="hero-title">Student Health &amp; Well-being Monitoring Dashboard</div>'
        '<div class="hero-sub">CHRIST University · University-level view of well-being across departments, '
        'programmes and academic years</div></div>' + logo_html() + '</div>',
        unsafe_allow_html=True)


def section(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def fmt(value, spec, suffix=""):
    """Format a number, or show a dash if it is missing."""
    return "–" if pd.isna(value) else format(value, spec) + suffix


def make_delta(current, previous, unit, higher_is_better, as_percent):
    """Text and colour for the change since the previous period (empty if no comparison)."""
    if pd.isna(current) or pd.isna(previous) or (as_percent and previous == 0):
        return "", "neutral"
    change = current - previous
    text = f"{change / previous * 100:+.1f}%" if as_percent else f"{change:+.2f}{unit}"
    arrow = "▲" if change > 0 else ("▼" if change < 0 else "■")
    if change == 0 or higher_is_better is None:
        css = "neutral"
    else:
        css = "good" if (change > 0) == higher_is_better else "bad"
    return f"{arrow} {text} vs previous period", css


def kpi_card(icon, label, value, delta="", css="neutral", accent="#338ced"):
    return (f'<div class="kpi" style="--accent:{accent}">'
            f'<div class="kpi-label">{icon_html(icon, accent)}{label}</div>'
            f'<div class="kpi-value">{value}</div>'
            f'<div class="kpi-delta {css}">{delta}</div></div>')


def kpi_row(cards, per_row=4):
    """Show cards (icon name, label, value[, delta, css]) in rows of per_row."""
    for start in range(0, len(cards), per_row):
        columns = st.columns(per_row)
        for i, card in enumerate(cards[start:start + per_row]):
            accent = SERIES[(start + i) % len(SERIES)]
            columns[i].markdown(kpi_card(*card, accent=accent), unsafe_allow_html=True)
