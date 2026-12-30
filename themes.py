"""
Theme settings for streamlit app, sets color palette, style and chart settings.
"""
import streamlit as st


# --------------------------------------------------
# COLOR PALETTES
# --------------------------------------------------

# Scientific – custom Okabe-Ito palette, optimized for tritanopia
okabe_ito = [
    "#009E73", "#E69F00", "#0072B2", "#CC79A7",
    "#56B4E9", "#D55E00", "#F0E442", "#000000",
]

# Scientific – custom order for dark backgrounds
okabe_ito_dark = [
    "#56B4E9", "#F0E442", "#CC79A7", "#D55E00",
    "#0072B2", "#E69F00", "#009E73", "#FFFFFF",
]

# Nordic
nordic = [
    "#245B50",  # Granskog
    "#356B8C",  # Fjordblå
    "#788B55",  # Mossa
    "#A4B5B0",  # Dimgrön
    "#8995A3",  # Bergsgrå
    "#64745F",  # Tallbarr
]

# Autumn – YlOrBr
autumn = [
    "#993404",  # Brun
    "#D95F0E",  # Mörkorange
    "#FE9929",  # Orange
    "#FEC44F",  # Guldgul
    "#FEE391",  # Gul
    "#FFF7BC",  # Ljusgul
]


# --------------------------------------------------
# THEME DEFINITIONS
# --------------------------------------------------



THEMES = {
    "Scientific": {
        "description": (
            "Minimalistisk design med fokus på vetenskaplig visualisering "
            "och tillgänglighet vid olika typer av färgseendedefekter."
        ),
        "font": "Source Sans",
        "heading_font": "Source Sans",
        "base_radius": "small",
        "button_radius": "small",
        "style": "minimal",
        "light": {
            "font_color": "#262730",
            "plot_bgcolor": "#FFFFFF",
            "paper_bgcolor": "#FFFFFF",
            "grid_color": "#E5E5E5",
            "axis_color": "#555555",
            # Tables
            "table_background": "#FFFFFF",
            "table_header": "#F0F2F6",
            "table_font_color": "#262730",
            "table_grid_color": "#D6D6D6",
            "table_alternate": "#F7F8FA",
            # Buttons
            "button_background": "#0072B2",
            "button_text": "#FFFFFF",
            "button_border": "#0072B2",
            # Input fields
            "input_background": "#FFFFFF",
            "input_text": "#262730",
            "input_border": "#BFC3CA",
            "input_focus": "#0072B2",
            "input_radius": "4px",
            # Radio buttons and selections
            "selection_accent": "#0072B2",
            "selection_background": "#E6F1F8",
            "selection_text": "#262730",
            # Containers and expanders
            "card_background": "#FFFFFF",
            "card_border": "#D6D6D6",
            "expander_background": "#F7F8FA",
            "expander_border": "#D6D6D6",
        },
        "dark": {
            "font_color": "#EAEFF5",
            "plot_bgcolor": "#111111",
            "paper_bgcolor": "#111111",
            "grid_color": "#333333",
            "axis_color": "#AAAAAA",
            # Tables
            "table_background": "#1E1E1E",
            "table_header": "#303030",
            "table_font_color": "#EAEFF5",
            "table_grid_color": "#454545",
            "table_alternate": "#252525",
            # Buttons
            "button_background": "#56B4E9",
            "button_text": "#111111",
            "button_border": "#56B4E9",
            # Input fields
            "input_background": "#1E1E1E",
            "input_text": "#EAEFF5",
            "input_border": "#555555",
            "input_focus": "#56B4E9",
            "input_radius": "4px",
            # Radio buttons and selections
            "selection_accent": "#56B4E9",
            "selection_background": "#243B4A",
            "selection_text": "#EAEFF5",
            # Containers and expanders
            "card_background": "#1E1E1E",
            "card_border": "#454545",
            "expander_background": "#252525",
            "expander_border": "#454545",
        },
    },

    "Nordic": {
        "description": (
            "Nordisk design med inspiration från naturen."
        ),
        "font": "Source Sans",
        "heading_font": "Lora",
        "base_radius": "medium",
        "button_radius": "large",
        "style": "natural",
        "light": {
            "font_color": "#26332F",
            "plot_bgcolor": "#F4F7F5",
            "paper_bgcolor": "#F4F7F5",
            "grid_color": "#DCE5E0",
            "axis_color": "#64746F",
            # Tables
            "table_background": "#F4F7F5",
            "table_header": "#DCE5E0",
            "table_font_color": "#26332F",
            "table_grid_color": "#C5D3CC",
            "table_alternate": "#EAF0EC",
            # Buttons
            "button_background": "#356B8C",
            "button_text": "#FFFFFF",
            "button_border": "#356B8C",
            # Input fields
            "input_background": "#FFFFFF",
            "input_text": "#26332F",
            "input_border": "#B8C9C1",
            "input_focus": "#356B8C",
            "input_radius": "10px",
            # Radio buttons and selections
            "selection_accent": "#356B8C",
            "selection_background": "#DFEAE5",
            "selection_text": "#26332F",
            # Containers and expanders
            "card_background": "#FFFFFF",
            "card_border": "#C5D3CC",
            "expander_background": "#EAF0EC",
            "expander_border": "#C5D3CC",
        },
        "dark": {
            "font_color": "#E5EDE9",
            "plot_bgcolor": "#172B27",
            "paper_bgcolor": "#172B27",
            "grid_color": "#344B43",
            "axis_color": "#A4B5B0",

            # Tables
            "table_background": "#172B27",
            "table_header": "#294039",
            "table_font_color": "#E5EDE9",
            "table_grid_color": "#40594F",
            "table_alternate": "#20362F",
            # Buttons
            "button_background": "#8FB7AA",
            "button_text": "#26332F",
            "button_border": "#8FB7AA",
            # Input fields
            "input_background": "#20362F",
            "input_text": "#E5EDE9",
            "input_border": "#526D61",
            "input_focus": "#8FB7AA",
            "input_radius": "10px",
            # Radio buttons and selections
            "selection_accent": "#8FB7AA",
            "selection_background": "#294039",
            "selection_text": "#E5EDE9",
            # Containers and expanders
            "card_background": "#20362F",
            "card_border": "#40594F",
            "expander_background": "#20362F",
            "expander_border": "#40594F",
        },
    },

    "YlOrBr": {
        "description": (
            "Varm och lekfull design med inspiration från "
            "höstens gula, orange och bruna färger."
        ),
        "font": "Nunito",
        "heading_font": "Nunito",
        "base_radius": "large",
        "button_radius": "full",
        "style": "playful",
        "light": {
            "font_color": "#49301F",
            "plot_bgcolor": "#FFFAF0",
            "paper_bgcolor": "#FFFAF0",
            "grid_color": "#E9DCC8",
            "axis_color": "#80512D",
            # Tables
            "table_background": "#FFFAF0",
            "table_header": "#F5E5C8",
            "table_font_color": "#49301F",
            "table_grid_color": "#E9DCC8",
            "table_alternate": "#FFF3DE",
            # Buttons
            "button_background": "#B84A00",
            "button_text": "#FFFFFF",
            "button_border": "#B84A00",
            # Input fields
            "input_background": "#FFFFFF",
            "input_text": "#49301F",
            "input_border": "#D9B98E",
            "input_focus": "#B84A00",
            "input_radius": "14px",
            # Radio buttons and selections
            "selection_accent": "#B84A00",
            "selection_background": "#FCE8C8",
            "selection_text": "#49301F",
            # Containers and expanders
            "card_background": "#FFFFFF",
            "card_border": "#E9DCC8",
            "expander_background": "#FFF3DE",
            "expander_border": "#E9DCC8",
        },
        "dark": {
            "font_color": "#FFF1D6",
            "plot_bgcolor": "#2B211A",
            "paper_bgcolor": "#2B211A",
            "grid_color": "#594331",
            "axis_color": "#D5B58B",
            # Tables
            "table_background": "#2B211A",
            "table_header": "#493626",
            "table_font_color": "#FFF1D6",
            "table_grid_color": "#594331",
            "table_alternate": "#35291F",
            # Buttons
            "button_background": "#FE9929",
            "button_text": "#2B211A",
            "button_border": "#FE9929",
            # Input fields
            "input_background": "#35291F",
            "input_text": "#FFF1D6",
            "input_border": "#795A3D",
            "input_focus": "#FE9929",
            "input_radius": "14px",
            # Radio buttons and selections
            "selection_accent": "#FE9929",
            "selection_background": "#493626",
            "selection_text": "#FFF1D6",
            # Containers and expanders
            "card_background": "#35291F",
            "card_border": "#594331",
            "expander_background": "#35291F",
            "expander_border": "#594331",
        },
    },
}




