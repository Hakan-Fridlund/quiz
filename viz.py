import calendar

import plotly.express as px
import pandas as pd
from cmcrameri import cm
from cmap import Colormap
from matplotlib.colors import to_hex
import plotly.graph_objects as go
from streamlit_elements import nivo, mui
from contextlib import contextmanager

batlow = [to_hex(cm.batlow(i / 255)) for i in range(256)]
batlow_r = [to_hex(cm.batlow_r(i / 255)) for i in range(256)]
batlow_plotly = Colormap("crameri:batlow").to_plotly()
batlow_r_plotly = Colormap("crameri:batlow_r").to_plotly()

MARKERS = ["circle", "square",  "diamond", "star", 
           "x", "cross", "triangle-down", "triangle-up"]


@contextmanager
def chart_card(key, theme_settings):
    """Helper function to fix Draggable card: move by the edge, hover inside. For Nivo chart frames"""
    with mui.Paper(key=key, className="drag", variant="outlined", sx={
        "display": "flex", "flexDirection": "column", "boxSizing": "border-box",
        "padding": "16px", "overflow": "hidden", "cursor": "move",
        "borderRadius": "8px",
        "backgroundColor": theme_settings["card_background"],
        "borderColor": theme_settings["card_border"],
        "color": theme_settings["font_color"],
    }):
        with mui.Box(className="no-drag",
                     sx={"flex": 1, "minHeight": 0, "minWidth": 0, "cursor": "default"}):
            yield


def plot_progress(data, palette, height=400):
    """Plot daily quiz accuracy over time."""

    fig = px.line(data, x="date", y="accuracy", color="series", markers=True, symbol="series",
        symbol_sequence=MARKERS, color_discrete_sequence=palette,
        labels={
            "date": "Datum",
            "accuracy": "Träffsäkerhet (%)",
            "series": "Resultat"
        }
    )

    fig.update_traces(marker_size=8)
    fig.update_layout(height=height, yaxis={
            "title": "Träffsäkerhet (%)",
            "range": [0, 100],
            "ticksuffix": "%"
        }, xaxis_title=None, hovermode="x unified", legend_title=None,
        xaxis={
    "title": None,
    "tickformat": "%b %d, %Y"},)

    fig.update_traces(hovertemplate="%{fullData.name}: %{y:.0f} %<extra></extra>")
    fig.update_layout(hoverlabel=dict(font_size=14))
    fig.update_xaxes(dtick=86400000)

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

    chart_data["percentage"] = (chart_data["count"] / chart_data["count"].sum() * 100)

    fig = px.sunburst(chart_data, path=["result", "category"], values="count", color="percentage", color_continuous_scale=color_scale,
        labels={
            "result": "Resultat",
            "category": "Kategori",
            "count": "Antal svar",
            "percentage": "Andel svar"})

    # fig.update_coloraxes(colorbar_title="Andel svar", colorbar_ticksuffix="%")

    fig.update_layout(height=height, margin=dict(t=10, l=10, r=10, b=10))
    fig.update_coloraxes(colorbar=dict(title=None, tickvals=[], ticks=""))

    fig.update_traces(textinfo="label+percent parent",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Andel: %{percentParent:.1%}<br>"
            "Antal svar: %{value}<extra></extra>"))

    return fig



def plot_activity_heatmap(data, color_scale, height=300, weeks=16):
    """Calendar heatmap showing daily quiz activity."""

    activity = pd.DataFrame({"date": pd.to_datetime(data["date"]).dt.normalize(),
        "games": pd.to_numeric(data["games"], errors="coerce").fillna(0)})

    activity = activity.dropna(subset=["date"])
    activity = activity.groupby("date", as_index=False)["games"].sum()

    if activity.empty:
        return go.Figure()

    # Set calendar range ending at the current week
    today = pd.Timestamp.today().normalize()
    latest_date = max(today, activity["date"].max())

    current_monday = (latest_date - pd.Timedelta(days=latest_date.weekday()))
    start_date = current_monday - pd.Timedelta(weeks=weeks - 1)
    all_dates = pd.date_range(start=start_date, periods=weeks * 7, freq="D")

    # Fill missing dates with zero activity
    calendar = pd.DataFrame({"date": all_dates})

    calendar = calendar.merge(activity, on="date", how="left")
    calendar["games"] = calendar["games"].fillna(0).astype(int)

    iso = calendar["date"].dt.isocalendar()
    calendar["weekday"] = calendar["date"].dt.weekday
    calendar["week_start"] = (calendar["date"] -pd.to_timedelta(calendar["weekday"], unit="D"))

    calendar["iso_year"] = iso.year
    calendar["iso_week"] = iso.week
    week_keys = calendar["week_start"].drop_duplicates().tolist()

    x_values = [week.strftime("%Y-%m-%d") for week in week_keys]
    weeks_data = calendar[["week_start", "iso_year", "iso_week"]].drop_duplicates()

    week_labels = [
        (
            f"v. {int(row.iso_week):02d}<br>{int(row.iso_year)}"
            if int(row.iso_week) == 1
            else f"v. {int(row.iso_week):02d}"
        )
        for row in weeks_data.itertuples()
    ]

    pivot = calendar.pivot(index="weekday", columns="week_start", values="games").reindex(index=range(7), columns=week_keys)
    date_pivot = calendar.pivot(index="weekday", columns="week_start", values="date").reindex(index=range(7),columns=week_keys)
    customdata = []

    for row in range(7):
        row_data = []

        for col in range(weeks):
            date = date_pivot.iloc[row, col]
            games = pivot.iloc[row, col]

            row_data.append([
                date.strftime("%Y-%m-%d"),
                int(games)
            ])

        customdata.append(row_data)

    tick_indices = list(range(0, weeks, 2))

    fig = go.Figure(go.Heatmap(z=pivot.values, x=x_values, y=["Mån", "Tis", "Ons", "Tor", "Fre", "Lör", "Sön"],
        colorscale=color_scale, zmin=0, zmax=5, xgap=3, ygap=3, customdata=customdata,
        colorbar=dict(title=dict(text="Antal quiz"), tickmode="array", tickvals=[0, 1, 2, 3, 4, 5], len=0.6, thickness=12),
        hovertemplate=(
            "Datum: %{customdata[0]}<br>"
            "Dag: %{y}<br>"
            "Antal quiz: %{customdata[1]}"
            "<extra></extra>"
        )))

    fig.update_layout(height=height, margin=dict(l=45, r=75, t=15, b=55), xaxis=dict(title="Vecka",
            type="category", categoryorder="array", categoryarray=x_values, tickmode="array",
            tickvals=[x_values[i] for i in tick_indices], ticktext=[week_labels[i] for i in tick_indices],
            tickangle=0, tickfont=dict(size=10)),
    yaxis=dict(title=None, tickmode="array", tickvals=list(range(7)), ticktext=["Mån", "Tis", "Ons", "Tor", "Fre", "Lör", "Sön"],
        autorange="reversed", tickfont=dict(size=11), domain=[0.0, 0.85], scaleanchor="x", scaleratio=1))

    return fig


