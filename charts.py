import os
import sys
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import viz_utils
# AI-assisted code, checked against the assessment requirements.

# 1. Load CSV files

def load_sales(path="data/daily_sales.csv"):
    return pd.read_csv(path, parse_dates=["date"])


def load_bills(path="data/bills.csv"):
    return pd.read_csv(path, parse_dates=["date"])


def load_weather(path="data/weather.csv"):
    return pd.read_csv(path, parse_dates=["date"])


# 2. Calculate monthly revenue

def monthly_revenue(sales):
    monthly = sales.groupby(
        sales["date"].dt.to_period("M")
    )["revenue"].sum()

    monthly.index = monthly.index.astype(str)
    return monthly.astype(int)


# 3. Calculate outlet revenue

def outlet_revenue(sales):
    return (
        sales.groupby("outlet")["revenue"]
        .sum()
        .sort_values(ascending=False)
        .astype(int)
    )


# 4. Calculate category revenue percentages

def category_mix(sales):
    outlets = outlet_revenue(sales).index

    category_sales = sales.pivot_table(
        index="outlet",
        columns="category",
        values="revenue",
        aggfunc="sum",
        fill_value=0
    )

    category_sales = category_sales.reindex(
        index=outlets,
        columns=viz_utils.CATEGORIES,
        fill_value=0
    )

    percentages = category_sales.div(
        category_sales.sum(axis=1), axis=0
    ) * 100

    return percentages.round(1)


# 5. Calculate bill statistics

def bill_stats(bills):
    amounts = bills["amount"]

    return {
        "bills": int(amounts.count()),
        "median": int(amounts.median()),
        "q1": int(amounts.quantile(0.25)),
        "q3": int(amounts.quantile(0.75)),
        "mean": round(amounts.mean(), 2),
        "pct_over_1000": round(
            (amounts > 1000).mean() * 100, 1
        )
    }


# 6. Compare temperature and cold coffee sales

def temp_vs_cold_coffee(sales, weather):
    cold_coffee = sales[
        sales["category"] == "Cold Coffee"
    ].copy()

    cold_coffee = cold_coffee.rename(
        columns={"items": "cold_coffee_items"}
    )

    df = cold_coffee.merge(
        weather,
        on=["date", "city"],
        how="inner"
    )

    df = df[
        [
            "date",
            "outlet",
            "city",
            "max_temp_c",
            "cold_coffee_items"
        ]
    ]

    r = round(
        df["max_temp_c"].corr(df["cold_coffee_items"]), 2
    )

    return df, r

# AI-assisted (ChatGPT), checked against chart rules C1-C6.

SOURCE = "Source: Thenkoodu Kaapi sales data, 2025"


def add_source(fig):
    fig.text(0.01, 0.01, SOURCE, fontsize=8)


# Q1: Monthly revenue line chart

def chart_q1(monthly):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        monthly.index,
        monthly.values,
        marker="o",
        color=viz_utils.PALETTE["blue"]
    )

    ax.set_title("Monthly revenue across 2025")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (₹)")
    ax.tick_params(axis="x", rotation=45)

    add_source(fig)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    return fig


# Q2: Outlet revenue horizontal bar chart

def chart_q2(outlets):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.barh(
        outlets.index,
        outlets.values,
        color=viz_utils.PALETTE["blue"]
    )

    ax.invert_yaxis()
    ax.set_xlim(left=0)
    ax.set_title("T Nagar earns the most revenue")
    ax.set_xlabel("Revenue (₹)")
    ax.set_ylabel("Outlet")

    add_source(fig)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    return fig


# Q3: Category mix 100% stacked bar chart

def chart_q3(mix):
    fig, ax = plt.subplots(figsize=(9, 5))

    left = [0] * len(mix)

    for category in viz_utils.CATEGORIES:
        values = mix[category].values

        ax.barh(
            mix.index,
            values,
            left=left,
            label=category,
            color=viz_utils.CATEGORY_COLOURS[category]
        )

        left = [
            left[i] + values[i]
            for i in range(len(values))
        ]

    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_title("Revenue mix differs across outlets")
    ax.set_xlabel("Share of outlet revenue (%)")
    ax.set_ylabel("Outlet")
    ax.legend(title="Category", bbox_to_anchor=(1.02, 1))

    add_source(fig)
    fig.tight_layout(rect=[0, 0.05, 0.82, 1])
    return fig


# Q4: Bill amount histogram

def chart_q4(bills, stats):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.hist(
        bills["amount"],
        bins=range(0, 1050, 50),
        range=(0, 1000),
        color=viz_utils.PALETTE["sky"],
        edgecolor=viz_utils.PALETTE["black"]
    )

    ax.axvline(
        stats["median"],
        color=viz_utils.PALETTE["blue"],
        linestyle="--",
        label=f'Median: ₹{stats["median"]}'
    )

    ax.axvline(
        stats["mean"],
        color=viz_utils.PALETTE["vermillion"],
        linestyle="-",
        label=f'Mean: ₹{stats["mean"]:.2f}'
    )

    ax.set_xlim(left=0)
    ax.set_title("Most customer bills are relatively small")
    ax.set_xlabel("Bill amount (₹)")
    ax.set_ylabel("Number of bills")
    ax.legend()

    add_source(fig)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    return fig


# Q5: Temperature and cold coffee scatter plot

def chart_q5(df, r):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.scatter(
        df["max_temp_c"],
        df["cold_coffee_items"],
        color=viz_utils.PALETTE["orange"],
        alpha=0.6
    )

    ax.set_title(
        f"Hotter days are associated with more cold coffee sales (r = {r:.2f})"
    )
    ax.set_xlabel("Maximum temperature (°C)")
    ax.set_ylabel("Cold coffee items sold")

    add_source(fig)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    return fig


def main(argv=None):
    sales = load_sales()
    bills = load_bills()
    weather = load_weather()

    monthly = monthly_revenue(sales)
    outlets = outlet_revenue(sales)
    mix = category_mix(sales)
    stats = bill_stats(bills)
    df, r = temp_vs_cold_coffee(sales, weather)

    os.makedirs("out", exist_ok=True)

    charts = [
        chart_q1(monthly),
        chart_q2(outlets),
        chart_q3(mix),
        chart_q4(bills, stats),
        chart_q5(df, r)
    ]

    for i, fig in enumerate(charts, start=1):
        fig.savefig(f"out/q{i}.png", dpi=150)
        plt.close(fig)

    print(
        f"Rows: {len(sales)} "
        f"(outlets {sales['outlet'].nunique()}, "
        f"days {sales['date'].nunique()})"
    )

    print(f"Total revenue: Rs {int(sales['revenue'].sum())}")

    best = monthly.idxmax()
    lowest = monthly.idxmin()

    print(
        f"Best month: {best} (Rs {int(monthly[best])}), "
        f"lowest: {lowest} (Rs {int(monthly[lowest])})"
    )

    print(
        f"Top outlet: {outlets.index[0]} "
        f"(Rs {int(outlets.iloc[0])})"
    )

    print(
        f"Bills: median Rs {stats['median']}, "
        f"average Rs {stats['mean']:.2f}, "
        f"over Rs 1000: {stats['pct_over_1000']:.1f}%"
    )

    print(f"Temperature vs cold coffee: r = {r:.2f}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
