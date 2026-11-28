"""Tab 8 - Guide and Assistant: video, audio guide and a simple chat helper."""

import os

import streamlit as st

from config import AUDIO_FILE, NARRATION_FILE, VIDEO_FILE
from data_utils import count_students, weighted_avg, weighted_group
from ui import section

HELP = ("Hello! I answer simple questions about the **selected data** (your sidebar filters apply). "
        "Try: *How many students?*, *Which department has the highest stress?*, *Average sleep?*, "
        "*Well-being by year?*, *Health visits?*, *Counselling wait?*, *Exam vs regular stress?* "
        "or *Hostel vs day scholar?*")

# keywords, CSV column, name, unit
TOPICS = [
    (["high stress"], "pct_high_stress", "share of high-stress students", "%"),
    (["sleep deprived", "sleep-deprived", "under 6"], "pct_sleep_deprived", "share of sleep-deprived students", "%"),
    (["stress"], "avg_stress_score", "average stress score", " / 10"),
    (["anxiety"], "avg_anxiety_score", "average anxiety score", " / 10"),
    (["mood"], "avg_mood_score", "average mood score", " / 10"),
    (["well-being", "wellbeing", "well being"], "wellbeing_index", "well-being index", " / 100"),
    (["sleep"], "avg_sleep_hours", "average sleep", " hours"),
    (["active", "physical", "activity"], "pct_physically_active", "share of physically active students", "%"),
    (["steps"], "avg_steps_per_day", "average daily steps", ""),
    (["screen"], "avg_screen_time_hrs", "average screen time", " hours"),
    (["water"], "avg_water_intake_litres", "average water intake", " litres"),
    (["exercise"], "avg_exercise_minutes", "average exercise", " minutes"),
]


def metric_answer(df, column, name, unit, group="department"):
    """Overall value plus the highest and lowest group."""
    overall = weighted_avg(df, column)
    table = weighted_group(df, group, [column]).sort_values(column)
    text = f"The {name} is **{overall:.2f}{unit}** for the selected groups."
    if len(table) > 1:
        low, high = table.iloc[0], table.iloc[-1]
        text += (f" By {group.replace('_label', '')} it is highest for **{high[group]}** ({high[column]:.2f}) "
                 f"and lowest for **{low[group]}** ({low[column]:.2f}).")
    return text


def answer(question, current, previous):
    """Rule-based answers calculated from the filtered data."""
    q = question.lower()
    group = "year_label" if "year" in q else "department"

    if any(word in q for word in ["help", "hello", "hi ", "what can"]) or q.strip() == "hi":
        return HELP
    if "visit" in q or "health centre" in q or "health center" in q:
        return f"There were **{current['health_visits'].sum():,}** health-centre visits in the selected period."
    if "wait" in q or "counsel" in q:
        wait = weighted_avg(current, "counselling_wait_days", "counselling_sessions")
        return (f"There were **{current['counselling_sessions'].sum():,}** counselling sessions, "
                f"with an average wait of **{wait:.1f} days**.")
    if "exam" in q:
        exam, regular = current[current["period_type"] == "Exam"], current[current["period_type"] == "Regular"]
        if exam.empty or regular.empty:
            return "The selected data does not contain both exam and regular weeks."
        return (f"Average stress is **{weighted_avg(exam, 'avg_stress_score'):.2f}** in exam weeks and "
                f"**{weighted_avg(regular, 'avg_stress_score'):.2f}** in regular weeks.")
    if "hostel" in q or "day scholar" in q or "residence" in q:
        hostel, day = current[current["residence"] == "Hostel"], current[current["residence"] == "Day scholar"]
        if hostel.empty or day.empty:
            return "The selected data does not contain both hostel and day-scholar groups."
        return (f"**Hostel:** {weighted_avg(hostel, 'avg_sleep_hours'):.2f} hours of sleep and stress "
                f"{weighted_avg(hostel, 'avg_stress_score'):.2f} / 10. **Day scholars:** "
                f"{weighted_avg(day, 'avg_sleep_hours'):.2f} hours of sleep and stress "
                f"{weighted_avg(day, 'avg_stress_score'):.2f} / 10.")
    if "previous" in q or "change" in q:
        if previous.empty:
            return "There is no earlier period of the same length in the data to compare with."
        change = weighted_avg(current, "wellbeing_index") - weighted_avg(previous, "wellbeing_index")
        return f"The well-being index changed by **{change:+.1f} points** compared with the previous period."
    for keywords, column, name, unit in TOPICS:
        if any(word in q for word in keywords):
            return metric_answer(current, column, name, unit, group)
    if "student" in q or "how many" in q:
        return f"**{count_students(current):,}** students are represented ({len(current):,} group-week records)."
    return "Sorry, I did not understand that. " + HELP


def clear_chat():
    st.session_state["chat"] = [{"role": "assistant", "content": HELP}]


def show_assistant(current, previous):
    section("Watch and listen")
    left, right = st.columns([3, 2])
    with left:
        st.markdown("**Video walkthrough**")
        if os.path.exists(VIDEO_FILE):
            st.video(VIDEO_FILE)
        else:
            st.info("Video not found. Put dashboard_overview.mp4 in the media folder.")
    with right:
        st.markdown("**Audio guide**")
        if os.path.exists(AUDIO_FILE):
            st.audio(AUDIO_FILE)
            st.success("Press play to hear what each tab of the dashboard shows.",
                       icon=":material/volume_up:")
        else:
            st.info("Audio not found. Put dashboard_overview.mp3 in the media folder.")
        if os.path.exists(NARRATION_FILE):
            with st.expander("Read the transcript"):
                with open(NARRATION_FILE, encoding="utf-8") as f:
                    st.write(f.read())

    section("Ask the dashboard")
    st.info("This helper follows fixed rules and calculates its answers from the filtered data. "
            "It is not an AI model.", icon=":material/info:")
    if "chat" not in st.session_state:
        clear_chat()
    history = st.container()
    question = st.chat_input("Ask about the selected data, e.g. Which department has the highest stress?")
    if question:
        st.session_state["chat"].append({"role": "user", "content": question})
        st.session_state["chat"].append({"role": "assistant", "content": answer(question, current, previous)})
    with history:
        for message in st.session_state["chat"]:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    st.button("Clear chat", on_click=clear_chat, icon=":material/delete:")
