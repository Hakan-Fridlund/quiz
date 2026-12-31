import plotly.express as px
import pandas as pd
from cmcrameri import cm
from cmap import Colormap
from matplotlib.colors import to_hex

batlow = [to_hex(cm.batlow(i / 255)) for i in range(256)]
batlow_r = [to_hex(cm.batlow_r(i / 255)) for i in range(256)]
batlow_plotly = Colormap("crameri:batlow").to_plotly()
batlow_r_plotly = Colormap("crameri:batlow_r").to_plotly()

MARKERS = ["circle", "square",  "diamond", "star", 
           "x", "cross", "triangle-down", "triangle-up"]


def plot_progress(data, palette, height=400):
    """Plot daily quiz accuracy over time."""

    fig = px.line(
        data,
        x="date",
        y="accuracy",
        color="series",
        markers=True,
        symbol="series",
        symbol_sequence=MARKERS,
        color_discrete_sequence=palette,
        labels={
            "date": "Datum",
            "accuracy": "Träffsäkerhet (%)",
            "series": "Resultat"
        }
    )

    fig.update_traces(marker_size=8)
    fig.update_layout(
        height=height,
        yaxis={
            "title": "Träffsäkerhet (%)",
            "range": [0, 100],
            "ticksuffix": "%"
        },
        xaxis_title=None,
        hovermode="x unified",
        legend_title=None,
        xaxis={
    "title": None,
    "tickformat": "%b %d, %Y"
},
    )

    return fig



def plot_category_sunburst(data, color_scale, height=400):
    """Plot correct and incorrect answers by category."""

    chart_data = []

    for _, row in data.iterrows():
        chart_data.append({
            "result": "Rätt",
            "category": row["name"],
            "count": row["correct_answers"]
        })
        chart_data.append({
            "result": "Fel",
            "category": row["name"],
            "count": row["wrong_answers"]
        })

    chart_data = pd.DataFrame(chart_data)
    chart_data = chart_data[chart_data["count"] > 0]

    chart_data["percentage"] = (
        chart_data["count"] / chart_data["count"].sum() * 100
    )

    fig = px.sunburst(
        chart_data,
        path=["result", "category"],
        values="count",
        color="percentage",
        color_continuous_scale=color_scale,
        labels={
            "result": "Resultat",
            "category": "Kategori",
            "count": "Antal svar",
            "percentage": "Andel svar"
        }
    )

    fig.update_coloraxes(
        colorbar_title="Andel svar",
        colorbar_ticksuffix="%"
    )

    fig.update_layout(
        height=height,
        margin=dict(t=10, l=10, r=10, b=10)
    )

    fig.update_traces(
        textinfo="label+percent parent",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Andel: %{percentParent:.1%}<br>"
            "Antal svar: %{value}<extra></extra>"
        )
    )

    return fig