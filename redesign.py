


import os
import sys
import math
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import viz_utils


# Task 2 - Data preparation functions

def weekday_weekend(sales):
    daily_outlet = sales.groupby(
        ["date", "outlet"]
    )["revenue"].sum().reset_index()

    daily_outlet["day"] = daily_outlet["date"].dt.dayofweek

    weekday = daily_outlet[
        daily_outlet["day"] < 5
    ]["revenue"].mean()

    weekend = daily_outlet[
        daily_outlet["day"] >= 5
    ]["revenue"].mean()

    return {
        "Weekday": int(round(weekday)),
        "Weekend": int(round(weekend))
    }


def lie_factor(v1, v2, axis_min=0):
    data_change = (v2 - v1) / v1

    shown_change = (
        (v2 - axis_min) - (v1 - axis_min)
    ) / (v1 - axis_min)

    return round(shown_change / data_change, 2)


def monthly_items(sales):
    coffee = sales[
        sales["category"].isin(
            ["Filter Coffee", "Cold Coffee"]
        )
    ]

    monthly = coffee.pivot_table(
        index=sales.loc[coffee.index, "date"].dt.to_period("M").astype(str),
        columns="category",
        values="items",
        aggfunc="sum",
        fill_value=0
    )

    monthly = monthly.reindex(
        columns=["Filter Coffee", "Cold Coffee"],
        fill_value=0
    )

    monthly.index.name = None

    return monthly.astype(int)


def city_share(sales):
    city_revenue = sales.groupby("city")["revenue"].sum()

    percentages = (
        city_revenue / city_revenue.sum()
    ) * 100

    return percentages.sort_values(
        ascending=False
    ).round(1)

# Colour and accessibility calculations

def relative_luminance(colour):
    rgb = [
        int(colour[i:i + 2], 16) / 255
        for i in (1, 3, 5)
    ]

    linear = []

    for c in rgb:
        if c <= 0.04045:
            linear.append(c / 12.92)
        else:
            linear.append(((c + 0.055) / 1.055) ** 2.4)

    luminance = (
        0.2126 * linear[0]
        + 0.7152 * linear[1]
        + 0.0722 * linear[2]
    )

    return round(luminance, 4)


def contrast_ratio(c1, c2):
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)

    lighter = max(l1, l2)
    darker = min(l1, l2)

    return round(
        (lighter + 0.05) / (darker + 0.05), 2
    )


def simulate_deuteranopia(colour):
    rgb = [
        int(colour[i:i + 2], 16) / 255
        for i in (1, 3, 5)
    ]

    linear = []

    for c in rgb:
        if c <= 0.04045:
            linear.append(c / 12.92)
        else:
            linear.append(((c + 0.055) / 1.055) ** 2.4)

    matrix = [
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501, 0.047413],
        [-0.011820, 0.042940, 0.968881]
    ]

    new_rgb = []

    for row in matrix:
        value = sum(
            row[i] * linear[i] for i in range(3)
        )

        value = max(0, min(1, value))

        if value <= 0.0031308:
            converted = 12.92 * value
        else:
            converted = (
                1.055 * (value ** (1 / 2.4)) - 0.055
            )

        new_rgb.append(round(converted * 255))

    return "#{:02X}{:02X}{:02X}".format(*new_rgb)


def colour_distance(c1, c2):
    rgb1 = tuple(
        int(c1[i:i + 2], 16) for i in (1, 3, 5)
    )

    rgb2 = tuple(
        int(c2[i:i + 2], 16) for i in (1, 3, 5)
    )

    return round(math.dist(rgb1, rgb2), 1)

# AI-assisted (ChatGPT), checked by me.

SOURCE = "Source: Thenkoodu Kaapi sales data, 2025"


def add_source(fig):
    fig.text(0.01, 0.01, SOURCE, fontsize=8)


# Redesign 1: Weekday vs Weekend
def fix_chart1(ww):
    fig, ax = plt.subplots(figsize=(8, 5))

    labels = list(ww.keys())
    values = list(ww.values())

    bars = ax.bar(
        labels,
        values,
        color=viz_utils.PALETTE["blue"]
    )

    ax.set_title("Average Daily Revenue: Weekday vs Weekend")
    ax.set_xlabel("Day Type")
    ax.set_ylabel("Average Revenue per Outlet per Day (₹)")
    ax.set_ylim(bottom=0)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"₹{value:,}",
            ha="center",
            va="bottom"
        )

    difference = (
        (ww["Weekend"] - ww["Weekday"])
        / ww["Weekday"] * 100
    )

    ax.set_title(
        f"Weekend revenue is {difference:.1f}% higher than weekday revenue"
    )

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


