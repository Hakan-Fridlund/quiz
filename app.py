"""
Streamlit application, graphic UI for the quiz.
"""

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
# MAIN TABS
# --------------------------------------------------

main_tab, admin_tab, test_tab, about_tab = st.tabs(['Quiz', 'Admin Meny', 'Komponent-test', 'Om'])


# --------------------------------------------------
# MAIN
# --------------------------------------------------

with main_tab:

    st.title("Välkommen till Tänktwist Quiz")
    logo_filename = Path(LOGOS[st.session_state.selected_logo])
    logo_suffix = LOGO_THEME_SUFFIX[st.session_state.selected_theme]
    logo_path = LOGO_DIR / f"{logo_filename.stem}{logo_suffix}{logo_filename.suffix}"

    left, center, right = st.columns([1, 2, 1])

    with center:
        st.image(str(logo_path))

    st.divider()
    st.write("Quizapplikationen kommer att byggas här.")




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
    width="stretch",   # istället för use_container_width=True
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

#------------------------------

    # TODO: Quiz interface


# --------------------------------------------------
# ADMIN
# --------------------------------------------------

with admin_tab:

    st.title("Administration")

    questions_tab, categories_tab = st.tabs(
        ['Frågor', 'Kategorier']
    )

    with questions_tab:
        st.subheader('Hantera frågor')

        # TODO: Question administration

    with categories_tab:
        st.subheader('Hantera kategorier')

        # TODO: Category administration

with about_tab:
    with st.container(border=True, key="card_about"):
        st.subheader("Om Projektet")
        st.markdown(
            "Tänktwist Quiz är mitt portfolioprojekt och började som en "
            "kommandoradsapplikation (CLI) i Python. Den byggs nu vidare till en "
            "webbapp där målet är ett quiz med flervals- och öppna frågor, "
            "valbara kategorier, slumpad frågeordning och topplista i ett grafiskt interface."
            "Med databaslagring och webpublicering. "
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

        st.markdown("#### Statistik")
        st.markdown(
            "Statistikdelen kommer att angränsa till dashboard-utveckling, "
            "där quizresultaten presenteras med interaktiva diagram och "
            "nyckeltal."
        )

        st.markdown("#### Visualiseringar")
        st.markdown(
            "Projektet följer min visualiseringspolicy, med fokus på "
            "tydlighet, tillgänglighet vid färgseendedefekter, läsbarhet i "
            "gråskala och att data inte förvrängs. Grundpaletten är en "
            "anpassad version av Okabe–Ito, och för många kategorier finns "
            "en Glasbey-baserad palett med 20 färger."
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