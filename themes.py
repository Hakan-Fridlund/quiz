"""
Theme settings for streamlit app, sets color palette, style and chart settings.
"""
import streamlit as st
import plotly.express as px
from cmap import Colormap
from cmcrameri import cm
from matplotlib.colors import to_hex


# --------------------------------------------------
# COLOR PALETTES
# --------------------------------------------------

okabe_ito = ["#009E73", "#E69F00", "#0072B2", "#CC79A7",
    "#56B4E9", "#D55E00", "#F0E442", "#000000",]
okabe_ito_dark = ["#56B4E9", "#F0E442", "#CC79A7", "#D55E00",
    "#0072B2", "#E69F00", "#009E73", "#FFFFFF",]

# Nordic: granskog, fjordblå, mossa, dimgrön, bergsgrå, tallbarr
nordic = ["#245B50", "#356B8C", "#788B55", "#A4B5B0", "#8995A3", "#64745F"]

# Autumn – YlOrBr: brun till ljusgul
autumn = ["#993404", "#D95F0E", "#FE9929", "#FEC44F", "#FEE391", "#FFF7BC"]
kids = ["#C4343C", "#9F7EFC", "#03036D", "#036881", "#5D1427", "#22A097"]
kids_dark = ["#FAA476", "#5151EC", "#42D5FA", "#8A610F", "#EA3E83", "#E8F906"]


batlow = [to_hex(cm.batlow(i / 255)) for i in range(256)]
batlow_r = [to_hex(cm.batlow_r(i / 255)) for i in range(256)]
batlow_plotly = Colormap("crameri:batlow").to_plotly()
batlow_r_plotly = Colormap("crameri:batlow_r").to_plotly()

CONTINUOUS_SCALES = {
    "Scientific": {
        "light": batlow_r_plotly,
        "dark": batlow_plotly
    },
    "Nordic": {
        "light": 'Algae',
        "dark": 'Algae_r'
    },
    "YlOrBr": {
        "light": px.colors.sequential.YlOrBr,
        "dark": px.colors.sequential.YlOrBr_r
    },
    "Kids": {
        "light": px.colors.sequential.Peach,
        "dark": px.colors.sequential.Peach_r
    }
}


# --------------------------------------------------
# THEME DEFINITIONS
# --------------------------------------------------

def colors(text, accent, button_text, plot_bg, grid, axis, table_bg,
           table_header, input_bg, input_border, selection_bg, card_bg,
           border, expander_bg, **extra):
    """Expand the base colors of one mode into all keys the app reads."""
    return {
        "font_color": text, "input_text": text, "selection_text": text,
        "button_background": accent, "button_border": accent,
        "input_focus": accent, "selection_accent": accent,
        "button_text": button_text,
        "plot_bgcolor": plot_bg, "paper_bgcolor": plot_bg,
        "grid_color": grid, "axis_color": axis,
        "table_background": table_bg, "table_header": table_header,
        "input_background": input_bg, "input_border": input_border,
        "input_radius": "4px",
        "selection_background": selection_bg,
        "card_background": card_bg, "card_border": border,
        "expander_background": expander_bg, "expander_border": border,
        **extra,
    }