# --------------------------------------------------
# THEME FUNCTIONS
# --------------------------------------------------

def get_palette(theme_name):
    """Return the categorical palette for the selected theme."""

    if theme_name == "Scientific":
        if st.context.theme.type == "dark":
            return okabe_ito_dark
        return okabe_ito

    if theme_name == "Nordic":
        return nordic

    if theme_name == "YlOrBr":
        if st.context.theme.type == "dark":
            return autumn[::-1]
        return autumn


def get_theme(theme_name):
    """Return the design settings for the selected theme."""

    return THEMES[theme_name]


def get_chart_theme(theme_name):
    """Return Plotly chart settings for the selected theme."""

    theme = get_theme(theme_name)

    mode = "dark" if st.context.theme.type == "dark" else "light"

    return {**theme[mode], "colorway": get_palette(theme_name), "font_family": theme["font"],}


def style_dataframe(df, theme_name):
    """Apply the selected theme to a dataframe."""

    theme = get_theme(theme_name)
    mode = "dark" if st.context.theme.type == "dark" else "light"
    colors = theme[mode]

    return (df.style.set_properties(**{
            "background-color": colors["table_background"],
            "color": colors["font_color"],
            "border-color": colors["grid_color"],})
        .set_table_styles([{"selector": "th","props": [
                    ("background-color", colors["table_header"]),
                    ("color", colors["font_color"]),],},]))