"""Settings used by every file: column names, lookup tables and colours."""

# The 30 columns required in wellbeing_weekly.csv
REQUIRED_COLUMNS = [
    "week_start", "semester", "period_type", "campus", "school", "department",
    "programme", "year_of_study", "residence", "student_count",
    "avg_sleep_hours", "avg_steps_per_day", "avg_screen_time_hrs",
    "pct_sleep_deprived", "pct_physically_active", "avg_mood_score",
    "avg_stress_score", "avg_anxiety_score", "wellbeing_index",
    "pct_low_stress", "pct_moderate_stress", "pct_high_stress",
    "avg_attendance_pct", "avg_cgpa", "health_visits", "counselling_sessions",
    "counselling_wait_days", "risk_level", "avg_water_intake_litres",
    "avg_exercise_minutes",
]
TEXT_COLUMNS = ["semester", "period_type", "campus", "school", "department",
                "programme", "residence", "risk_level"]
NUMERIC_COLUMNS = [c for c in REQUIRED_COLUMNS
                   if c not in TEXT_COLUMNS and c != "week_start"]

# One group = one row combination of these columns (used to count students once)
GROUP_COLS = ["campus", "school", "department", "programme",
              "year_of_study", "residence"]

# Period -> number of weeks
PERIOD_WEEKS = {"1 month": 4, "3 months": 13, "6 months": 26, "12 months": 52,
                "24 months": 104, "36 months": 156}

# Campus names shown on the dashboard. If a CSV uses codes (Campus A ...), map them here.
CAMPUS_NAMES = {"Campus A": "Bengaluru Central", "Campus B": "Kengeri", "Campus C": "Yeshwanthpur"}
CAMPUS_OPTIONS = ["Bengaluru Central", "Kengeri", "Yeshwanthpur", "Bannerghatta"]

# Academic years offered in the filter
YEAR_OPTIONS = [1, 2, 3, 4]

# Programmes in the order shown in the filter: undergraduate first, then postgraduate
PROGRAMME_LEVELS = {
    "BA": "UG", "BBA": "UG", "BCom": "UG", "BCA": "UG", "BSc": "UG", "BTech": "UG",
    "BTech (Lateral Entry)": "UG", "BArch": "UG", "BEd": "UG", "BHM": "UG", "BA LLB": "UG",
    "BBA LLB": "UG", "Integrated MBA": "UG", "ITEP": "UG",
    "MBA": "PG", "Executive MBA": "PG", "MBA/MS (Joint)": "PG", "MCom": "PG",
    "MCom (One-year)": "PG", "MCA": "PG", "MSc": "PG", "MA": "PG", "LLM": "PG",
    "Interdisciplinary Master's": "PG",
}
PROGRAMME_ORDER = list(PROGRAMME_LEVELS)

# Schools and departments left out of the whole dashboard (set to [] to keep everything)
EXCLUDED = ["Engineering"]

# Sidebar "Focus metric" -> CSV column
METRICS = {
    "Sleep": "avg_sleep_hours",
    "Stress": "avg_stress_score",
    "Mood": "avg_mood_score",
    "Physical Activity": "pct_physically_active",
    "Well-being": "wellbeing_index",
}

# Metrics offered in the Health and Lifestyle tab
LIFESTYLE = {
    "Sleep duration": "avg_sleep_hours",
    "Daily steps": "avg_steps_per_day",
    "Screen time": "avg_screen_time_hrs",
    "Water intake": "avg_water_intake_litres",
    "Exercise duration": "avg_exercise_minutes",
    "Physically active %": "pct_physically_active",
}

# Axis titles
LABELS = {
    "week_start": "Week starting",
    "avg_sleep_hours": "Average sleep (hours/day)",
    "avg_steps_per_day": "Average steps per day",
    "avg_screen_time_hrs": "Average screen time (hours/day)",
    "pct_sleep_deprived": "Sleep-deprived students (%)",
    "pct_physically_active": "Physically active students (%)",
    "avg_mood_score": "Average mood score (1-10)",
    "avg_stress_score": "Average stress score (1-10)",
    "avg_anxiety_score": "Average anxiety score (1-10)",
    "wellbeing_index": "Well-being index (0-100)",
    "avg_water_intake_litres": "Average water intake (litres/day)",
    "avg_exercise_minutes": "Average exercise (minutes/day)",
    "avg_attendance_pct": "Average attendance (%)",
    "avg_cgpa": "Average CGPA",
    "counselling_wait_days": "Average counselling wait (days)",
}

# Metric names -> CSV columns (used by the selectors), and ways to group the data
EXPLORER_METRICS = {
    "Sleep (hours)": "avg_sleep_hours",
    "Steps per day": "avg_steps_per_day",
    "Screen time (hours)": "avg_screen_time_hrs",
    "Physically active (%)": "pct_physically_active",
    "Mood score": "avg_mood_score",
    "Stress score": "avg_stress_score",
    "Anxiety score": "avg_anxiety_score",
    "Well-being index": "wellbeing_index",
    "Attendance (%)": "avg_attendance_pct",
    "CGPA": "avg_cgpa",
    "Water intake (litres)": "avg_water_intake_litres",
    "Exercise (minutes)": "avg_exercise_minutes",
}
GROUP_OPTIONS = {"Department": "department", "Programme": "programme", "Campus": "campus",
                 "Academic year": "year_label", "Residence": "residence"}

# Files
LOGO_FILE = "christ_logo.png"
VIDEO_FILE = "media/dashboard_overview.mp4"
AUDIO_FILE = "media/dashboard_overview.mp3"
NARRATION_FILE = "media/narration.txt"

# Short names for chart legends
STRESS_NAMES = {"pct_low_stress": "Low", "pct_moderate_stress": "Moderate",
                "pct_high_stress": "High"}
SCORE_NAMES = {"avg_stress_score": "Stress", "avg_anxiety_score": "Anxiety",
               "avg_mood_score": "Mood"}

# Colours (dark background, colour-blind checked)
CARD = "#161B26"
GRID = "#262E3F"
TEXT = "#EFEFEF"
MUTED = "#9C9C9C"
GOOD = "#0aac23"
WARN = "#d28e05"
BAD = "#eb6263"
SERIES = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]
GREY = "#6B7280"
SEQUENTIAL = [[0, "#262E3F"], [1, "#e76624"]]                   # heatmap: one colour
DIVERGING = [[0, "#338ced"], [0.5, "#3A4152"], [1, "#e76624"]]  # correlation: blue-grey-orange
STRESS_COLORS = {"Low": GOOD, "Moderate": WARN, "High": BAD}
SCORE_COLORS = {"Stress": SERIES[1], "Anxiety": SERIES[3], "Mood": SERIES[2]}

# Short names for the correlation heatmap
CORR_NAMES = {
    "avg_sleep_hours": "Sleep", "avg_steps_per_day": "Steps", "avg_screen_time_hrs": "Screen time",
    "pct_sleep_deprived": "Sleep-deprived %", "pct_physically_active": "Active %",
    "avg_mood_score": "Mood", "avg_stress_score": "Stress", "avg_anxiety_score": "Anxiety",
    "wellbeing_index": "Well-being", "avg_attendance_pct": "Attendance", "avg_cgpa": "CGPA",
    "health_visits": "Health visits", "counselling_sessions": "Counselling",
    "avg_water_intake_litres": "Water", "avg_exercise_minutes": "Exercise",
}
