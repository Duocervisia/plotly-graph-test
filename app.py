from __future__ import annotations

from math import exp

from dash import Dash, Input, Output, dcc, html
import plotly.graph_objects as go

HISTOGRAM_DATA = [
    {"x": 25, "value": 100},
    {"x": 75, "value": 550},
    {"x": 125, "value": 830},
    {"x": 175, "value": 660},
    {"x": 225, "value": 590},
    {"x": 275, "value": 420},
    {"x": 325, "value": 300},
    {"x": 375, "value": 200},
    {"x": 425, "value": 150},
    {"x": 475, "value": 130},
    {"x": 525, "value": 120},
    {"x": 575, "value": 80},
    {"x": 625, "value": 60},
    {"x": 675, "value": 40},
    {"x": 725, "value": 25},
    {"x": 775, "value": 15},
]


def build_efficiency_data() -> tuple[list[int], list[float]]:
    """Create a smooth efficiency curve that matches the visual range in the source chart."""

    xs = list(range(0, 801, 20))
    ys: list[float] = []

    for x in xs:
        baseline = 58 + 38 * (1 - exp(-x / 260.0))
        ripple = 1.2 * (exp(-((x - 180) / 120.0) ** 2) - 0.6 * exp(-((x - 520) / 170.0) ** 2))
        value = max(40.0, min(100.0, baseline + ripple))
        ys.append(round(value, 2))

    return xs, ys


def theme_colors(is_dark: bool) -> dict[str, str]:
    if is_dark:
        return {
            "background": "rgba(255,255,255,0.0)",
            "paper": "#111111",
            "text": "#ffffff",
            "grid": "rgba(255,255,255,0.15)",
            "histogram_fill": "rgba(157,157,157,0.75)",
            "histogram_line": "rgba(34,34,34,0.01)",
            "efficiency": "#cc3604",
            "efficiency_fill": "rgba(255,255,255,0.0)",
        }

    return {
        "background": "rgba(255,255,255,0.0)",
        "paper": "#ffffff",
        "text": "#000000",
        "grid": "rgba(0,0,0,0.15)",
        "histogram_fill": "rgba(157,157,157,0.75)",
        "histogram_line": "rgba(34,34,34,0.01)",
        "efficiency": "#cc3604",
        "efficiency_fill": "rgba(0,0,0,0.0)",
    }


def build_figure(theme: str | None) -> go.Figure:
    is_dark = theme == "dark"
    colors = theme_colors(is_dark)

    histogram_x = [point["x"] for point in HISTOGRAM_DATA]
    histogram_y = [point["value"] for point in HISTOGRAM_DATA]

    efficiency_x, efficiency_y = build_efficiency_data()

    figure = go.Figure()

    figure.add_trace(
        go.Scatter(
            x=histogram_x,
            y=histogram_y,
            mode="lines",
            name="mittlerer Leistungsbedarf von Einfamilienhäusern in der Nacht",
            line=dict(color=colors["histogram_line"], width=1, shape="hv"),
            fill="tozeroy",
            fillcolor=colors["histogram_fill"],
            hovertemplate="Leistung: %{x} W<br>Häufigkeit: %{y} h/a<extra></extra>",
        )
    )

    figure.add_trace(
        go.Scatter(
            x=efficiency_x,
            y=efficiency_y,
            mode="lines",
            name="Wirkungsgrad im Entladebetrieb",
            yaxis="y2",
            line=dict(color=colors["efficiency"], width=3),
            hovertemplate="Leistung: %{x} W<br>Wirkungsgrad: %{y:.1f}%<extra></extra>",
        )
    )

    figure.update_layout(
        template="plotly_dark" if is_dark else "plotly_white",
        paper_bgcolor=colors["paper"],
        plot_bgcolor=colors["background"],
        margin=dict(l=90, r=90, t=120, b=70),
        showlegend=False,
        uirevision="same-figure",
        font=dict(color=colors["text"], family="Arial, sans-serif", size=14),
        hovermode="x unified",
        xaxis=dict(
            range=[0, 800],
            title=dict(text="Leistung in W", font=dict(color=colors["text"], size=16)),
            tick0=0,
            dtick=100,
            showgrid=True,
            gridcolor=colors["grid"],
            zeroline=False,
            linecolor=colors["text"],
            tickfont=dict(color=colors["text"]),
            mirror=False,
        ),
        yaxis=dict(
            range=[0, 1500],
            title=dict(text="Häufigkeit in h/a", font=dict(color=colors["text"], size=16)),
            dtick=250,
            showgrid=True,
            gridcolor=colors["grid"],
            zeroline=False,
            linecolor=colors["text"],
            tickfont=dict(color=colors["text"]),
        ),
        yaxis2=dict(
            range=[40, 100],
            title=dict(text="Wirkungsgrad im Entladebetrieb", font=dict(color=colors["text"], size=16)),
            overlaying="y",
            side="right",
            tickformat=".0f",
            ticksuffix=" %",
            showgrid=False,
            zeroline=False,
            linecolor=colors["text"],
            tickfont=dict(color=colors["text"]),
        )
    )

    return figure


app = Dash(__name__)
app.title = "Plotly histogram and efficiency curve"

app.layout = html.Div(
    [
        dcc.Store(id="theme-store", data="light"),
        dcc.Interval(id="theme-probe", interval=250, n_intervals=0, max_intervals=1),
        dcc.Graph(
            id="chart",
            figure=build_figure("light"),
            config={"displayModeBar": True, "responsive": True},
            style={"height": "100vh"},
        ),
    ],
    style={"minHeight": "100vh"},
)

app.clientside_callback(
    """
    function(n_intervals) {
        const isDarkMode = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
        return isDarkMode ? 'dark' : 'light';
    }
    """,
    Output("theme-store", "data"),
    Input("theme-probe", "n_intervals"),
)


@app.callback(Output("chart", "figure"), Input("theme-store", "data"))
def update_chart(theme: str | None) -> go.Figure:
    return build_figure(theme)


if __name__ == "__main__":
    app.run(debug=True)
