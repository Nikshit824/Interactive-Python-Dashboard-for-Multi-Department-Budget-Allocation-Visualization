"""
callbacks.py — Dash Callbacks & Interactivity
===============================================
Links sidebar filters to all charts via dcc.Store for
client-side data caching and performance.
All monetary values formatted in INR (Indian Rupees).
"""

import io
import pandas as pd
from dash import Input, Output, State, callback, no_update


def register_callbacks(app):
    """Register all Dash callbacks on the given app instance."""

    # ------------------------------------------------------------------
    # Callback 1:  Sidebar filters -> dcc.Store (filtered data)
    # ------------------------------------------------------------------
    @app.callback(
        Output("filtered-data-store", "data"),
        [
            Input("dept-filter", "value"),
            Input("date-range-picker", "start_date"),
            Input("date-range-picker", "end_date"),
        ],
        State("master-data-store", "data"),
    )
    def filter_data(departments, start_date, end_date, master_json):
        if master_json is None:
            return no_update

        df = pd.read_json(io.StringIO(master_json), orient="split")

        # Department filter
        if departments and len(departments) > 0:
            df = df[df["Department"].isin(departments)]

        # Date range filter
        if start_date:
            df = df[df["Date"] >= start_date]
        if end_date:
            df = df[df["Date"] <= end_date]

        return df.to_json(date_format="iso", orient="split")

    # ------------------------------------------------------------------
    # Callback 2:  dcc.Store -> all six chart outputs + KPI cards
    # ------------------------------------------------------------------
    @app.callback(
        [
            Output("donut-chart",        "figure"),
            Output("grouped-bar-chart",  "figure"),
            Output("spending-trend",     "figure"),
            Output("sunburst-chart",     "figure"),
            Output("remaining-bar",      "figure"),
            # KPI values
            Output("kpi-total-budget",   "children"),
            Output("kpi-total-spent",    "children"),
            Output("kpi-variance",       "children"),
            Output("kpi-utilization",    "children"),
            Output("kpi-projects",       "children"),
            Output("kpi-departments",    "children"),
        ],
        Input("filtered-data-store", "data"),
    )
    def update_charts(filtered_json):
        # Late import to avoid circular dependency
        from components import (
            create_donut_chart,
            create_grouped_bar,
            create_spending_trend,
            create_sunburst,
            create_remaining_bar,
            create_kpi_figures,
        )
        from data_loader import format_inr

        INR = "\u20b9"

        if filtered_json is None:
            return [no_update] * 11

        df = pd.read_json(io.StringIO(filtered_json), orient="split")

        if df.empty:
            # Return empty figures
            import plotly.graph_objects as go
            empty = go.Figure()
            empty.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                annotations=[dict(
                    text="No data matches<br>current filters",
                    xref="paper", yref="paper",
                    x=0.5, y=0.5,
                    showarrow=False,
                    font=dict(size=16, color="#94a3b8"),
                )],
            )
            return [empty] * 5 + [f"{INR}0", f"{INR}0", f"{INR}0", "0%", "0", "0"]

        # Build all charts
        donut     = create_donut_chart(df)
        bar       = create_grouped_bar(df)
        trend     = create_spending_trend(df)
        sunburst  = create_sunburst(df)
        remaining = create_remaining_bar(df)
        kpis      = create_kpi_figures(df)

        return [
            donut,
            bar,
            trend,
            sunburst,
            remaining,
            f"{INR}{format_inr(kpis['Total Budget'])}",
            f"{INR}{format_inr(kpis['Total Spent'])}",
            f"{INR}{format_inr(kpis['Variance'])}",
            f"{kpis['Utilization']:.1f}%",
            str(int(kpis["Projects"])),
            str(int(kpis["Departments"])),
        ]
