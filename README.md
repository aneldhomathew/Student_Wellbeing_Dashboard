# Student Health and Well-being Monitoring Dashboard (CHRIST University)

Group-level dashboard (Python, Streamlit, Pandas, NumPy, Plotly). No individual student data.

## Folder structure

```
Student_Wellbeing_Dashboard/
├── wellbeing_dashboard.py      main file (run this)
├── config.py                   column names, labels, colours, campus names, excluded departments
├── data_utils.py               loading, cleaning, weighted averages
├── filters.py                  sidebar filters
├── charts.py                   chart functions (line, area, violin, box, bubble, radar, treemap, sunburst, gauge ...)
├── ui.py                       page style, header with logo, KPI cards with icons
├── christ_logo.png             university logo
├── tabs/
│   ├── overview.py             Tab 1  Overall Overview
│   ├── lifestyle.py            Tab 2  Health and Lifestyle
│   ├── mental.py               Tab 3  Mental Well-being
│   ├── departments.py          Tab 4  Department Comparison
│   ├── services.py             Tab 5  Health Services
│   ├── insights.py             Tab 6  Insights and Data
│   └── assistant.py            Tab 7  Guide and Assistant (video, audio, chat)
├── media/
│   ├── dashboard_overview.mp4  video walkthrough (narrated slides)
│   ├── dashboard_overview.mp3  audio guide
│   └── narration.txt           transcript
├── .streamlit/config.toml      dark theme
└── wellbeing_weekly.csv, health_complaints.csv, facility_usage.csv,
    counselling_services.csv, campus_events.csv      (same folder as wellbeing_dashboard.py)
```

## Run (VS Code, Windows)

```
python -m pip install --upgrade streamlit pandas numpy plotly
python -m streamlit run wellbeing_dashboard.py
```

Run the command from the folder that contains `wellbeing_dashboard.py`.
The dashboard uses newer Streamlit widgets (segmented control, pills, menu button), so keep Streamlit up to date (`--upgrade`).

## Things you can change in config.py

| Setting | What it does |
|---|---|
| `CAMPUS_NAMES` | Maps codes in a CSV (for example Campus A) to the names shown. Not needed if the CSV already has the real names. |
| `CAMPUS_OPTIONS` | Campus list in the filter. |
| `YEAR_OPTIONS` | Academic years in the filter. |
| `PROGRAMME_LEVELS` | Programmes in filter order, each marked UG or PG. Add a programme here to give it a level. |
| `EXCLUDED` | Schools/departments left out of the whole dashboard (now `["Engineering"]`). Use `[]` to include everything. |
| `PERIOD_WEEKS` | Period options and their length in weeks. |

## Key calculations

- **Weighted average** = sum(value x student_count) / sum(student_count).
- **Total students** = latest record of each group in the period (weekly rows are not added up).
- **Visits and sessions** are summed; counselling wait is weighted by number of sessions.
- **Previous period** = the window of equal length just before the selected one. The sample data has 156 weeks, so every period except 36 months has an earlier period to compare with.

## Media

The video is a narrated slide walkthrough (computer-generated voice) made from the dashboard's own data.
To use your own recording, replace the two files in `media/` with the same names.

## Data

All five CSV files contain **simulated sample data**, generated for this project. They are not real CHRIST University statistics.
Supporting files (`health_complaints.csv`, `facility_usage.csv`, `counselling_services.csv`) have a `campus` column and add up to the campus totals in `wellbeing_weekly.csv`.
