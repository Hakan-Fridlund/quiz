import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from streamlit_image_select import image_select
from themes import THEMES, get_palette, get_theme, get_chart_theme, style_dataframe

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "selected_logo" not in st.session_state:
    st.session_state.selected_logo = "Text"

if "selected_theme" not in st.session_state:
    st.session_state.selected_theme = "Scientific"

#--------------------
# Functions
#----------------------

def apply_theme(theme_name):
    """Apply the selected theme to Streamlit components."""

    theme = get_theme(theme_name)
    mode = "dark" if st.context.theme.type == "dark" else "light"
    colors = theme[mode]

    st.html(f"""
    <style>
    .stApp {{
        --primary-color: {colors["selection_accent"]} !important;
    }}
    /* Buttons */
    .stButton > button {{
        background-color: {colors["button_background"]};
        color: {colors["button_text"]};
        border: 1px solid {colors["button_border"]};
        border-radius: {theme["button_radius"]};
        font-weight: 600;
    }}

    .stButton > button:hover {{
        filter: brightness(1.12);
        border-color: {colors["button_border"]};
    }}

    /* Text input */
    .stTextInput [data-baseweb="input"] {{
        background-color: {colors["input_background"]};
        border: 2px solid {colors["input_border"]};
        border-radius: {colors["input_radius"]};
        box-shadow: none;
    }}

    .stTextInput [data-baseweb="input"]:focus-within {{
        border-color: {colors["input_focus"]} !important;
        box-shadow: none !important;
        outline: none !important;
    }}

    .stTextInput input {{
        color: {colors["input_text"]};
        background-color: transparent;
        outline: none !important;
        box-shadow: none !important;
    }}

    /* Text area */
    .st-key-test_answer [data-baseweb="textarea"] {{
        background-color: {colors["input_background"]} !important;
        border: 2px solid {colors["input_border"]} !important;
        border-radius: {colors["input_radius"]} !important;
        box-shadow: none !important;
        outline: none !important;
        overflow: hidden;
    }}

    .st-key-test_answer textarea {{
        background-color: transparent !important;
        color: {colors["input_text"]} !important;
        border: none !important;
        border-radius: inherit !important;
        outline: none !important;
        box-shadow: none !important;
    }}

    .st-key-test_answer [data-baseweb="textarea"]:focus-within {{
        border-color: {colors["input_focus"]} !important;
        box-shadow: none !important;
        outline: none !important;
    }}

    .st-key-test_answer textarea:focus {{
        outline: none !important;
        box-shadow: none !important;
    }}

    /* Select boxes */
    .stSelectbox [data-baseweb="select"] > div {{
        background-color: {colors["input_background"]};
        color: {colors["input_text"]};
        border-color: {colors["input_border"]};
        border-radius: {colors["input_radius"]};
    }}

    /* Radio buttons */
    .stRadio [data-testid="stMarkdownContainer"] p {{
        color: {colors["selection_text"]};
    }}

    .stRadio input {{
        accent-color: {colors["selection_accent"]};
    }}

    /* Expanders */
    .stExpander {{
        background-color: {colors["expander_background"]};
        border: 1px solid {colors["expander_border"]};
        border-radius: {theme["base_radius"]};
    }}

    /* Bordered containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {colors["card_background"]};
        border-color: {colors["card_border"]};
        border-radius: {theme["base_radius"]};
    }}

    </style>
    """)




apply_theme(st.session_state.selected_theme)
# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Tänktwist Quiz",
    page_icon="🧠",
    layout="wide",
)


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
LOGO_THEME_SUFFIX = {
    "Scientific": "",
    "Nordic": "_nordic",
    "YlOrBr": "_autumn",
}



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
    st.subheader("Välj tema")

    st.radio("Tema", options=list(THEMES.keys()), key="selected_theme", label_visibility="collapsed",)

    theme_settings = get_theme(st.session_state.selected_theme)
    palette = get_palette(st.session_state.selected_theme)

    st.caption(theme_settings["description"])
    st.button(
    "Uppdatera",
    type="primary",
    size="large",
    width="stretch",
)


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
# MAIN TABS
# --------------------------------------------------

main_tab, admin_tab = st.tabs(["Main", "Admin Meny"])


# --------------------------------------------------
# MAIN
# --------------------------------------------------

with main_tab:

    logo_filename = Path(LOGOS[st.session_state.selected_logo])
    logo_suffix = LOGO_THEME_SUFFIX[st.session_state.selected_theme]
    logo_path = LOGO_DIR / f"{logo_filename.stem}{logo_suffix}{logo_filename.suffix}"

    left, center, right = st.columns([1, 2, 1])

    with center:
        st.image(str(logo_path))

    st.title("Välkommen till Tänktwist Quiz")
    st.write("Quizapplikationen kommer att byggas här.")
    st.divider()


#-----------------------------TEST----Remove
    st.button(
    "Starta quiz",
    type="primary",
    size="large",
    width="stretch",
)
    st.text_area(
    "Ditt svar",
    height=180,
    placeholder="Skriv ditt svar här...",
    key="test_answer",
    label_visibility="visible",
)
    df_test = pd.DataFrame({
    "Kategori": ["A", "B", "C", "D", "E", "F"],
    "Värde": [10, 20, 15, 25, 18, 30],
    })

    st.dataframe(style_dataframe(df_test, st.session_state.selected_theme), use_container_width=True, hide_index=True)


    fig = px.bar(df_test, x="Kategori", y="Värde", color="Kategori", color_discrete_sequence=palette, title='Testdiagram')

    chart_theme = get_chart_theme(st.session_state.selected_theme)

    fig.update_layout(colorway=chart_theme["colorway"],plot_bgcolor=chart_theme["plot_bgcolor"],
        paper_bgcolor=chart_theme["paper_bgcolor"],
        font=dict(family=chart_theme["font_family"],color=chart_theme["font_color"],),
        xaxis=dict(gridcolor=chart_theme["grid_color"], linecolor=chart_theme["axis_color"],),
        yaxis=dict(gridcolor=chart_theme["grid_color"], linecolor=chart_theme["axis_color"],),)

    st.plotly_chart(fig, use_container_width=True)
#------------------------------

    # TODO: Quiz interface


# --------------------------------------------------
# ADMIN
# --------------------------------------------------

with admin_tab:

    st.title("Administration")

    questions_tab, categories_tab = st.tabs(
        ["Questions", "Categories"]
    )

    with questions_tab:
        st.subheader("Manage questions")

        # TODO: Question administration

    with categories_tab:
        st.subheader("Manage categories")

        # TODO: Category administration
