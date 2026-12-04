"""Figures for the consolidated report that don't exist in the stage folders.

Run from the repo root:  .venv\\Scripts\\python scripts\\report_figures.py
Writes papers/report/figures/stage3_effects_1w.png from research/004-hypothesis-tests/outputs/2026-11-29/test_table.csv.
"""
from pathlib import Path

import matplotlib
import pandas as pd
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path("papers/report/figures")
NAME = {"S02": "Spotify listener growth", "S03": "Follower growth index", "S04_1w": "Wikipedia views, 1-week growth",
        "S04_4w": "Wikipedia views, 4-week growth", "S05": "Google Trends change", "S06": "Listing change, past week",
        "S07": "Listings / venue capacity", "S18": "Last week's price move", "S19": "Cheapest-to-median gap",
        "S20": "Completed-sales volume", "S23": "Other shows, same city and month", "dS02": "Spotify change, same week (driver)",
        "dS03": "Follower change, same week (driver)", "dS04": "Wikipedia change, same week (driver)",
        "dS06": "Listing change, same week (driver)"}
PASS = {"S19", "S02", "S18", "dS06", "dS03"}


def main() -> None:
    R = pd.read_csv("research/004-hypothesis-tests/outputs/2026-11-29/test_table.csv")
    d = R[(R["family"] == "prespecified") & (R["variant"] == "headline") & (R["h"] == 7) & R["signal"].isin(NAME)].copy()
    d["half"] = [stats.t.ppf(0.975, df) * 100 * se for df, se in zip(d["df"], d["se"])]
    d = d.sort_values("effect_points")
    fig, ax = plt.subplots(figsize=(9.5, 6.4))
    y = range(len(d))
    for yi, r in zip(y, d.itertuples()):
        col = "#2a6db0" if r.signal in PASS else "#9aa3ad"
        ax.plot([r.effect_points - r.half, r.effect_points + r.half], [yi, yi], color=col, lw=2, solid_capstyle="round")
        ax.plot(r.effect_points, yi, "o", color=col, ms=6, markeredgecolor="white", markeredgewidth=1.2)
    ax.axvline(0, color="#555", lw=0.8)
    for x in (-0.25, 0.25):
        ax.axvline(x, color="#555", lw=0.6, ls=":")
    ax.set_yticks(list(y))
    ax.set_yticklabels([NAME[s] + (" (passed G3)" if s in PASS else " (dropped at G3)" if s == "dS02" else "") for s in d["signal"]], fontsize=8.5)
    ax.set_xlabel("Effect on the 1-week change in the median ask (points per standard deviation, 95% interval)", fontsize=9)
    fig.suptitle("Stage 3: one-week effect of each pre-registered signal (X+K, 244 artists)", fontsize=10, x=0.01, ha="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", color="#eee")
    fig.text(0.01, 0.01, "Dotted lines: the 0.25-point materiality bar. Blue: passed G3 (at some horizon). Dummy signals (S09, S10, S13) not shown.",
             fontsize=7.5, color="#444")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "stage3_effects_1w.png", dpi=160)
    print("written", len(d), "signals")


if __name__ == "__main__":
    main()