# Redesign 2: Monthly Coffee Sales
def fix_chart2(items):
    fig, ax = plt.subplots(figsize=(8, 5))

    x = range(len(items))

    ax.plot(
        x,
        items["Filter Coffee"],
        color=viz_utils.PALETTE["blue"],
        marker="o"
    )

    ax.plot(
        x,
        items["Cold Coffee"],
        color=viz_utils.PALETTE["orange"],
        marker="o"
    )

    ax.set_title("Monthly Filter Coffee and Cold Coffee Sales")
    ax.set_xlabel("Month")
    ax.set_ylabel("Cups Sold")
    ax.set_ylim(bottom=0)

    ax.set_xticks(list(x))
    ax.set_xticklabels(items.index, rotation=45, ha="right")

    ax.text(
        len(items) - 1,
        items["Filter Coffee"].iloc[-1],
        "Filter Coffee"
    )

    ax.text(
        len(items) - 1,
        items["Cold Coffee"].iloc[-1],
        "Cold Coffee"
    )

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


# Redesign 3: Revenue Share by City
def fix_chart3(share):
    fig, ax = plt.subplots(figsize=(8, 5))

    cities = share.index.tolist()[::-1]
    values = share.values[::-1]

    bars = ax.barh(
        cities,
        values,
        color=viz_utils.PALETTE["blue"]
    )

    ax.set_title("Percentage of Revenue by City")
    ax.set_xlabel("Share of Total Revenue (%)")
    ax.set_ylabel("City")
    ax.set_xlim(left=0)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2,
            f" {value:.1f}%",
            va="center"
        )

    add_source(fig)
    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig

# Main function

def main(argv=None):
    sales = pd.read_csv(
        "data/daily_sales.csv",
        parse_dates=["date"]
    )

    # Calculate values
    ww = weekday_weekend(sales)
    items = monthly_items(sales)
    share = city_share(sales)

    # Calculate lie factors
    lie_bad = lie_factor(
        ww["Weekday"], ww["Weekend"], 38000
    )

    lie_good = lie_factor(
        ww["Weekday"], ww["Weekend"], 0
    )

    # May coffee sales
    may = items.loc["2025-05"]
    ratio = round(
        may["Filter Coffee"] / may["Cold Coffee"], 2
    )

    # Colour contrast
    yellow_contrast = contrast_ratio(
        "#F0E442", "#FFFFFF"
    )

    navy_contrast = contrast_ratio(
        "#1F3864", "#FFFFFF"
    )

    # Deuteranopia simulation
    red = simulate_deuteranopia("#D62728")
    green = simulate_deuteranopia("#2CA02C")

    blue = simulate_deuteranopia("#0072B2")
    orange = simulate_deuteranopia("#E69F00")

    red_distance = colour_distance("#D62728", "#2CA02C")
    red_sim_distance = colour_distance(red, green)

    blue_distance = colour_distance("#0072B2", "#E69F00")
    blue_sim_distance = colour_distance(blue, orange)

    # Print the six expected output lines
    print(
        f"Weekday Rs {ww['Weekday']}, weekend Rs {ww['Weekend']}: "
        f"lie factor {lie_bad:.2f} (axis from 38000), "
        f"{lie_good:.1f} (axis from 0)"
    )

    print(
        f"May 2025: Filter Coffee {may['Filter Coffee']} cups, "
        f"Cold Coffee {may['Cold Coffee']} cups "
        f"(ratio {ratio:.2f})"
    )

    print("City share: " + ", ".join(
        f"{city} {value:.1f}%"
        for city, value in share.items()
    ))

    print(
        f"Contrast on white: yellow #F0E442 {yellow_contrast:.2f}, "
        f"navy #1F3864 {navy_contrast:.2f}"
    )

    print(
        f"Deuteranopia: red -> {red}, green -> {green}, "
        f"distance {red_distance:.1f} -> {red_sim_distance:.1f}"
    )

    print(
        f"Deuteranopia: blue -> {blue}, orange -> {orange}, "
        f"distance {blue_distance:.1f} -> {blue_sim_distance:.1f}"
    )

    # Generate redesigned charts
    os.makedirs("out", exist_ok=True)

    figures = [
        fix_chart1(ww),
        fix_chart2(items),
        fix_chart3(share)
    ]

    filenames = [
        "out/fixed1.png",
        "out/fixed2.png",
        "out/fixed3.png"
    ]

    for fig, filename in zip(figures, filenames):
        fig.savefig(filename, dpi=150)
        plt.close(fig)

    return 0


if __name__ == "__main__":
    sys.exit(main())

