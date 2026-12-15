"""Draw the five figures and write the two tables of "The GenAI Spike".

Run from the repository root: python code/make_figures.py
Writes PNG and PDF figures and CSV tables to output/.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import genai_spike as gs  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "output"

BLUE, ORANGE, RED, GREEN, GREY = "#003DA5", "#E87722", "#C0392B", "#2E8B57", "#94A3B8"
MILESTONES = [
    (2022 + 10.5 / 12, "ChatGPT\n(Nov 2022)", RED, 0.97),
    (2023 + 2.5 / 12, "GPT-4\n(Mar 2023)", ORANGE, 0.70),
    (2024 + 2 / 12, "Claude 3 / GPT-4o\n(early 2024)", GREEN, 0.97),
]
YEARS = list(range(2021, 2027))
PARTIAL = 2026

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.35,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
    }
)


def _milestones(ax, labels=True):
    for x, label, colour, height in MILESTONES:
        ax.axvline(x, color=colour, linestyle="--", linewidth=1.2, alpha=0.75)
        if labels:
            ax.text(x + 0.06, height, label, transform=ax.get_xaxis_transform(),
                    color=colour, fontsize=8.5, va="top")


def _year_axis(ax, years):
    ax.set_xticks(years)
    ax.set_xticklabels([f"{y}*" if y == PARTIAL else str(y) for y in years])
    ax.set_xlim(years[0] - 0.4, years[-1] + 0.9)
    ax.set_xlabel("Deadline Year")


def _line(ax, x, y, colour, marker, style="-", label=None, partial=True, **kwargs):
    """Plot a yearly series with filled markers and an open marker for the
    partial year."""
    x, y = list(x), list(y)
    ax.plot(x, y, color=colour, linestyle=style, linewidth=2.5, marker=marker, markersize=7,
            label=label, zorder=3, **kwargs)
    if partial and PARTIAL in x:
        i = x.index(PARTIAL)
        ax.plot(x[i], y[i], marker, color=colour, markerfacecolor="white",
                markeredgewidth=2, markersize=7, linestyle="none", zorder=5)


def _sample_sizes(ax, years, sizes, y=0.02):
    for year, n in zip(years, sizes):
        ax.text(year, y, f"n={n}", transform=ax.get_xaxis_transform(),
                ha="center", fontsize=7.5, color=GREY, style="italic")


def _save(fig, name):
    for suffix in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{suffix}")
    plt.close(fig)


def fig1(topics):
    table = gs.competition_by_year(topics).loc[YEARS]
    pct = gs.percentiles_by_year(topics).loc[YEARS]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.fill_between(YEARS, table["mean_ci_low"], table["mean_ci_high"], color=BLUE, alpha=0.18,
                    label="95% CI (mean)")
    ax.fill_between(YEARS, pct["p25"], pct["p75"], color=GREY, alpha=0.12, label="IQR (P25–P75)")
    _line(ax, YEARS, table["mean"], BLUE, "o", label="Mean")
    _line(ax, YEARS, table["median"], ORANGE, "s", style="--", label="Median")
    _milestones(ax)
    _sample_sizes(ax, YEARS, table["topics"])
    _year_axis(ax, YEARS)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Proposals per Topic")
    ax.set_title("Fig. 1 — Rising Competition in Horizon Europe (2021–2026)", fontweight="bold")
    ax.text(PARTIAL + 0.12, table.loc[PARTIAL, "mean"], "*partial data\n(Jan–Mar 2026)",
            color=GREY, fontsize=8.5, va="center")
    ax.legend(loc="upper left")
    _save(fig, "fig1_competition_over_time")


def fig2(topics):
    pct = gs.percentiles_by_year(topics).loc[YEARS]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.fill_between(YEARS, pct["p50"], pct["p75"], color=BLUE, alpha=0.10)
    ax.fill_between(YEARS, pct["p75"], pct["p90"], color=RED, alpha=0.10)
    _line(ax, YEARS, pct["p50"], BLUE, "o", label="P50 (median)")
    _line(ax, YEARS, pct["p75"], ORANGE, "s", style="--", label="P75")
    _line(ax, YEARS, pct["p90"], RED, "^", label="P90")
    start, end = pct.loc[2021, "p90"], pct.loc[2025, "p90"]
    ax.annotate(f"P90: {start:.1f} → {end:.1f}\n(+{(end / start - 1) * 100:.0f}%, 2021–2025)",
                xy=(2025, end), xytext=(2025.2, end * 0.7), color=RED, fontsize=9,
                arrowprops={"arrowstyle": "->", "color": RED, "connectionstyle": "arc3,rad=0.3"},
                bbox={"boxstyle": "round", "fc": "white", "ec": RED})
    _milestones(ax)
    _sample_sizes(ax, YEARS, pct["topics"])
    _year_axis(ax, YEARS)
    ax.set_ylim(bottom=0)
    ax.set_ylabel("Proposals per Topic")
    ax.set_title("Fig. 2 — Distribution Widening: P50, P75, and P90 Proposals per Topic "
                 "(2021–2026)", fontweight="bold")
    ax.legend(loc="upper left")
    _save(fig, "fig2_percentile_distribution")


def fig3(topics):
    table = gs.by_action_type(topics)
    years = list(range(2021, 2026))
    fig, axes = plt.subplots(1, 3, figsize=(10, 5.5))
    for ax, (kind, colour) in zip(axes, [("RIA", BLUE), ("IA", ORANGE), ("CSA", GREEN)]):
        rows = table.xs(kind, level="action_type").loc[years]
        ax.fill_between(years, rows["p25"], rows["p75"], color=colour, alpha=0.13)
        _line(ax, years, rows["mean"], colour, "o", partial=False)
        _line(ax, years, rows["median"], colour, "s", style="--", partial=False, alpha=0.75)
        _milestones(ax, labels=False)
        ax.set_xticks(years)
        ax.set_xticklabels([str(y)[2:] for y in years])
        ax.set_xlabel("Deadline Year")
        ax.set_title(kind, color=colour, fontweight="bold")
    axes[0].set_ylabel("Proposals per Topic")
    handles = [plt.Line2D([], [], color="grey", marker="o", label="Mean"),
               plt.Line2D([], [], color="grey", marker="s", linestyle="--", label="Median")]
    fig.legend(handles=handles, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.04))
    fig.suptitle("Fig. 3 — Consistent Upward Trend Across Action Types (2021–2025)",
                 fontweight="bold")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    _save(fig, "fig3_ria_ia_csa_breakdown")


def fig4(topics):
    s = gs.success_by_year(topics).loc[YEARS]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.axhspan(10, 15, color=GREY, alpha=0.12)
    ax.text(2020.7, 12.5, "EC-stated\ntypical range\n(10–15%)", color=GREY, fontsize=8.5,
            va="center")
    _line(ax, YEARS, s["mean_success"], BLUE, "o", label="Avg success rate (topic level)")
    _line(ax, YEARS, s["median_success"], BLUE, "s", style="--", alpha=0.65,
          label="Median success rate")
    ax.set_ylim(0, 55)
    ax.set_ylabel("Success Rate (%)", color=BLUE)
    right = ax.twinx()
    right.spines["right"].set_visible(True)
    right.grid(False)
    _line(right, YEARS, s["mean_oversubscription"], RED, "^", label="Mean oversubscription (×)")
    _line(right, YEARS, s["median_oversubscription"], RED, "v", style="--", alpha=0.65,
          label="Median oversubscription (×)")
    right.set_ylim(0, 16)
    right.set_ylabel("Oversubscription (×)", color=RED)
    _milestones(ax)
    _year_axis(ax, YEARS)
    lines = ax.get_legend_handles_labels()
    more = right.get_legend_handles_labels()
    ax.legend(lines[0] + more[0], lines[1] + more[1], loc="upper center",
              bbox_to_anchor=(0.5, -0.17), ncol=2)
    ax.set_title("Fig. 4 — Success Rate Declining as Oversubscription Rises (2021–2026)",
                 fontweight="bold")
    _save(fig, "fig4_success_oversubscription")


def fig5():
    medians = gs.h2020_medians(gs.load_calls("h2020"))
    years = medians.index.tolist()
    slope = gs.trend_slope(medians)
    intercept = medians["median"].mean() - slope * np.mean(years)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(years, medians["median"], "s-", color=ORANGE, linewidth=2.5, markersize=9,
            label="Median")
    ax.plot(years, [intercept + slope * y for y in years], color=GREY, alpha=0.7,
            label=f"Trend (slope ≈ {slope:+.1f}/yr)")
    for year, row in medians.iterrows():
        ax.text(year, row["median"] + 1.4, f"n={int(row['calls'])}", ha="center", fontsize=7.5,
                color=GREY, style="italic")
    ax.set_xticks(years)
    ax.set_xlim(years[0] - 0.5, years[-1] + 0.8)
    ax.set_ylim(0, 40)
    ax.set_xlabel("Deadline Year")
    ax.set_ylabel("Eligible Proposals per Call")
    ax.set_title("Fig. 5 — H2020: Stable Per-Call\nSubmission Volume (2016–2020)",
                 fontweight="bold", fontsize=10)
    ax.legend(loc="upper left", fontsize=8.5)
    _save(fig, "fig5_h2020_flat")


def tables(topics):
    gs.competition_by_year(topics)[["topics", "proposals", "mean", "median"]].round(1).to_csv(OUT / "table1_annual_distribution.csv")
    top = gs.most_competitive(topics, 20)
    top.index = top.index + 1
    top["proposals_submitted"] = top["proposals_submitted"].astype(int)
    top[["topic_id", "title", "action_type", "deadline_date", "proposals_submitted", "era"]] \
        .to_csv(OUT / "table2_most_competitive_topics.csv", index_label="rank")


def main():
    OUT.mkdir(exist_ok=True)
    topics = gs.load_topics()
    fig1(topics)
    fig2(topics)
    fig3(topics)
    fig4(topics)
    fig5()
    tables(topics)


if __name__ == "__main__":
    main()
