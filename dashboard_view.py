"""
Dashboard view for rendering the main dashboard layout.
"""
import pandas as pd
import streamlit as st
from streamlit_elements import dashboard, elements, mui, nivo

import viz



def calculate_dashboard_data(global_data, period, selected_categories):
    """Calculate filtered values for the global dashboard."""

    attempts = global_data["attempts"]
    category_stats = global_data["category_stats"]
    profiles = global_data["profiles"]
    categories = global_data["categories"]
    category_ids = {category["name"]: category["category_id"] for category in categories}
    all_category_ids = set(category_ids.values())
    selected_category_ids = {category_ids[name] for name in selected_categories}
    now = pd.Timestamp.now(tz="Europe/Stockholm")

    if period == "Idag":
        start_date = now.normalize()
    elif period == "Senaste 7 dagarna":
        start_date = now - pd.Timedelta(days=7)
    elif period == "Senaste 30 dagarna":
        start_date = now - pd.Timedelta(days=30)
    elif period == "Senaste 90 dagarna":
        start_date = now - pd.Timedelta(days=90)
    elif period == "I år":
        start_date = now.normalize().replace(month=1, day=1)
    else:
        start_date = None

    filtered_attempts = []

    for attempt in attempts:
        completed_at = pd.to_datetime(attempt["completed_at"], utc=True).tz_convert("Europe/Stockholm")

        if start_date is None or completed_at >= start_date:
            filtered_attempts.append(attempt)

    filtered_attempt_ids = {attempt["attempt_id"] for attempt in filtered_attempts}
    period_stats = [stat for stat in category_stats if stat["attempt_id"] in filtered_attempt_ids]
    selected_stats = [stat for stat in period_stats if stat["category_id"] in selected_category_ids]
    total_players = len(profiles)

    all_categories_selected = (bool(selected_category_ids) and selected_category_ids == all_category_ids)
    if all_categories_selected:
        total_quizzes = len(filtered_attempts)
        total_correct = sum(attempt["score"] for attempt in filtered_attempts)
        total_questions = sum(attempt["total_questions"] for attempt in filtered_attempts)
    else:
        total_quizzes = len({stat["attempt_id"] for stat in selected_stats})
        total_correct = sum(stat["correct_answers"] for stat in selected_stats)
        total_questions = sum(stat["correct_answers"] + stat["wrong_answers"] for stat in selected_stats)

    average_result = (total_correct / total_questions * 100 if total_questions else 0)
    
    category_totals = {}
    for stat in period_stats:
        category_id = stat["category_id"]
        if category_id not in category_totals:
            category_totals[category_id] = {"correct": 0, "wrong": 0}
        category_totals[category_id]["correct"] += stat["correct_answers"]
        category_totals[category_id]["wrong"] += stat["wrong_answers"]


    category_results = []
    for category_id, totals in category_totals.items():
        answered = totals["correct"] + totals["wrong"]
        if answered:
            category_results.append({"name": next(category["name"] for category in categories
                    if category["category_id"] == category_id),"accuracy": totals["correct"] / answered * 100})

    easiest_category = (max(category_results, key=lambda x: x["accuracy"])["name"] if category_results else "–")
    hardest_category = (min(category_results, key=lambda x: x["accuracy"])["name"] if category_results else "–")

    question_totals = {}
    for stat in selected_stats:
        category_id = stat["category_id"]
        question_totals[category_id] = (question_totals.get(category_id, 0) + stat["correct_answers"] + stat["wrong_answers"])


    question_chart = [{"category": name, "questions": question_totals.get(category_id, 0)}
        for name, category_id in category_ids.items()
        if category_id in selected_category_ids]

    question_chart.sort(key=lambda item: item["questions"], reverse=True)

    question_chart.insert(0, {"category": "Total", "questions": sum(item["questions"] for item in question_chart)})

    return {"total_players": total_players, "total_quizzes": total_quizzes, "average_result": average_result,
        "easiest_category": easiest_category, "hardest_category": hardest_category, "question_chart": question_chart}


def render_kpi_card(key, title, value, description, theme_settings):
    """Render a single KPI card."""

    with mui.Paper(
        key=key,
        className="drag",
        variant="outlined",
        sx={
            "height": "100%",
            "width": "100%",
            "boxSizing": "border-box",
            "backgroundColor": theme_settings["card_background"],
            "borderColor": theme_settings["card_border"],
            "borderRadius": "8px",
            "padding": "16px",
            "display": "flex",
            "flexDirection": "column",
            "justifyContent": "space-between",
            "color": theme_settings["font_color"],
            "containerType": "inline-size",
            "cursor": "move",
            "userSelect": "none",
        },
    ):
        
        mui.Typography(
            title,
            className="drag",
            sx={
                "fontSize": "clamp(0.7rem, 5cqi, 1rem)",
                "fontWeight": 600,
                "whiteSpace": "nowrap",
                "overflow": "hidden",
                "textOverflow": "ellipsis",
                "color": theme_settings["font_color"],
                "textAlign": "center",
            },
        )

        mui.Typography(
            str(value),
            sx={
                "fontSize": "clamp(1.5rem, 10cqi, 2.5rem)",
                "fontWeight": 700,
                "textAlign": "center",
                "color": theme_settings["font_color"],
            },
        )

        mui.Typography(
            description,
            sx={
                "fontSize": "0.8rem",
                "textAlign": "center",
                "opacity": 0.75,
                "color": theme_settings["font_color"],
            },
        )



def render_dashboard(global_data, palette, theme_settings):

    # Filters
    category_names = [category["name"] for category in global_data["categories"]]
    col1, col2 = st.columns(2)

    with col1:
        period = st.selectbox("Tidsperiod",options=["Idag","Senaste 7 dagarna", "Senaste 30 dagarna",
                        "Senaste 90 dagarna", "I år","All tid",],index=5,key="dashboard_period",)

    with col2:
        selected_categories = st.multiselect("Kategori", options=category_names, default=category_names,
            placeholder="Välj kategorier", key="dashboard_categories", width="stretch", wrap=True)

    dashboard_data = calculate_dashboard_data(global_data, period, selected_categories)

    # Dashboard components
    layout = [
        dashboard.Item("players", 0, 0, 1, 1),
        dashboard.Item("quizzes", 5, 0, 2, 1),
        dashboard.Item("accuracy", 7, 0, 2, 1),
        dashboard.Item("easiest", 1, 0, 2, 1),
        dashboard.Item("hardest", 3, 0, 2, 1),
        dashboard.Item("questions", 0, 1, 6, 3),
    ]

    with elements("kpi_dashboard"):
        with dashboard.Grid(layout, draggableHandle=".drag"):
            render_kpi_card("players", "Spelare", dashboard_data["total_players"],
                "Registrerade spelare", theme_settings,)

            render_kpi_card("quizzes", "Genomförda quiz", dashboard_data["total_quizzes"],
                "Under vald period och kategorier", theme_settings,)

            render_kpi_card("accuracy", "Träffsäkerhet", f'{dashboard_data["average_result"]:.1f}%',
                "Andel rätta svar", theme_settings,)

            render_kpi_card("easiest", "Lättaste kategori", dashboard_data["easiest_category"],
                "Högst träffsäkerhet under perioden", theme_settings,)

            render_kpi_card( "hardest", "Svåraste kategori", dashboard_data["hardest_category"],
                "Lägst träffsäkerhet under perioden", theme_settings,)

            with mui.Box(key='questions', sx={"height": 260, "width": "100%", "minWidth": 0,}):
                viz.render_question_chart(
                dashboard_data["question_chart"],
                palette,
                theme_settings,)