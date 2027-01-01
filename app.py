"""
Streamlit application, graphic UI for the quiz.
"""

import streamlit as st
import pandas as pd
import random
import plotly.express as px
from pathlib import Path
from streamlit_image_select import image_select
from themes import (THEMES, get_palette, get_theme,
    get_chart_theme, get_continuous_scale, style_dataframe)
import database as db
import quiz
import viz

MAX_QUESTIONS = 20


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Tänktwist Quiz",
    page_icon="🧠",
    layout="wide",
)

supabase = db.get_supabase_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "selected_logo" not in st.session_state:
    st.session_state.selected_logo = "Text"

if "selected_theme" not in st.session_state:
    st.session_state.selected_theme = "Scientific"

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

if "player" not in st.session_state:
    st.session_state.player = None

if "quiz_started" not in st.session_state:
    st.session_state.quiz_started = False

if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []

if "quiz_finished" not in st.session_state:
    st.session_state.quiz_finished = False

#--------------------
# Functions
#----------------------
def build_category_stats(user_id, attempt_id, answers):
    """Build aggregated quiz results for each category.
        For writing to sql table quiz_category_stats
       """
    stats = {}

    for answer in answers:
        category_id = answer["category_id"]

        if category_id not in stats:
            stats[category_id] = {
                "attempt_id": attempt_id,
                "user_id": user_id,
                "category_id": category_id,
                "correct_answers": 0,
                "wrong_answers": 0
            }

        if answer["correct"]:
            stats[category_id]["correct_answers"] += 1
        else:
            stats[category_id]["wrong_answers"] += 1

    return list(stats.values())


def format_leaderboard(data):
    """Format leaderboard for display."""

    rows = []

    for player in data:
        position = player["position"]

        if position == 1:
            position = "🥇"
        elif position == 2:
            position = "🥈"
        elif position == 3:
            position = "🥉"

        rows.append({
            "Position": position,
            "Namn": player["username"],
            "Bästa omgång": (
                f'{player["best_score"]}/'
                f'{player["best_total_questions"]}'
            ),
            "Totalpoäng": player["total_score"]
        })

    return pd.DataFrame(rows)


def prepare_progress_data(progress_data, selected_series):
    """Prepare daily accuracy data for the progress chart."""

    attempts = pd.DataFrame(progress_data["attempts"])

    if attempts.empty:
        return pd.DataFrame(columns=["date", "series", "accuracy"])

    attempts["date"] = (
        pd.to_datetime(attempts["completed_at"], utc=True)
        .dt.tz_convert("Europe/Stockholm")
        .dt.date
    )

    total = (
        attempts.groupby("date")
        .agg(
            correct=("score", "sum"),
            answered=("total_questions", "sum")
        )
        .reset_index()
    )

    total["accuracy"] = total["correct"] / total["answered"] * 100
    total["series"] = "Total"

    results = [total[["date", "series", "accuracy"]]]

    if progress_data["category_stats"]:
        stats = pd.DataFrame(progress_data["category_stats"])
        categories = pd.DataFrame(progress_data["categories"])

        stats = stats.merge(categories, on="category_id")
        stats = stats.merge(
            attempts[["attempt_id", "date"]],
            on="attempt_id"
        )

        category_data = (
            stats.groupby(["date", "name"])
            .agg(
                correct=("correct_answers", "sum"),
                wrong=("wrong_answers", "sum")
            )
            .reset_index()
        )

        category_data["accuracy"] = (
            category_data["correct"]
            / (category_data["correct"] + category_data["wrong"])
            * 100
        )

        category_data = category_data.rename(columns={"name": "series"})
        results.append(category_data[["date", "series", "accuracy"]])

    data = pd.concat(results, ignore_index=True)

    return data[data["series"].isin(selected_series)]


def prepare_category_data(progress_data):
    """Prepare aggregated correct and incorrect answers by category."""

    stats = pd.DataFrame(progress_data["category_stats"])
    categories = pd.DataFrame(progress_data["categories"])

    if stats.empty:
        return pd.DataFrame(
            columns=["name", "correct_answers", "wrong_answers"]
        )

    stats = stats.merge(categories, on="category_id")

    return (
        stats.groupby("name", as_index=False)
        [["correct_answers", "wrong_answers"]]
        .sum()
    )