def plot_category_average(data, palette, height=400):
    """Horizontal bar chart showing average accuracy by category."""

    chart_data = data.copy()

    chart_data["total_answers"] = (chart_data["correct_answers"] + chart_data["wrong_answers"])

    chart_data = chart_data[chart_data["total_answers"] > 0].copy()

    if chart_data.empty:
        return go.Figure()

    chart_data["percentage"] = (chart_data["correct_answers"] / chart_data["total_answers"] * 100)

    chart_data = chart_data.sort_values("percentage",ascending=True)

    chart_data["result_level"] = pd.cut(chart_data["percentage"], bins=[0, 25, 50, 75, 100.0001],
        labels=["0–25 %", "25–50 %", "50–75 %", "75–100 %"], right=False)

    colors = dict(zip(["0–25 %", "25–50 %", "50–75 %", "75–100 %"],palette[:4]))

    fig = px.bar(chart_data, x="percentage", y="name", orientation="h", color="result_level",
        color_discrete_map=colors, custom_data=["correct_answers", "wrong_answers", "total_answers"],
        labels={"percentage": "Träffsäkerhet", "name": "Kategori", "result_level": "Resultat"})

    fig.update_layout(height=height, margin=dict(t=10, l=10, r=15, b=35),
        xaxis=dict(title="Träffsäkerhet", range=[0, 100], ticksuffix="%", dtick=25),
        yaxis=dict(title=None,automargin=True),showlegend=False)

    fig.update_traces(texttemplate="%{x:.1f}%", textposition="outside", cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Träffsäkerhet: %{x:.1f}%<br>"
            "Rätt: %{customdata[0]}<br>"
            "Fel: %{customdata[1]}<br>"
            "Besvarade frågor: %{customdata[2]}"
            "<extra></extra>"))

    return fig


#-----------------------------------------------------------
# Nivo charts for dashboard
#-------------------------------------------------------------

def render_question_chart(data, palette, theme_settings):
    """Render a horizontal Nivo bar chart of answered questions per category."""

    question_data = list(reversed([item for item in data if item["category"] != "Total"]))
    question_data = [{**item, "label": f'{item["category"]} ({item["questions"]})'}for item in question_data]

    with chart_card("questions", theme_settings):
        mui.Typography(
            "Antal besvarade frågor per kategori",
            variant="h6",
            sx={"fontWeight": 700,
    "color": theme_settings["font_color"],
    "textAlign": "center",
    "width": "100%",
    "marginBottom": "8px",},)

        if not question_data:
            mui.Typography("Inga data att visa.")
            return

        nivo.Bar(data=question_data, keys=["questions"], indexBy="label", layout="horizontal", colorBy="indexValue",
            colors=palette[:6], margin={"top": 15, "right": 20, "bottom": 55, "left": 130}, padding=0.3,
            enableGridX=True, enableGridY=False, enableLabel=False,
            axisBottom={ "legend": "Antal frågor","legendPosition": "middle", "legendOffset": 42,},
            axisLeft={"tickSize": 0, "tickPadding": 8,},
            theme={
                "tooltip": {
                    "container": {
                        "background": theme_settings["card_background"],
                        "color": theme_settings["font_color"],
                        "border": f'1px solid {theme_settings["card_border"]}',
                    }
                },
                "background": theme_settings["card_background"],
                "textColor": theme_settings["font_color"],
                "axis": {
                    "ticks": {
                        "text": {
                            "fill": theme_settings["font_color"],
                            "fontWeight": 700,
                        }
                    },
                    "legend": {
                        "text": {
                            "fill": theme_settings["font_color"],
                            "fontWeight": 700,
                        }
                    },
                },
                "grid": {
                    "line": {
                        "stroke": theme_settings["card_border"]}},},)