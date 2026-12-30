
import streamlit as st

# Scientific – custom Okabe-Ito palette, optimized for tritanopia
okabe_ito = ["#009E73", "#E69F00", "#0072B2", "#CC79A7", "#56B4E9",
            "#D55E00","#F0E442","#000000",]

# Scientific – custom order for dark backgrounds
okabe_ito_dark = ["#56B4E9","#F0E442","#CC79A7","#D55E00","#0072B2",
                  "#E69F00","#009E73","#FFFFFF",]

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
# Theme definitions
# -------------------------------------------------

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
    },
}


# --------------------------------------------------
# Theme functions
# --------------------------------------------------

def get_palette(theme_name):
    """Return the categorical palette for the selected theme."""

    if theme_name == "Scientific":
        if st.context.theme.type == "dark":
            return okabe_ito_dark
        return okabe_ito

    if theme_name == "Nordic":
        return nordic

    return autumn


def get_theme(theme_name):
    """Return the design settings for the selected theme."""

    return THEMES[theme_name]