def prepare_activity_data(progress_data):
    attempts = pd.DataFrame(progress_data["attempts"])

    if attempts.empty:
        return pd.DataFrame(columns=["date", "games"])

    attempts["completed_at"] = (
        pd.to_datetime(attempts["completed_at"], utc=True)
        .dt.tz_convert("Europe/Stockholm")
    )

    daily = attempts.groupby(
        attempts["completed_at"].dt.date
    ).size()

    dates = pd.date_range(
        daily.index.min(),
        daily.index.max(),
        freq="D"
    )

    games = pd.Series(dates.date).map(daily).fillna(0).astype(int)

    return pd.DataFrame({
        "date": dates,
        "games": games
    })




# CSS styling for themes showcase
# NOT RECOMMENDED. use config.toml instead and stick to dark and light themes
def apply_theme(theme_name):
    """Apply the selected theme to Streamlit components."""

    theme = get_theme(theme_name)
    mode = "dark" if st.context.theme.type == "dark" else "light"
    c = theme[mode]

    app_bg = c.get("app_background", c["card_background"])
    sidebar_bg = c.get("sidebar_background", c["expander_background"])
    text = c.get("text", c["input_text"])

    st.html(f"""
    <style>
    /* App, header, sidebar */
    .stApp, [data-testid="stHeader"] {{
        background-color: {app_bg};
        color: {text};
    }}
    [data-testid="stSidebar"] {{
        background-color: {sidebar_bg};
    }}
    .stApp :is(h1, h2, h3, h4, h5, h6),
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] {{
        color: {text};
    }}

    /* Buttons */
    :is(.stButton, .stDownloadButton, .stFormSubmitButton) button {{
        background-color: {c["button_background"]};
        border: 1px solid {c["button_border"]};
        border-radius: {theme["button_radius"]};
        font-weight: 600;
    }}
    :is(.stButton, .stDownloadButton, .stFormSubmitButton) button :is(p, span) {{
        color: {c["button_text"]};
    }}
    :is(.stButton, .stDownloadButton, .stFormSubmitButton) button:hover {{
        filter: brightness(1.12);
        border-color: {c["button_border"]};
    }}

    /* Progress bar */
    [data-testid="stProgressBarTrack"] {{
        background-color: {c["input_background"]};
    }}
    [data-testid="stProgressBarTrack"] > div {{
        background-color: {c["selection_accent"]};
    }}

    /* Text input, text area, selectbox, multiselect */
    [data-testid="stTextInputRootElement"],
    [data-testid="stTextAreaRootElement"],
    :is(.stSelectbox, .stMultiSelect) [role="group"]:has(input) {{
        background-color: {c["input_background"]};
        border: 1px solid {c["input_border"]};
        border-radius: {c["input_radius"]};
    }}
    [data-testid="stTextInputRootElement"]:focus-within,
    [data-testid="stTextAreaRootElement"]:focus-within,
    :is(.stSelectbox, .stMultiSelect) [role="group"]:has(input):focus-within {{
        border-color: {c["input_focus"]};
        box-shadow: 0 0 0 1px {c["input_focus"]};
    }}
    :is(.stTextInput, .stSelectbox, .stMultiSelect) input,
    .stTextArea textarea {{
        background-color: transparent;
        color: {c["input_text"]};
        -webkit-text-fill-color: {c["input_text"]};
        caret-color: {c["input_text"]};
    }}
    :is(.stSelectbox, .stMultiSelect) svg {{
        color: {c["input_text"]};
    }}

    /* Multiselect tags */
    .stMultiSelect [data-tag] {{
        background-color: {c["selection_accent"]};
    }}
    .stMultiSelect [data-tag] * {{
        color: {c["button_text"]};
    }}

    /* Dropdown (rendered outside the widget) */
    [data-testid="stSelectboxVirtualDropdown"],
    [data-testid="stMultiSelectDropdown"],
    :is([data-testid="stSelectboxVirtualDropdown"], [data-testid="stMultiSelectDropdown"]) [role="listbox"] {{
        background-color: {c["input_background"]};
    }}
    [role="option"], [role="option"] * {{
        color: {c["input_text"]};
    }}
    [role="option"]:is(:hover, [data-focused]) [data-item-hl] {{
        background-color: {c["selection_background"]};
        color: {c["selection_text"]};
    }}

    /* Radio: outer circle and inner dot */
    [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) {{
        background-color: {c["input_border"]};
    }}
    [data-testid="stRadioOption"][data-selected] > div > div:first-child:not([data-testid]) {{
        background-color: {c["selection_accent"]};
    }}
    [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]) > div {{
        background-color: {c["input_background"]};
    }}

    /* Checkbox */
    [data-testid="stCheckbox"][data-selected] label > span + div {{
        background-color: {c["selection_accent"]};
        border-color: {c["selection_accent"]};
    }}

    /* Expanders */
    [data-testid="stExpander"] details {{
        background-color: {c["expander_background"]};
        border: 1px solid {c["expander_border"]};
        border-radius: {theme["base_radius"]};
    }}

    /* Containers with key="card..." */
    [class*="st-key-card"] {{
        background-color: {c["card_background"]};
        border-color: {c["card_border"]};
        border-radius: {theme["base_radius"]};
    }}
    /* Number input and date input */
    [data-testid="stNumberInputContainer"],
    [data-testid="stDateInputField"] {{
        background-color: {c["input_background"]};
        border: 1px solid {c["input_border"]};
        border-radius: {c["input_radius"]};
    }}
    [data-testid="stNumberInputContainer"]:focus-within,
    [data-testid="stDateInputField"]:focus-within {{
        border-color: {c["input_focus"]};
    }}
    [data-testid="stNumberInputContainer"] :is(input, button),
    [data-testid="stDateInputField"] :is([role="spinbutton"], [data-type="literal"], button) {{
        background-color: transparent;
        color: {c["input_text"]};
        -webkit-text-fill-color: {c["input_text"]};
    }}

    /* Tabs */
    [data-testid="stTab"][data-selected] p {{
        color: {c["selection_accent"]};
    }}
    [data-testid="stTab"][data-selected] > div[data-rac] {{
        background-color: {c["selection_accent"]};
    }}
    </style>
    """)

    # Fonts (Source Sans is built into Streamlit and needs no loading)
    body_font = theme["font"]
    heading_font = theme.get("heading_font", body_font)
    imports = "".join(
        f'@import url("https://fonts.googleapis.com/css2?family={name}:wght@400;600;700&display=swap");'
        for name in {body_font, heading_font} - {"Source Sans"}
    )
    if imports:
        st.html(f"""
        <style>
        {imports}
        .stApp, .stApp :is(p, li, label, input, textarea, button, th, td),
        [role="option"] {{
            font-family: "{body_font}", "Source Sans", sans-serif !important;
        }}
        .stApp :is(h1, h2, h3, h4, h5, h6) {{
            font-family: "{heading_font}", "Source Sans", sans-serif !important;
        }}
        </style>
        """)




