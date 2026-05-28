"""
components.py — Plotly Visualization Builders
==============================================
Each function returns a Plotly Figure object.
Charts are themed with a consistent dark palette.
All monetary values displayed in INR (Indian Rupees).
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from data_loader import aggregate_by_department, aggregate_monthly, format_inr, format_inr_short


# ---------------------------------------------------------------------------
# Colour Palette
# ---------------------------------------------------------------------------
COLORS = [
    "#6366f1",  # indigo
    "#8b5cf6",  # violet
    "#ec4899",  # pink
    "#f59e0b",  # amber
    "#10b981",  # emerald
    "#06b6d4",  # cyan
    "#f43f5e",  # rose
    "#3b82f6",  # blue
]

TEMPLATE = "plotly_dark"
BG_COLOR = "rgba(0,0,0,0)"
PAPER_COLOR = "rgba(0,0,0,0)"
FONT_FAMILY = "Inter, system-ui, sans-serif"
FONT_COLOR = "#e2e8f0"
GRID_COLOR = "rgba(148,163,184,0.12)"

# INR currency symbol
INR = "\u20b9"


def _base_layout(fig: go.Figure, title: str = "") -> go.Figure:
    """Apply consistent styling to every chart."""
    fig.update_layout(
        template=TEMPLATE,
        title=dict(text=title, font=dict(size=16, color=FONT_COLOR, family=FONT_FAMILY)),
        paper_bgcolor=PAPER_COLOR,
        plot_bgcolor=BG_COLOR,
        font=dict(family=FONT_FAMILY, color=FONT_COLOR, size=12),
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
            orientation="h",
            yanchor="bottom",
            y=-0.25,
            xanchor="center",
            x=0.5,
        ),
    )
    return fig


def _inr_tickvals(max_val: float, steps: int = 6):
    """Generate nice tick values and labels in Indian notation."""
    # Round up to nearest lakh/crore
    if max_val >= 1_00_00_000:
        step = round(max_val / steps / 1_00_00_000) * 1_00_00_000
    elif max_val >= 1_00_000:
        step = round(max_val / steps / 1_00_000) * 1_00_000
    else:
        step = round(max_val / steps / 1000) * 1000
    if step == 0:
        step = 1_00_000

    vals = []
    v = 0
    while v <= max_val * 1.1:
        vals.append(v)
        v += step
    labels = [f"{INR}{format_inr_short(v)}" for v in vals]
    return vals, labels


# ---------------------------------------------------------------------------
# 1. Donut Chart — Total Budget Allocation Across Departments
# ---------------------------------------------------------------------------
def create_donut_chart(df: pd.DataFrame) -> go.Figure:
    agg = aggregate_by_department(df)
    # Pre-format hover values
    hover_text = [
        f"<b>{row['Department']}</b><br>Budget: {INR}{format_inr(row['Allocated_Budget'])}"
        for _, row in agg.iterrows()
    ]
    fig = go.Figure(
        go.Pie(
            labels=agg["Department"],
            values=agg["Allocated_Budget"],
            hole=0.55,
            marker=dict(colors=COLORS[: len(agg)]),
            textinfo="percent+label",
            textfont=dict(size=12),
            hovertext=hover_text,
            hoverinfo="text+percent",
        )
    )
    _base_layout(fig, "Budget Allocation by Department")
    fig.update_layout(
        showlegend=False,
        annotations=[
            dict(
                text=f"Total<br>Budget",
                x=0.5, y=0.5,
                font=dict(size=14, color=FONT_COLOR, family=FONT_FAMILY),
                showarrow=False,
            )
        ],
    )
    return fig


# ---------------------------------------------------------------------------
# 2. Grouped Bar Chart — Allocated vs Spent Per Department
# ---------------------------------------------------------------------------
def create_grouped_bar(df: pd.DataFrame) -> go.Figure:
    agg = aggregate_by_department(df)
    max_val = max(agg["Allocated_Budget"].max(), agg["Spent_Budget"].max())
    tickvals, ticktext = _inr_tickvals(max_val)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=agg["Department"], y=agg["Allocated_Budget"],
        name="Allocated", marker_color=COLORS[0],
        hovertemplate=[
            f"<b>{d}</b><br>Allocated: {INR}{format_inr(v)}<extra></extra>"
            for d, v in zip(agg["Department"], agg["Allocated_Budget"])
        ],
    ))
    fig.add_trace(go.Bar(
        x=agg["Department"], y=agg["Spent_Budget"],
        name="Spent", marker_color=COLORS[2],
        hovertemplate=[
            f"<b>{d}</b><br>Spent: {INR}{format_inr(v)}<extra></extra>"
            for d, v in zip(agg["Department"], agg["Spent_Budget"])
        ],
    ))
    _base_layout(fig, "Allocated vs Spent Budget")
    fig.update_layout(
        barmode="group",
        xaxis=dict(gridcolor=GRID_COLOR),
        yaxis=dict(
            gridcolor=GRID_COLOR,
            tickvals=tickvals,
            ticktext=ticktext,
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 3. Line Graph — Cumulative Spending Trends Over Time
# ---------------------------------------------------------------------------
def create_spending_trend(df: pd.DataFrame) -> go.Figure:
    monthly = aggregate_monthly(df)
    max_val = max(monthly["Cumulative_Allocated"].max(), monthly["Cumulative_Spent"].max())
    tickvals, ticktext = _inr_tickvals(max_val)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["Year_Month"], y=monthly["Cumulative_Allocated"],
        name="Cumulative Allocated",
        mode="lines+markers",
        line=dict(color=COLORS[0], width=3),
        marker=dict(size=6),
        fill="tozeroy",
        fillcolor="rgba(99,102,241,0.10)",
        hovertemplate=[
            f"<b>{m}</b><br>Cumulative Allocated: {INR}{format_inr(v)}<extra></extra>"
            for m, v in zip(monthly["Year_Month"], monthly["Cumulative_Allocated"])
        ],
    ))
    fig.add_trace(go.Scatter(
        x=monthly["Year_Month"], y=monthly["Cumulative_Spent"],
        name="Cumulative Spent",
        mode="lines+markers",
        line=dict(color=COLORS[2], width=3),
        marker=dict(size=6),
        fill="tozeroy",
        fillcolor="rgba(236,72,153,0.10)",
        hovertemplate=[
            f"<b>{m}</b><br>Cumulative Spent: {INR}{format_inr(v)}<extra></extra>"
            for m, v in zip(monthly["Year_Month"], monthly["Cumulative_Spent"])
        ],
    ))
    _base_layout(fig, "Cumulative Spending Trend")
    fig.update_layout(
        xaxis=dict(gridcolor=GRID_COLOR, title="Month"),
        yaxis=dict(
            gridcolor=GRID_COLOR,
            title="Amount",
            tickvals=tickvals,
            ticktext=ticktext,
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 4. Sunburst Chart — Hierarchical Budget -> Department -> Project
# ---------------------------------------------------------------------------
def create_sunburst(df: pd.DataFrame) -> go.Figure:
    # Aggregate at project level
    proj_agg = (
        df.groupby(["Department", "Project"], as_index=False)
        .agg(Spent_Budget=("Spent_Budget", "sum"), Allocated_Budget=("Allocated_Budget", "sum"))
    )

    # Build custom hover text with INR formatting
    proj_agg["hover_text"] = proj_agg.apply(
        lambda r: f"Allocated: {INR}{format_inr(r['Allocated_Budget'])}<br>"
                  f"Spent: {INR}{format_inr(r['Spent_Budget'])}",
        axis=1,
    )

    fig = px.sunburst(
        proj_agg,
        path=["Department", "Project"],
        values="Spent_Budget",
        color="Department",
        color_discrete_sequence=COLORS,
    )
    _base_layout(fig, "Budget Hierarchy -- Spending Breakdown")
    fig.update_traces(
        textinfo="label+percent parent",
        insidetextorientation="radial",
    )
    return fig


# ---------------------------------------------------------------------------
# 5. KPI Indicator Cards (returns a dict of values for the KPIs)
# ---------------------------------------------------------------------------
def create_kpi_figures(df: pd.DataFrame) -> dict:
    """Return a dict of {name: value} for the KPIs."""
    total_budget = df["Allocated_Budget"].sum()
    total_spent  = df["Spent_Budget"].sum()
    variance     = total_budget - total_spent
    utilization  = (total_spent / total_budget * 100) if total_budget > 0 else 0
    num_projects = df["Project"].nunique()
    num_depts    = df["Department"].nunique()

    return {
        "Total Budget":     total_budget,
        "Total Spent":      total_spent,
        "Variance":         variance,
        "Utilization":      utilization,
        "Projects":         num_projects,
        "Departments":      num_depts,
    }


# ---------------------------------------------------------------------------
# 6. Horizontal Bar Chart — Remaining Budget Per Department (MVP chart)
# ---------------------------------------------------------------------------
def create_remaining_bar(df: pd.DataFrame) -> go.Figure:
    agg = aggregate_by_department(df).sort_values("Remaining_Budget", ascending=True)
    max_val = agg["Remaining_Budget"].max()
    tickvals, ticktext = _inr_tickvals(max_val)

    fig = go.Figure(go.Bar(
        x=agg["Remaining_Budget"],
        y=agg["Department"],
        orientation="h",
        marker=dict(
            color=agg["Remaining_Budget"],
            colorscale=[[0, COLORS[2]], [0.5, COLORS[3]], [1, COLORS[4]]],
            showscale=False,
        ),
        hovertemplate=[
            f"<b>{d}</b><br>Remaining: {INR}{format_inr(v)}<extra></extra>"
            for d, v in zip(agg["Department"], agg["Remaining_Budget"])
        ],
    ))
    _base_layout(fig, "Remaining Budget by Department")
    fig.update_layout(
        xaxis=dict(
            gridcolor=GRID_COLOR,
            title="Remaining Budget",
            tickvals=tickvals,
            ticktext=ticktext,
        ),
        yaxis=dict(gridcolor=GRID_COLOR, title=""),
    )
    return fig
