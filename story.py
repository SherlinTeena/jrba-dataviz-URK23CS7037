import os
import sys

import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import viz_utils


# --------------------------------------------------
# 1. Calculate monthly category revenue percentages
# --------------------------------------------------

def monthly_mix(sales):
    """Calculate each category's percentage of monthly revenue."""

    sales = sales.copy()
    sales["date"] = pd.to_datetime(sales["date"])

    monthly = sales.pivot_table(
        index=sales["date"].dt.to_period("M").astype(str),
        columns="category",
        values="revenue",
        aggfunc="sum",
        fill_value=0
    )

    monthly = monthly.reindex(
        columns=viz_utils.CATEGORIES,
        fill_value=0
    )

    monthly = monthly.div(
        monthly.sum(axis=1),
        axis=0
    ) * 100

    return monthly.round(1)


# --------------------------------------------------
# 2. Create the data story chart
# --------------------------------------------------

def story_chart(mix):
    """Create an annotated chart highlighting Cold Coffee."""

    fig, ax = plt.subplots(figsize=(12, 7))

    months = list(mix.index)
    x = list(range(len(months)))

    # Draw all five category lines
    for category in viz_utils.CATEGORIES:

        values = mix[category].values

        if category == "Cold Coffee":
            ax.plot(
                x,
                values,
                color=viz_utils.PALETTE["orange"],
                linewidth=3,
                marker="o"
            )
        else:
            ax.plot(
                x,
                values,
                color=viz_utils.GREY,
                linewidth=1.5,
                marker="o",
                alpha=0.8
            )

        # Direct label at the right end of every line
        ax.text(
            x[-1] + 0.15,
            values[-1],
            category,
            fontsize=9,
            va="center",
            color=(
                viz_utils.PALETTE["orange"]
                if category == "Cold Coffee"
                else viz_utils.GREY
            )
        )

    # Find the peak and lowest Cold Coffee months
    cold = mix["Cold Coffee"]

    peak_month = cold.idxmax()
    low_month = cold.idxmin()

    peak_x = months.index(peak_month)
    low_x = months.index(low_month)

    peak_value = cold.loc[peak_month]
    low_value = cold.loc[low_month]

    # Annotation for the peak month
    ax.annotate(
        f"Peak: {peak_value:.1f}% ({peak_month})",
        xy=(peak_x, peak_value),
        xytext=(-75, 35),
        textcoords="offset points",
        arrowprops=dict(arrowstyle="->"),
        fontsize=9
    )

    # Annotation for the lowest month
    ax.annotate(
        f"Lowest: {low_value:.1f}% ({low_month})",
        xy=(low_x, low_value),
        xytext=(-90, -35),
        textcoords="offset points",
        arrowprops=dict(arrowstyle="->"),
        fontsize=9
    )

    # Headline with the main finding
    ax.set_title(
        "Cold Coffee reaches 19.5% of revenue in May 2025",
        fontsize=14,
        fontweight="bold",
        pad=20
    )

    ax.set_xlabel("Month")
    ax.set_ylabel("Share of monthly revenue (%)")

    ax.set_xticks(x)
    ax.set_xticklabels(months, rotation=45, ha="right")

    ax.set_ylim(bottom=0)
    ax.set_xlim(-0.3, len(months) + 1.2)

    ax.grid(axis="y", alpha=0.25)

    fig.text(
        0.01,
        0.01,
        "Source: Thenkoodu Kaapi daily sales data",
        fontsize=8
    )

    fig.tight_layout(rect=[0, 0.04, 1, 1])

    return fig


# --------------------------------------------------
# 3. Main function
# --------------------------------------------------

def main(argv=None):

    sales = pd.read_csv(
        "data/daily_sales.csv",
        parse_dates=["date"]
    )

    mix = monthly_mix(sales)

    cold = mix["Cold Coffee"]

    january = cold.loc["2025-01"]
    peak_month = cold.idxmax()
    peak_value = cold.max()
    low_month = cold.idxmin()
    low_value = cold.min()

    print(
        f"Cold Coffee share: Jan {january:.1f}%, "
        f"peak {peak_month} {peak_value:.1f}%, "
        f"low {low_month} {low_value:.1f}%"
    )

    fig = story_chart(mix)

    os.makedirs("out", exist_ok=True)

    fig.savefig(
        "out/story.png",
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print("Saved out/story.png")

    return 0


if __name__ == "__main__":
    sys.exit(main())