apply_theme(st.session_state.selected_theme)


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
LOGO_DIR = BASE_DIR / "images"


# --------------------------------------------------
# LOGOS
# --------------------------------------------------

LOGOS = {
    "Text": "tanktwist_text.gif",
    "Virvel": "tanktwist_virvel.gif",
    "Atom": "tanktwist_atom.gif",
    "Box": "tanktwist_box.gif",
    "Hjärna": "tanktwist_hjarna.gif",
    "Pokal": "tanktwist_pokal.gif",
    }

LOGO_THEME_SUFFIX = {"Scientific": "", "Nordic": "_nordic", "YlOrBr": "_autumn",}



LOGO_NAMES = list(LOGOS.keys())
LOGO_THUMB_PATHS = [str(LOGO_DIR / f"{Path(filename).stem}_thumb.gif") for filename in LOGOS.values()]




# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("Tänktwist Quiz")
    st.divider()

    # Theme selection
    st.write('Ljust och mörkt läge kan ändras via ⋮ (trepunktsmenyn) uppe till höger.')
    st.button("Uppdatera",type="primary",size="large",width="stretch",)
    st.subheader("Välj tema")

    st.radio("Tema", options=list(THEMES.keys()), key="selected_theme", label_visibility="collapsed",)

    theme_settings = get_theme(st.session_state.selected_theme)
    palette = get_palette(st.session_state.selected_theme)

    st.caption(theme_settings["description"])



    st.divider()

    # Logo selection
    st.subheader("Välj logotyp")

    selected_index = image_select(
        label="",
        images=LOGO_THUMB_PATHS,
        captions=LOGO_NAMES,
        index=LOGO_NAMES.index(st.session_state.selected_logo),
        use_container_width=False,
        return_value="index",
        key="logo_picker",
    )

    if selected_index is not None and selected_index >= 0:
        st.session_state.selected_logo = LOGO_NAMES[selected_index]

    st.caption(f"Vald logotyp: {st.session_state.selected_logo}")


# --------------------------------------------------
# TABS
# --------------------------------------------------

main_tab, statistics_tab, admin_tab, test_tab, about_tab = st.tabs(['Quiz', 'Highscore / Statistik', 'Admin Meny', 'Komponent-test', 'Om'])


# --------------------------------------------------
# MAIN Tab
# --------------------------------------------------