THEMES = {
    "Scientific": {
        "description": (
            "Minimalistisk design med fokus på vetenskaplig visualisering "
            "och tillgänglighet vid olika typer av färgseendedefekter. "
            "[Visualization policy](https://github.com/Hakan-Fridlund/quiz/blob/main/visualization_policy.md)"
        ),
        "font": "Source Sans",
        "base_radius": "4px", "button_radius": "4px",
        "light": colors("#262730", "#0072B2", "#FFFFFF", "#FFFFFF", "#E5E5E5", "#555555",
                        "#FFFFFF", "#F0F2F6", "#FFFFFF", "#8A8F98",
                        "#E6F1F8", "#FFFFFF", "#D6D6D6", "#F7F8FA"),
        "dark": colors("#EAEFF5", "#56B4E9", "#111111", "#111111", "#333333", "#AAAAAA",
                       "#1E1E1E", "#303030", "#1E1E1E", "#737373",
                       "#243B4A", "#1E1E1E", "#454545", "#252525"),
    },
    "Nordic": {
        "description": "Nordisk design med inspiration från naturen.",
        "font": "Source Sans", "heading_font": "Lora",
        "base_radius": "8px", "button_radius": "8px",
        "light": colors("#26332F", "#245B50", "#FFFFFF", "#FFFFFF", "#DCE5E0", "#64746F",
                        "#FFFFFF", "#DCE5E0", "#FFFFFF", "#B8C9C1",
                        "#DFEAE5", "#FFFFFF", "#C5D3CC", "#FFFFFF",
                        app_background="#F4F7F5", sidebar_background="#E5EDE9"),
        "dark": colors("#E5EDE9", "#8FB7AA", "#172B27", "#20362F", "#344B43", "#A4B5B0",
                       "#20362F", "#294039", "#20362F", "#526D61",
                       "#294039", "#20362F", "#40594F", "#20362F",
                       app_background="#172B27", sidebar_background="#12221F"),
    },
    "YlOrBr": {
        "description": (
            "Varm och lekfull design med inspiration från "
            "höstens gula, orange och bruna färger."
        ),
        "font": "Nunito",
        "base_radius": "16px", "button_radius": "999px",
        "light": colors("#49301F", "#B84A00", "#FFFFFF", "#FFFAF0", "#E9DCC8", "#80512D",
                        "#FFFAF0", "#F5E5C8", "#FFFFFF", "#D9B98E",
                        "#FCE8C8", "#FFFFFF", "#E9DCC8", "#FFF3DE"),
        "dark": colors("#FFF1D6", "#FE9929", "#2B211A", "#2B211A", "#594331", "#D5B58B",
                       "#2B211A", "#493626", "#35291F", "#795A3D",
                       "#493626", "#35291F", "#594331", "#35291F"),
    },
    "Kids": {
        "description": "Glad och tydlig design för barn.",
        "font": "Shantell Sans", "heading_font": "Schoolbell",
        "base_radius": "16px", "button_radius": "999px",
        "light": colors("#3D1F1F", "#C4343C", "#FFFFFF", "#FFFFFF", "#F6E1D6", "#7A4A42",
                        "#FFFFFF", "#FDE8DC", "#FFFFFF", "#E5B29C",
                        "#FDE0C5", "#FFFFFF", "#F2CDBA", "#FFF4EE",
                        app_background="#FFF9F6", sidebar_background="#FEEDE3"),
        "dark": colors("#FFF0E8", "#FAA476", "#241A1A", "#241A1A", "#4A3535", "#E0BCAE",
                       "#241A1A", "#3F2C2C", "#241A1A", "#8A6A62",
                       "#4D322E", "#241A1A", "#553C39", "#2E2222",
                       app_background="#1B1213", sidebar_background="#140D0E"),
    }
}


# --------------------------------------------------
# THEME FUNCTIONS
# --------------------------------------------------

def get_mode():
    """Return 'dark' or 'light' for the current user."""
    return "dark" if st.context.theme.type == "dark" else "light"


def get_palette(theme_name):
    """Return the categorical palette for the selected theme."""
    dark = get_mode() == "dark"
    palettes = {
        "Scientific": okabe_ito_dark if dark else okabe_ito,
        "Nordic": nordic,
        "YlOrBr": autumn[::-1] if dark else autumn,
        "Kids": kids_dark if dark else kids,
    }
    return palettes[theme_name]


def get_theme(theme_name):
    """Return the design settings for the selected theme."""
    return THEMES[theme_name]


def get_chart_theme(theme_name):
    """Return Plotly chart settings for the selected theme."""
    theme = get_theme(theme_name)
    return {**theme[get_mode()],
            "colorway": get_palette(theme_name),
            "font_family": theme["font"]}


def style_dataframe(df, theme_name):
    """Apply the selected theme to a dataframe."""
    c = get_theme(theme_name)[get_mode()]
    cells = {"background-color": c["table_background"],
             "color": c["font_color"],
             "border-color": c["grid_color"]}
    header = [("background-color", c["table_header"]), ("color", c["font_color"])]
    return (df.style.set_properties(**cells)
            .set_table_styles([{"selector": "th", "props": header}]))


def get_continuous_scale(theme_name):
    """Return continuous color scale for selected theme."""

    return CONTINUOUS_SCALES[theme_name][get_mode()]