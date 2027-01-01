"""A matched comparison, calculated exclusively from the generated result tables."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

OUT = Path(__file__).resolve().parents[1] / "results"
INK, MUTED, WARM, COOL = "#142d42", "#425973", "#b13c27", "#00796c"


def price_plot():
    """Use the scenario table so the figure can be checked without a fitted model."""
    with (OUT / "invoice_cost.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["penalty"] == "0.2" and r["sensors"] == "9"]
    fig = plt.figure(figsize=(13.5, 6.6), facecolor="white")
    fig.text(.06, .91, "Who pays for eight more thermometers?", fontsize=23, weight="bold")
    fig.text(.06, .85, "Average change in simulated grower receipts per invoice, after paying for nine loggers instead of one.",
             fontsize=13, color=MUTED)
    labels = ["One hour", "Three hours", "Six hours"]
    for i, (scope, label) in enumerate([("all", "All recorded hours with complete data"),
                                        ("first48", "Complete hours within the first 48 hours")]):
        ax = fig.add_axes([.125 + .466 * i, .275, .34, .40])
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.set_title(label, loc="left", fontsize=13, weight="bold", pad=14)
        ax.set(xlim=(-1080, 555), ylim=(-.55, 2.55), yticks=[0, 1, 2], yticklabels=labels,
               xticks=[-1000, -500, 0, 500], xticklabels=["−$1,000", "−$500", "$0", "+$500"])
        ax.tick_params(length=0, pad=7, labelsize=10)
        ax.grid(axis="x", color="#dfe7ea")
        ax.axvline(0, color=INK, lw=1)
        for rule, color, dy in [("any", WARM, -.17), ("majority", COOL, .17)]:
            values = sorted((int(r["required_hours"]), float(r["net_change_vs_one_usd"]))
                            for r in rows if r["rule"] == rule and r["scope"] == scope)
            for j, (_, v) in enumerate(values):
                ax.barh(j + dy, v, color=color, height=.25)
                sign, side, dx = ("−", "right", -24) if v < 0 else ("+", "left", 24)
                ax.text(v+dx, j+dy, f"{sign}${abs(v):,.0f}", ha=side, va="center",
                        weight="bold", color=color, size=10)
        ax.invert_yaxis()
    fig.text(.06, .76, "■  Any sensor", color=WARM, weight="bold")
    fig.text(.206, .76, "■  Strict majority", color=COOL, weight="bold")
    fig.text(.06, .153, "Each row gives the number of flagged hours required for a single 20% deduction on a USD 10,000 invoice.",
             weight="bold", fontsize=11)
    fig.text(.06, .098, "Five strawberry records, equally weighted. The baseline averages over all nine single locations. Extra devices cost USD 135.99.",
             color=MUTED, fontsize=10.5)
    fig.text(.06, .055, "Sources include Li et al. (2026) and an Elitech retail price. Neither time window establishes who had custody. Payments are hypothetical.",
             color=MUTED, fontsize=10.5)
    fig.savefig(OUT / "invoice.png", dpi=122, facecolor="white")
    plt.close(fig)


def main():
    with (OUT / "all_sizes.csv").open() as f:
        data = [r for r in csv.DictReader(f) if r["weighting"] == "matched_hours" and int(r["k"]) % 2]
    with (OUT / "time_sensitivity.csv").open() as f:
        series = [r for r in csv.DictReader(f) if r["scope"] == "all" and r["group"] != "all"]
    plt.rcParams.update({"font.size": 12, "text.color": INK, "xtick.color": MUTED,
                         "ytick.color": MUTED, "axes.labelcolor": MUTED})
    price_plot()
    fig = plt.figure(figsize=(13.5, 6.65), facecolor="white")
    fig.text(.06, .91, "The same strawberry records, two payment rules", fontsize=23, weight="bold")
    fig.text(.06, .85, "Simulated deductions across 467 complete hours. At least three of six time points must qualify within each hour.",
             color=MUTED, fontsize=13)
    ax = fig.add_axes([.087, .225, .43, .48])
    right = fig.add_axes([.614, .225, .32, .48])
    for panel in (ax, right):
        panel.spines[:].set_visible(False)
        panel.tick_params(length=0, pad=7)
        panel.set_axisbelow(True)
    ax.grid(axis="y", color="#dfe7ea")
    ax.set_title("Share of hours flagged", loc="left", fontsize=15, weight="bold", pad=15)
    for rule, color, title, shape in [("any", WARM, "Any sensor above 4°C", "o"),
                                     ("majority", COOL, "Majority above 4°C", "s")]:
        points = [r for r in data if r["rule"] == rule]
        xs, ys = [int(r["k"]) for r in points], [float(r["rate"]) for r in points]
        ax.plot(xs, ys, marker=shape, lw=2.8, ms=7, color=color)
        ax.text(xs[-1]+.25, ys[-1], f"{ys[-1]:.1%}", va="center", color=color, weight="bold")
        ax.text(4.55, ys[2]+(.055 if rule=="any" else .048), title, color=color, fontsize=12,
                ha="center", weight="bold", bbox=dict(fc="white", ec="none", pad=1))
    ax.text(1, .123, f"{ys[0]:.1%}", ha="center", weight="bold")
    ax.set(xlim=(.6,10.7), ylim=(0,.43), xticks=xs, yticks=[0,.1,.2,.3,.4])
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set_xlabel("Sensors selected, averaged over every layout", labelpad=11, fontsize=11)
    right.set_title("Hours when the two rules disagreed", loc="left", fontsize=15, weight="bold", pad=15)
    labels = [r["group"] for r in series]
    n, d = [int(r["hours"]) for r in series], [int(r["different_rules"]) for r in series]
    right.barh(labels, n, color="#e1e9ed", height=.54)
    right.barh(labels, d, color=INK, height=.54)
    for i, (denom, split) in enumerate(zip(n,d)):
        right.text(denom+4, i, f"{split} / {denom}", va="center", size=11, weight="bold")
    right.invert_yaxis()
    right.set(xlim=(0,204), xticks=[])
    right.set_xlabel("Disagreements / complete hours per record, nine sensors", fontsize=10, labelpad=14)
    fig.text(.06, .059, "Only S2–S6 had complete hours. Both rules flag all five records if one qualifying hour suffices.",
             fontsize=11, color=INK, weight="bold")
    fig.text(.06, .022, "Data from Li et al. (2026), aligned strawberry dataset. Observations include pre-cooling. No farmer payments were observed.",
             fontsize=10, color=MUTED)
    fig.savefig(OUT / "comparison.png", dpi=122, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