with main_tab:

    # st.title("Välkommen till Tänktwist Quiz")

    logo_filename = Path(LOGOS[st.session_state.selected_logo])
    logo_suffix = LOGO_THEME_SUFFIX[st.session_state.selected_theme]
    logo_path = LOGO_DIR / f"{logo_filename.stem}{logo_suffix}{logo_filename.suffix}"

    left, center, right = st.columns([1, 2, 1])

    with center:
        st.image(str(logo_path))

    st.divider()

    # --------------------------------------------------
    # PLAYER PROFILE
    # --------------------------------------------------

    if st.session_state.player is None:

        st.subheader("Spelarprofil")

        with st.form("player_form"):
            username = st.text_input(
                "Ange ditt namn",
                placeholder="Ditt namn..."
            )

            submitted = st.form_submit_button(
                "Fortsätt",
                type="primary"
            )

        if submitted:

            username = username.strip().lower().title()

            if not username:
                st.warning("Ange ett namn.")

            else:
                profile = db.get_profile(supabase, username)

                if profile is None:
                    profile = db.create_profile(supabase, username)

                st.session_state.player = profile
                st.rerun()

    else:

        player = st.session_state.player

        st.subheader(f"Inloggad som: {player['username']}")

        if st.button("Byt spelare"):
            st.session_state.player = None
            st.rerun()

        st.divider()



        # --------------------------------------------------
        # QUIZ SETTINGS
        # --------------------------------------------------
        st.header("Starta ett quiz")

        categories = db.get_categories(supabase)
        all_questions = db.get_questions(supabase)

        category_lookup = {
            category["name"]: category["category_id"]
            for category in categories
        }

        category_names = list(category_lookup.keys())

        if not category_names:
            st.warning("Det finns inga kategorier ännu.")

        else:
            selected_categories = st.multiselect(
                "Välj kategorier",
                options=category_names,
                default=category_names,
                key="quiz_categories"
            )

            selected_category_ids = [
                category_lookup[name]
                for name in selected_categories
            ]

            available_questions = [
                question
                for question in all_questions
                if question["category_id"] in selected_category_ids
            ]

            max_questions = min(MAX_QUESTIONS, len(available_questions))

            if max_questions == 0:
                st.warning("Den valda kategorin saknar frågor.")

            elif max_questions == 1:
                number_of_questions = 1
                st.info("Kategorin har endast en fråga.")

            else:
                number_of_questions = st.slider(
                    "Antal frågor",
                    min_value=1,
                    max_value=max_questions,
                    value=min(10, max_questions),
                    key="quiz_number_of_questions"
                )

            if available_questions:
                st.caption(
                    f"{len(available_questions)} frågor tillgängliga "
                    f"i {len(selected_categories)} valda kategorier."
                )

                if st.button(
                    "Starta quiz",
                    type="primary",
                    use_container_width=True
                ):
                    st.session_state.quiz_questions = random.sample(
                        available_questions,
                        number_of_questions
                    )
                    st.session_state.quiz_attempt_id = None
                    st.session_state.quiz_category_stats_saved = False
                    st.session_state.quiz_index = 0
                    st.session_state.quiz_answers = []
                    st.session_state.quiz_score = 0
                    st.session_state.quiz_started = True
                    st.session_state.quiz_finished = False

                    st.rerun()


        # --------------------------------------------------
        # QUIZ QUESTIONS
        # --------------------------------------------------

        if st.session_state.quiz_started:

            questions = st.session_state.quiz_questions
            question_index = st.session_state.quiz_index
            total_questions = len(questions)

            question = questions[question_index]

            st.divider()

            st.subheader(
                f"Fråga {question_index + 1} av {total_questions}"
            )

            progress = len(st.session_state.quiz_answers) / total_questions

            st.progress(
                progress,
                text=f"{len(st.session_state.quiz_answers)} av {total_questions} besvarade"
            )

            st.markdown(f"### {question['question_text']}")

            with st.form(f"question_form_{question_index}"):

                selected_answer = st.radio(
                    "Välj ditt svar",
                    options=question["options"],
                    index=None,
                    key=f"quiz_answer_{question_index}",
                    label_visibility="collapsed"
                )

                submitted = st.form_submit_button(
                    "Bekräfta svar",
                    type="primary",
                    use_container_width=True
                )

            if submitted:

                if selected_answer is None:
                    st.warning("Välj ett svar innan du fortsätter.")

                else:
                    correct = (
                        selected_answer == question["correct_answer"]
                    )

                    st.session_state.quiz_answers.append({
                        "question_id": question["question_id"],
                        "category_id": question["category_id"],
                        "question_text": question["question_text"],
                        "selected_answer": selected_answer,
                        "correct_answer": question["correct_answer"],
                        "correct": correct})

                    if correct:
                        st.session_state.quiz_score += 1

                    st.session_state.quiz_index += 1

                    if st.session_state.quiz_index >= total_questions:
                        st.session_state.quiz_started = False
                        st.session_state.quiz_finished = True

                    st.rerun()

        elif st.session_state.quiz_finished:

            st.success("Du har svarat på alla frågor!")

            score = st.session_state.quiz_score
            total = len(st.session_state.quiz_questions)
            answers = st.session_state.quiz_answers

            st.write(f"Resultat: {score} av {total} rätt.")

            # Save the quiz attempt once
            if st.session_state.quiz_attempt_id is None:

                category_ids = {
                    question["category_id"]
                    for question in st.session_state.quiz_questions
                }

                category_id = (
                    next(iter(category_ids))
                    if len(category_ids) == 1
                    else None
                )

                try:
                    attempt_id = db.save_quiz_attempt(
                        supabase,
                        st.session_state.player["user_id"],
                        score,
                        total,
                        category_id
                    )

                    st.session_state.quiz_attempt_id = attempt_id

                except Exception as error:
                    st.error(f"Kunde inte spara quizresultatet: {error}")

            # Save category statistics once
            if (
                st.session_state.quiz_attempt_id is not None
                and not st.session_state.quiz_category_stats_saved
            ):

                try:
                    stats = build_category_stats(
                        st.session_state.player["user_id"],
                        st.session_state.quiz_attempt_id,
                        answers
                    )

                    db.save_category_stats(supabase, stats)

                    st.session_state.quiz_category_stats_saved = True
                    st.success("Quizresultatet har sparats!")

                except Exception as error:
                    st.error(f"Kunde inte spara kategoristatistiken: {error}")




        # --------------------------------------------------
        # PLAYER STATISTICS
        # --------------------------------------------------
        st.divider()
        st.divider()

        st.subheader("Din statistik:")

        if st.session_state.player:
            progress = db.get_progress_data(
                supabase,
                st.session_state.player["user_id"]
            )

            if progress["attempts"]:
                category_names = [
                    category["name"]
                    for category in progress["categories"]
                    if any(
                        stat["category_id"] == category["category_id"]
                        for stat in progress["category_stats"]
                    )
                ]

                palette = get_palette(st.session_state.selected_theme)
                color_scale = get_continuous_scale(st.session_state.selected_theme)

                col1, col2 = st.columns(2)

                # Progress chart
                with col1:
                    with st.container(border=True):
                        st.markdown("##### Utveckling över tid")

                        selected_series = st.multiselect(
                            "Serier",
                            options=["Total", *category_names],
                            default=["Total"],
                            max_selections=7,
                            key="progress_series",
                            width="stretch"
                        )

                        if selected_series:
                            chart_data = prepare_progress_data(
                                progress,
                                selected_series
                            )

                            fig = viz.plot_progress(
                                chart_data,
                                palette=palette,
                                height=316
                            )

                            st.plotly_chart(
                                fig,
                                use_container_width=True
                            )

                # Category sunburst
                with col2:
                    with st.container(border=True):
                        st.markdown("##### Andel rätt")

                        category_data = prepare_category_data(progress)

                        if not category_data.empty:
                            fig = viz.plot_category_sunburst(
                                category_data,
                                color_scale=color_scale
                            )

                            st.plotly_chart(
                                fig,
                                use_container_width=True
                            )
                        else:
                            st.info("Det finns ännu ingen kategoristatistik.")

                # Activity heatmap
                with col1:
                    with st.container(border=True):
                        st.markdown("##### Quizaktivitet")

                        activity_data = prepare_activity_data(progress)

                        fig = viz.plot_activity_heatmap(
                            activity_data,
                            color_scale=color_scale,
                            height=400
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                # Category average chart
                with col2:
                    with st.container(border=True):
                        st.markdown("##### Genomsnittligt resultat per kategori")

                        fig = viz.plot_category_average(
                            category_data,
                            height=400
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

            else:
                st.info("Du har ännu inte genomfört något quiz.")

        else:
            st.info("Logga in för att se din personliga statistik.")


#---------------------------------------------------------
# Component test tab, dummby buttons for demo purpase
#-----------------------------------------------------

with test_tab:

    st.header('Dummy-knappar i test/demosyfte')
    st.write("Streamlit version:", st.__version__)

    st.button(
        "Tryck här",
        type="primary",
        size="large",
        width="stretch",
    )

    st.text_area(
        "Skriv här",
        height=180,
        placeholder="Skriv ditt svar här...",
        key="test_answer",
        label_visibility="visible",
    )

    df_test = pd.DataFrame({
        "Kategori": ["A", "B", "C", "D", "E", "F"],
        "Värde": [10, 20, 15, 25, 18, 30],
    })

    st.subheader("Tema komponent-tester")

    col1, col2 = st.columns(2)

    with col1:
        st.selectbox(
            "Selectbox",
            ["Scientific", "Nordic", "YlOrBr"],
            key="test_selectbox",
        )

        st.radio(
            "Radio buttons",
            ["Option 1", "Option 2", "Option 3"],
            key="test_radio",
        )

        st.text_area(
            "Text area",
            "Testing the selected theme.",
            key="test_text_area",
        )

        st.slider(
            "Slider",
            min_value=0,
            max_value=100,
            value=50,
            key="test_slider",
        )

        st.checkbox(
            "Checkbox",
            key="test_checkbox",
        )

        st.toggle(
            "Toggle",
            key="test_toggle",
        )

    with col2:
        with st.expander("Expander test"):
            st.write("Testing the expander background and border.")

        with st.container(border=True, key='card_test'):
            st.markdown("**Bordered container test**")
            st.write("Testing the card background, border and radius.")

        st.multiselect(
            "Multiselect",
            ["Scientific", "Nordic", "YlOrBr"],
            default=["Scientific"],
            key="test_multiselect",
        )

        st.number_input(
            "Number input",
            min_value=0,
            max_value=100,
            value=25,
            key="test_number",
        )

        st.date_input(
            "Date input",
            key="test_date",
        )

    tab1, tab2, tab3 = st.tabs(["Tab 1", "Tab 2", "Tab 3"])

    with tab1:
        st.write("Tab 1 content")

    with tab2:
        st.write("Tab 2 content")

    with tab3:
        st.write("Tab 3 content")

    st.progress(65, text="Progress bar test")

    st.dataframe(
    style_dataframe(df_test, st.session_state.selected_theme),
    width="stretch",   
    hide_index=True,)

    fig = px.bar(
        df_test,
        x="Kategori",
        y="Värde",
        color="Kategori",
        color_discrete_sequence=palette,
        title="Testdiagram",
    )

    chart_theme = get_chart_theme(st.session_state.selected_theme)

    fig.update_layout(
        colorway=chart_theme["colorway"],
        plot_bgcolor=chart_theme["plot_bgcolor"],
        paper_bgcolor=chart_theme["paper_bgcolor"],
        font=dict(
            family=chart_theme["font_family"],
            color=chart_theme["font_color"],
        ),
        xaxis=dict(
            gridcolor=chart_theme["grid_color"],
            linecolor=chart_theme["axis_color"],
        ),
        yaxis=dict(
            gridcolor=chart_theme["grid_color"],
            linecolor=chart_theme["axis_color"],
        ),
    )

    st.plotly_chart(fig, width="stretch", theme=None)

# --------------------------------------------------
# HIGHSCORE / STATISTICS
# --------------------------------------------------

with statistics_tab:
    st.header("Highscore / Statistik")

    # Highscore

    st.subheader("Highscore")
    leaderboard = db.get_leaderboard(supabase)

    if leaderboard:
        st.dataframe(
            format_leaderboard(leaderboard),
            hide_index=True,
            use_container_width=True)
        
    else:
        st.info("Det finns ännu inga quizresultat.")

    # Global statistics

    st.divider()
    st.subheader("Global statistik")

# --------------------------------------------------
# ADMIN tab
# --------------------------------------------------

with admin_tab:
    st.title("Administration")

    if not st.session_state.admin_authenticated:
        password = st.text_input(
            "Administratörslösenord",
            type="password",
            autocomplete="current-password"
        )

        if st.button("Logga in"):
            if password == quiz.PASSWORD:
                st.session_state.admin_authenticated = True
                st.rerun()
            else:
                st.error("Felaktigt lösenord.")

    else:
        if st.button("Logga ut"):
            st.session_state.admin_authenticated = False
            st.rerun()

        questions_tab, categories_tab = st.tabs(["Frågor", "Kategorier"])

        #-------------------------------------------
        # Questions admin
        #--------------------------------------------
        
        with questions_tab:
            st.subheader("Hantera frågor")

            questions = db.get_questions(supabase)
            categories = db.get_categories(supabase)

            category_lookup = {
                category["category_id"]: category["name"]
                for category in categories
            }

            category_id_lookup = {
                category["name"]: category["category_id"]
                for category in categories
            }

            category_names = list(category_id_lookup.keys())

            # --------------------------------------------------
            # ADD NEW QUESTION
            # --------------------------------------------------

            st.write("**Lägg till ny fråga**")

            if not category_names:
                st.info("Lägg till en kategori innan du skapar frågor.")

            else:
                with st.form("add_question_form"):
                    new_category = st.selectbox(
                        "Kategori",
                        options=category_names
                        )

                    new_question = st.text_input("Fråga").strip()

                    col_a, col_b = st.columns(2)

                    with col_a:
                        new_answer_a = st.text_input("Svar A").strip()
                        new_answer_b = st.text_input("Svar B").strip()

                    with col_b:
                        new_answer_c = st.text_input("Svar C").strip()
                        new_answer_d = st.text_input("Svar D").strip()

                    new_correct_answer = st.selectbox(
                        "Rätt svar",
                        options=["A", "B", "C", "D"]
                    )

                    add_submitted = st.form_submit_button("Lägg till fråga")

                if add_submitted:
                    answers = [new_answer_a.strip(), new_answer_b.strip(), new_answer_c.strip(),new_answer_d.strip()]

                    if not new_question.strip() or not all(answers):
                        st.warning("Fyll i frågan och samtliga fyra svar.")

                    else:
                        db.add_question(
                            supabase,
                            {"category_id": category_id_lookup[new_category],
                            "question_text": new_question.strip(),
                            "question_type": "mcq",
                            "options": answers,
                            "correct_answer": answers[["A", "B", "C", "D"].index(new_correct_answer)]})

                        st.success("Frågan har lagts till.")
                        st.rerun()

            # --------------------------------------------------
            # EDIT EXISTING QUESTIONS
            # --------------------------------------------------

            st.divider()
            st.write("**Befintliga frågor, ändringar görs direkt i tabellen.**")

            if questions and category_names:

                original_questions = {question["question_id"]: question for question in questions}

                questions_data = []

                for question in questions:
                    options = question["options"]
                    correct_answer = question["correct_answer"]

                    correct_letter = None

                    if correct_answer in options:
                        correct_letter = ["A", "B", "C", "D"][options.index(correct_answer)]

                    questions_data.append({
                        "ID": question["question_id"],
                        "Kategori": category_lookup.get(question["category_id"]),
                        "Fråga": question["question_text"],
                        "Svar A": options[0],
                        "Svar B": options[1],
                        "Svar C": options[2],
                        "Svar D": options[3],
                        "Rätt svar": correct_letter,
                        "Ta bort": False})

                questions_df = pd.DataFrame(questions_data)

                edited_df = st.data_editor(
                    questions_df,
                    hide_index=True,
                    use_container_width=True,
                    num_rows="fixed",
                    disabled=["ID"],
                    column_config={
                        "ID": st.column_config.NumberColumn("ID",disabled=True),
                        "Kategori": st.column_config.SelectboxColumn(
                            "Kategori",
                            options=category_names,
                            required=True
                        ),
                        "Fråga": st.column_config.TextColumn("Fråga"),
                        "Svar A": st.column_config.TextColumn("Svar A"),
                        "Svar B": st.column_config.TextColumn("Svar B"),
                        "Svar C": st.column_config.TextColumn("Svar C"),
                        "Svar D": st.column_config.TextColumn("Svar D"),
                        "Rätt svar": st.column_config.SelectboxColumn(
                            "Rätt svar",
                            options=["A", "B", "C", "D"],
                            required=True
                        ),
                        "Ta bort": st.column_config.CheckboxColumn("Ta bort")
                    },
                    key="questions_editor")

                col_save, col_delete = st.columns(2)

                with col_save:
                    save_clicked = st.button("Spara ändringar",use_container_width=True)

                with col_delete:
                    delete_clicked = st.button("Ta bort markerade", use_container_width=True)

                # --------------------------------------------------
                # SAVE CHANGES
                # --------------------------------------------------

                if save_clicked:
                    edited_questions = []
                    valid = True

                    for _, row in edited_df.iterrows():
                        question_id = row["ID"]
                        original = original_questions[question_id]

                        category_name = row["Kategori"]
                        answers = [row["Svar A"], row["Svar B"], row["Svar C"], row["Svar D"]]
                        correct_letter = row["Rätt svar"]

                        if (
                            not category_name
                            or any(pd.isna(answer) or not str(answer).strip() for answer in answers)
                            or correct_letter not in ["A", "B", "C", "D"]
                        ):
                            valid = False
                            break

                        correct_answer = answers[["A", "B", "C", "D"].index(correct_letter)]

                        edited_questions.append({
                            "question_id": question_id,
                            "category_id": category_id_lookup[category_name],
                            "question_text": row["Fråga"],
                            "question_type": original["question_type"],
                            "options": answers,
                            "correct_answer": correct_answer
                        })

                    if valid:
                        db.sync_questions(supabase, edited_questions)
                        st.success("Ändringarna har sparats.")
                        st.rerun()
                    else:
                        st.error("Kontrollera att alla frågor och svar är ifyllda.")

                # --------------------------------------------------
                # DELETE SELECTED QUESTIONS
                # --------------------------------------------------

                if delete_clicked:
                    edited_questions = []

                    for _, row in edited_df.iterrows():
                        if not row["Ta bort"]:
                            question_id = row["ID"]
                            original = original_questions[question_id]

                            answers = [row["Svar A"], row["Svar B"], row["Svar C"], row["Svar D"]]

                            correct_letter = row["Rätt svar"]

                            if correct_letter not in ["A", "B", "C", "D"]:
                                st.error(f"Fråga {question_id} saknar ett giltigt rätt svar.")
                                break

                            edited_questions.append({
                                "question_id": question_id,
                                "category_id": category_id_lookup[row["Kategori"]],
                                "question_text": row["Fråga"],
                                "question_type": original["question_type"],
                                "options": answers,
                                "correct_answer": answers[
                                    ["A", "B", "C", "D"].index(correct_letter)
                                ]})

                    else:
                        if len(edited_questions) < len(questions):
                            db.sync_questions(supabase, edited_questions)
                            st.success("Markerade frågor har tagits bort.")
                            st.rerun()
                        else:
                            st.info("Inga frågor är markerade för borttagning.")

            elif not questions:
                st.info("Det finns inga frågor ännu.")


        # -----------------------------------------
        # Categories admin
        # ----------------------------------------

        with categories_tab:
            st.subheader("Hantera kategorier")

            with st.form("add_category_form"):
                category_name = st.text_input("Kategorinamn")
                submitted = st.form_submit_button("Lägg till kategori")

            if submitted:
                category_name = category_name.strip().lower()

                if not category_name:
                    st.warning("Ange ett kategorinamn.")

                else:
                    existing_categories = db.get_categories(supabase)

                    if any(
                        category["name"].strip().lower() == category_name
                        for category in existing_categories
                    ):
                        st.warning("Kategorin finns redan.")

                    else:
                        db.add_category(supabase, category_name)
                        st.success(f"Kategorin '{category_name}' har lagts till.")
                        st.rerun()

            st.divider()
            st.write("**Befintliga kategorier**")

            categories = db.get_categories(supabase)

            if categories:
                st.dataframe(
                    pd.DataFrame(categories)[["name"]],
                    hide_index=True,
                    use_container_width=True
                )
            else:
                st.info("Det finns inga kategorier ännu.")



#--------------------------------------------------
# About tab
#--------------------------------------------------

with about_tab:
    with st.container(border=True, key="card_about"):
        st.subheader("Om Projektet")
        st.markdown(
            "Tänktwist Quiz är mitt portfolioprojekt och började som en "
            "kommandoradsapplikation (CLI) i Python. Den har byggts vidare till en "
            "webbapp där målet är ett quiz med flervalsfrågor, "
            "valbara kategorier, slumpad frågeordning och topplista i ett grafiskt interface."
            "Både personlig och global statistik i form av dashboards, med databaslagring och webpublicering. "
            "AI har använts som stöd vid skapandet av appens animerade logotyper."
        )

        st.markdown("#### Teknik och databas")
        st.markdown(
            "- **Python** med objektorienterad programmering\n"
            "- **Streamlit** för webbgränssnittet och Streamlit Community Cloud för driften\n"
            "- **Supabase** (PostgreSQL) med Row Level Security för querys, "
            "användare och resultat\n"
            "- **Plotly** för interaktiva diagram.\n"
            "- **GitHub** för versionshantering"
        )


        st.markdown("#### Visualiseringar")
        st.markdown(
            "Projektet följer min visualiseringspolicy, med fokus på "
            "tydlighet, tillgänglighet vid färgseendedefekter, läsbarhet i "
            "gråskala och att data inte förvrängs. Grundpaletten är en "
            "anpassad version av Okabe–Ito som testas mot andra vanliga teman."
        )

        st.link_button(
            "Läs visualiseringspolicyn",
            "https://github.com/Hakan-Fridlund/quiz/blob/main/visualization_policy.md",
        )
        st.divider()

        left, center, right = st.columns([1, 2, 1])

        with center:
            st.markdown(
        """
        <div style="text-align: center; font-size: 0.85rem;">
            TänkTwist · Quizapplikation byggd med Python och Streamlit<br>
            © 2026 Håkan Fridlund
        </div>
        """,
            unsafe_allow_html=True,)