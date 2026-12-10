"""Visualization utilities for LTE Assistant."""

import plotly.graph_objects as go
from typing import Dict


# Fixed categorical order: identity stays stable when topic counts change.
# Dark-surface steps from the validated categorical palette.
TOPIC_COLORS = {
    "architecture": "#338ced",
    "interfaces": "#e76624",
    "frequences": "#00a888",
    "techniques_acces": "#d28e05",
    "concepts": "#e24d8b",
}
DARK_SURFACE = "#191919"
TEXT_PRIMARY = "#efefef"
TEXT_SECONDARY = "#9c9c9c"


def create_topic_distribution_chart(topic_stats: Dict[str, int]):
    """Create a pie chart showing topic distribution."""
    if not topic_stats:
        return None

    labels = []
    values = []
    colors = []
    label_map = {
        "architecture": "🏗️ Architecture",
        "interfaces": "🔌 Interfaces",
        "frequences": "📶 Fréquences",
        "techniques_acces": "🧪 Techniques",
        "concepts": "💡 Concepts"
    }

    for topic in TOPIC_COLORS:
        if topic in topic_stats:
            labels.append(label_map[topic])
            values.append(topic_stats[topic])
            colors.append(TOPIC_COLORS[topic])
    for topic, count in topic_stats.items():
        if topic not in TOPIC_COLORS:
            labels.append(label_map.get(topic, topic))
            values.append(count)
            colors.append("#9887ef")

    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker=dict(colors=colors, line=dict(color=DARK_SURFACE, width=2)),
        textinfo="label+percent",
        hovertemplate="%{label}<br>%{value} requêtes (%{percent})<extra></extra>",
    )])

    fig.update_layout(
        title="Distribution des sujets consultés",
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_PRIMARY),
        legend=dict(font=dict(color=TEXT_SECONDARY)),
        margin=dict(t=60, r=20, b=20, l=20),
    )

    return fig


def create_performance_chart():
    """Create LTE performance comparison chart."""
    categories = ['Cat 1', 'Cat 3', 'Cat 4', 'Cat 6', 'Cat 9', 'Cat 16']
    downlink = [10, 100, 150, 300, 450, 1000]
    uplink = [5, 50, 50, 50, 50, 100]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name='Downlink (Mbps)',
        x=categories,
        y=downlink,
        marker=dict(color='#338ced', line=dict(color=DARK_SURFACE, width=1)),
        hovertemplate="%{x}<br>Downlink: %{y} Mbps<extra></extra>",
    ))

    fig.add_trace(go.Bar(
        name='Uplink (Mbps)',
        x=categories,
        y=uplink,
        marker=dict(color='#00a888', line=dict(color=DARK_SURFACE, width=1)),
        hovertemplate="%{x}<br>Uplink: %{y} Mbps<extra></extra>",
    ))

    fig.update_layout(
        title="Débits LTE par catégorie",
        yaxis_title="Débit (Mbps)",
        barmode="group",
        bargap=0.2,
        height=400,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_PRIMARY),
        legend=dict(font=dict(color=TEXT_SECONDARY)),
        margin=dict(t=60, r=20, b=45, l=55),
        hovermode="x unified",
    )

    return fig


def create_kpi_chart(kpi_data: Dict[str, list], metric: str, color: str):
    """Create a single-metric KPI trend chart with one honest y-axis."""
    if metric not in kpi_data or "Heure" not in kpi_data:
        return None

    fig = go.Figure(data=[go.Scatter(
        x=kpi_data["Heure"],
        y=kpi_data[metric],
        mode="lines+markers",
        name=metric,
        line=dict(color=color, width=2),
        marker=dict(color=color, size=6, line=dict(color=DARK_SURFACE, width=1)),
        hovertemplate="Heure %{x:.0f}<br>" + metric + ": %{y:.1f}<extra></extra>",
    )])
    fig.update_layout(
        title=metric,
        height=280,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_PRIMARY),
        margin=dict(t=50, r=20, b=45, l=55),
        hovermode="x",
        xaxis=dict(title="Heure", dtick=4, gridcolor="rgba(156,156,156,.15)"),
        yaxis=dict(gridcolor="rgba(156,156,156,.15)"),
    )
    return fig


def create_latency_comparison():
    """Create latency comparison chart."""
    technologies = ['3G HSPA', 'LTE', 'LTE-A', '5G NSA', '5G SA']
    latencies = [50, 15, 10, 20, 5]
    fig = go.Figure(data=[
        go.Bar(
            x=technologies,
            y=latencies,
            marker=dict(
                color=["#e76624", "#338ced", "#00a888", "#d28e05", "#e24d8b"],
                line=dict(color=DARK_SURFACE, width=1),
            ),
            text=latencies,
            texttemplate="%{text} ms",
            textposition="auto",
            hovertemplate="%{x}<br>Latence: %{y} ms<extra></extra>",
        )
    ])

    fig.update_layout(
        title="Comparaison de latence (Plan utilisateur)",
        yaxis_title="Latence (ms)",
        height=350,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXT_PRIMARY),
        margin=dict(t=60, r=20, b=45, l=55),
        hovermode="x unified",
    )

    return fig
