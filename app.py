import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from streamlit_image_select import image_select
from themes import THEMES, get_palette, get_theme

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
# SESSION STATE
# --------------------------------------------------

if "selected_logo" not in st.session_state:
    st.session_state.selected_logo = "Text"

if "selected_theme" not in st.session_state:
    st.session_state.selected_theme = "Scientific"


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
    df_test = pd.DataFrame({
    "Kategori": ["A", "B", "C", "D", "E", "F"],
    "Värde": [10, 20, 15, 25, 18, 30],
    })

    fig = px.bar(
    df_test,
    x="Kategori",
    y="Värde",
    color="Kategori",
    color_discrete_sequence=palette,
    title='Testdiagram'
    )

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
