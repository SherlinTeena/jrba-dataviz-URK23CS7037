import os
import sys

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import viz_utils


# --------------------------------------------------
# 1. Get all outlet names
# --------------------------------------------------

def outlet_options(sales):
    """Return All outlets followed by outlet names in alphabetical order."""
    outlets = sorted(sales["outlet"].dropna().unique().tolist())
    return ["All outlets"] + outlets


# --------------------------------------------------
# 2. Prepare data for the dashboard panels
# --------------------------------------------------

def panel_data(sales, bills, outlet="All outlets"):
    """Prepare monthly revenue, category revenue and bill-count heatmap."""

    if outlet == "All outlets":
        selected_sales = sales.copy()
        selected_bills = bills.copy()
    else:
        selected_sales = sales[sales["outlet"] == outlet].copy()
        selected_bills = bills[bills["outlet"] == outlet].copy()

    # Monthly revenue
    selected_sales["date"] = pd.to_datetime(selected_sales["date"])

    monthly = (
        selected_sales
        .groupby(selected_sales["date"].dt.to_period("M"))["revenue"]
        .sum()
    )
    monthly.index = monthly.index.astype(str)
    monthly = monthly.astype(int)

    # Revenue by category, sorted smallest to largest
    cats = (
        selected_sales.groupby("category")["revenue"]
        .sum()
        .sort_values()
        .astype(int)
    )

    # Bill counts by weekday and hour
    selected_bills["date"] = pd.to_datetime(selected_bills["date"])

    selected_bills["weekday"] = (
        selected_bills["date"].dt.dayofweek
    )

    if "hour" in selected_bills.columns:
        selected_bills["hour"] = pd.to_numeric(
            selected_bills["hour"], errors="coerce"
        )
    else:
        selected_bills["hour"] = selected_bills["date"].dt.hour

    weekdays = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    hours = list(range(6, 23))

    heat = (
        selected_bills
        .groupby(["weekday", "hour"])
        .size()
        .unstack(fill_value=0)
    )

    heat = heat.reindex(
        index=range(7),
        columns=hours,
        fill_value=0
    )

    heat.index = weekdays
    heat = heat.astype(int)

    return monthly, cats, heat


# --------------------------------------------------
# 3. Build the interactive dashboard
# --------------------------------------------------

def build_dashboard(sales, bills):
    """Build a Plotly dashboard with an outlet dropdown."""

    options = outlet_options(sales)

    fig = make_subplots(
        rows=2,
        cols=2,
        specs=[
            [{"colspan": 2}, None],
            [{}, {}]
        ],
        subplot_titles=(
            "Monthly Revenue",
            "Revenue by Category",
            "Customer Visits by Day and Hour"
        ),
        vertical_spacing=0.15,
        horizontal_spacing=0.12
    )

    # Add three traces for every outlet option
    for option in options:

        monthly, cats, heat = panel_data(
            sales, bills, option
        )

        visible = option == "All outlets"

        # Monthly revenue line
        fig.add_trace(
            go.Scatter(
                x=monthly.index.tolist(),
                y=monthly.values.tolist(),
                mode="lines+markers",
                name=option,
                visible=visible,
                customdata=[
                    viz_utils.format_inr(value)
                    for value in monthly.values
                ],
                hovertemplate=(
                    "Month: %{x}<br>"
                    "Revenue: %{customdata}"
                    "<extra></extra>"
                ),
                line=dict(color=viz_utils.PALETTE["blue"])
            ),
            row=1,
            col=1
        )

        # Revenue by category
        category_colours = [
            viz_utils.CATEGORY_COLOURS.get(
                category,
                viz_utils.PALETTE["blue"]
            )
            for category in cats.index
        ]

        fig.add_trace(
            go.Bar(
                x=cats.values.tolist(),
                y=cats.index.tolist(),
                orientation="h",
                name=option,
                visible=visible,
                marker_color=category_colours,
                customdata=[
                    viz_utils.format_inr(value)
                    for value in cats.values
                ],
                hovertemplate=(
                    "Category: %{y}<br>"
                    "Revenue: %{customdata}"
                    "<extra></extra>"
                )
            ),
            row=2,
            col=1
        )

        # Day and hour heatmap
        fig.add_trace(
            go.Heatmap(
                z=heat.values.tolist(),
                x=heat.columns.tolist(),
                y=heat.index.tolist(),
                name=option,
                visible=visible,
                colorscale=[
                    [0, "#FFFFFF"],
                    [1, "#0072B2"]
                ],
                hovertemplate=(
                    "Day: %{y}<br>"
                    "Hour: %{x}:00<br>"
                    "Bills: %{z}"
                    "<extra></extra>"
                )
            ),
            row=2,
            col=2
        )

    # Create one dropdown button for each outlet
    buttons = []

    for index, option in enumerate(options):

        mask = [False] * (len(options) * 3)

        start = index * 3
        mask[start:start + 3] = [True, True, True]

        buttons.append(
            dict(
                label=option,
                method="update",
                args=[
                    {"visible": mask},
                    {
                        "title.text": (
                            "Thenkoodu Kaapi – " + option
                        )
                    }
                ]
            )
        )

    # Dashboard layout
    fig.update_layout(
        title=dict(
            text="Thenkoodu Kaapi – All outlets",
            x=0.5,
            xanchor="center"
        ),
        height=750,
        template="plotly_white",
        barmode="group",
        margin=dict(t=130, b=70, l=70, r=50),
        updatemenus=[
            dict(
                buttons=buttons,
                direction="down",
                showactive=True,
                x=0.02,
                y=1.16,
                xanchor="left",
                yanchor="top"
            )
        ],
        annotations=[
            dict(
                text="Select outlet:",
                x=0.02,
                y=1.23,
                xref="paper",
                yref="paper",
                showarrow=False,
                xanchor="left"
            )
        ]
    )

    # Axis labels and zero-based value axes
    fig.update_xaxes(
        title_text="Month",
        row=1,
        col=1
    )

    fig.update_yaxes(
        title_text="Revenue (₹)",
        rangemode="tozero",
        row=1,
        col=1
    )

    fig.update_xaxes(
        title_text="Revenue (₹)",
        rangemode="tozero",
        row=2,
        col=1
    )

    fig.update_yaxes(
        title_text="Category",
        row=2,
        col=1
    )

    fig.update_xaxes(
        title_text="Hour of day",
        row=2,
        col=2
    )

    fig.update_yaxes(
        title_text="Day of week",
        row=2,
        col=2
    )

    return fig


# --------------------------------------------------
# 4. Save the dashboard as an HTML webpage
# --------------------------------------------------

def write_dashboard(fig, path="docs/index.html"):
    """Create the output folder and save the dashboard."""

    folder = os.path.dirname(path)

    if folder:
        os.makedirs(folder, exist_ok=True)

    fig.write_html(
        path,
        include_plotlyjs="cdn",
        full_html=True
    )

    return path


# --------------------------------------------------
# 5. Main function
# --------------------------------------------------

def main(argv=None):

    sales = pd.read_csv(
        "data/daily_sales.csv",
        parse_dates=["date"]
    )

    bills = pd.read_csv(
        "data/bills.csv",
        parse_dates=["date"]
    )

    fig = build_dashboard(sales, bills)

    path = write_dashboard(fig)

    size_kb = os.path.getsize(path) / 1024

    print(
        f"Dashboard: {len(fig.data)} traces, "
        f"{len(outlet_options(sales))} outlet options"
    )

    print(
        f"Saved {path} ({size_kb:.1f} KB)"
    )

    return 0


if __name__ == "__main__":
    sys.exit(main())
