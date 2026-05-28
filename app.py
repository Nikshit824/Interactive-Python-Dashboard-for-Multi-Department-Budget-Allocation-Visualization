"""
app.py — Enterprise Multi-Department Budget Dashboard
=====================================================
Main entry point. Defines the Dash layout (sidebar + main content),
initialises the data stores, and registers callbacks.

Run:
    python app.py

Then open http://localhost:8050 in your browser.
"""

import dash
from dash import dcc, html
import dash_bootstrap_components as dbc

from data_loader import get_data
from callbacks import register_callbacks

# ---------------------------------------------------------------------------
# Load & serialise the master dataset once at startup
# ---------------------------------------------------------------------------
df = get_data()
MASTER_JSON = df.to_json(date_format="iso", orient="split")

# Pre-compute filter options
ALL_DEPARTMENTS = sorted(df["Department"].unique().tolist())
DATE_MIN = df["Date"].min()
DATE_MAX = df["Date"].max()

# ---------------------------------------------------------------------------
# Dash App
# ---------------------------------------------------------------------------
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.SLATE],
    title="Budget Dashboard",
    update_title="Updating…",
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        {"name": "description", "content": "Enterprise Multi-Department Budget Allocation Dashboard"},
    ],
)

server = app.server  # for production deployment

# ---------------------------------------------------------------------------
# Helper: KPI Card component
# ---------------------------------------------------------------------------
def kpi_card(label: str, value_id: str, icon: str) -> html.Div:
    return html.Div(
        className="kpi-card",
        children=[
            html.Span(icon, className="kpi-icon"),
            html.Div(label, className="kpi-label"),
            html.Div(id=value_id, className="kpi-value", children="—"),
        ],
    )


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
app.layout = html.Div(
    id="app-container",
    children=[
        # --- Hidden data stores -------------------------------------------
        dcc.Store(id="master-data-store", data=MASTER_JSON),
        dcc.Store(id="filtered-data-store"),

        # =================================================================
        # SIDEBAR
        # =================================================================
        html.Aside(
            id="sidebar",
            children=[
                # Brand
                html.Div(
                    className="sidebar-brand",
                    children=[
                        html.Div("📊", className="brand-icon"),
                        html.Div([
                            html.H2("BudgetVista"),
                            html.P("Enterprise Dashboard"),
                        ]),
                    ],
                ),

                # Department filter
                html.Div(
                    className="filter-section",
                    children=[
                        html.Label("Departments", className="filter-label"),
                        dcc.Dropdown(
                            id="dept-filter",
                            options=[{"label": d, "value": d} for d in ALL_DEPARTMENTS],
                            value=[],          # empty = show all
                            multi=True,
                            placeholder="All Departments",
                            clearable=True,
                        ),
                    ],
                ),

                # Date range filter
                html.Div(
                    className="filter-section",
                    children=[
                        html.Label("Date Range", className="filter-label"),
                        dcc.DatePickerRange(
                            id="date-range-picker",
                            min_date_allowed=DATE_MIN,
                            max_date_allowed=DATE_MAX,
                            start_date=DATE_MIN,
                            end_date=DATE_MAX,
                            display_format="MMM D, YYYY",
                        ),
                    ],
                ),

                # Spacer
                html.Div(style={"flex": "1"}),

                # Sidebar footer
                html.Div(
                    style={"fontSize": "11px", "color": "var(--text-muted)", "textAlign": "center"},
                    children=[
                        html.P(f"Data: {len(df):,} records"),
                        html.P(f"{len(ALL_DEPARTMENTS)} departments"),
                    ],
                ),
            ],
        ),

        # =================================================================
        # MAIN CONTENT
        # =================================================================
        html.Main(
            id="main-content",
            children=[
                # Page header
                html.Div(
                    className="page-header",
                    children=[
                        html.H1("Multi-Department Budget Overview"),
                        html.P("Real-time insights into budget allocation, spending, and variance across departments."),
                    ],
                ),

                # --- KPI Cards -------------------------------------------
                html.Div(
                    className="kpi-row",
                    children=[
                        kpi_card("Total Budget",  "kpi-total-budget",  "💰"),
                        kpi_card("Total Spent",   "kpi-total-spent",   "💸"),
                        kpi_card("Variance",      "kpi-variance",      "📈"),
                        kpi_card("Utilization",   "kpi-utilization",   "⚡"),
                        kpi_card("Projects",      "kpi-projects",      "📁"),
                        kpi_card("Departments",   "kpi-departments",   "🏢"),
                    ],
                ),

                # --- Chart Row 1: Donut + Grouped Bar ---------------------
                html.Div(
                    className="section-title",
                    children=[html.Span("📊", className="section-icon"), "Allocation & Spending"],
                ),
                html.Div(
                    className="chart-grid",
                    children=[
                        html.Div(
                            className="chart-card",
                            children=[
                                dcc.Graph(
                                    id="donut-chart",
                                    config={"displayModeBar": False},
                                    style={"height": "340px"},
                                ),
                            ],
                        ),
                        html.Div(
                            className="chart-card",
                            children=[
                                dcc.Graph(
                                    id="grouped-bar-chart",
                                    config={"displayModeBar": False},
                                    style={"height": "340px"},
                                ),
                            ],
                        ),
                    ],
                ),

                # --- Chart Row 2: Trend (full-width) ---------------------
                html.Div(
                    className="section-title",
                    children=[html.Span("📈", className="section-icon"), "Spending Trends"],
                ),
                html.Div(
                    className="chart-grid full-width",
                    children=[
                        html.Div(
                            className="chart-card",
                            children=[
                                dcc.Graph(
                                    id="spending-trend",
                                    config={"displayModeBar": False},
                                    style={"height": "360px"},
                                ),
                            ],
                        ),
                    ],
                ),

                # --- Chart Row 3: Sunburst + Remaining Bar ---------------
                html.Div(
                    className="section-title",
                    children=[html.Span("🔍", className="section-icon"), "Deep Dive Analysis"],
                ),
                html.Div(
                    className="chart-grid",
                    children=[
                        html.Div(
                            className="chart-card",
                            children=[
                                dcc.Graph(
                                    id="sunburst-chart",
                                    config={"displayModeBar": False},
                                    style={"height": "380px"},
                                ),
                            ],
                        ),
                        html.Div(
                            className="chart-card",
                            children=[
                                dcc.Graph(
                                    id="remaining-bar",
                                    config={"displayModeBar": False},
                                    style={"height": "380px"},
                                ),
                            ],
                        ),
                    ],
                ),

                # --- Footer ----------------------------------------------
                html.Footer(
                    className="dashboard-footer",
                    children="BudgetVista © 2025 — Enterprise Budget Analytics Dashboard",
                ),
            ],
        ),
    ],
)

# ---------------------------------------------------------------------------
# Register callbacks
# ---------------------------------------------------------------------------
register_callbacks(app)

# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("\n>>  BudgetVista Dashboard starting...")
    print("   Open  http://localhost:8050  in your browser\n")
    app.run(debug=True, host="0.0.0.0", port=8050)
