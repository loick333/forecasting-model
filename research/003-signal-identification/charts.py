"""Charts for WP-1 v0.4 from explore outputs (no recomputation).

Run from the repo root:  .venv\\Scripts\\python research\\003-signal-identification\\charts.py 2026-11-29
Single-series charts: one hue (#257de0), no legend, recessive grid, text in text inks.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

BLUE, INK, INK2, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True})


def main(date: str) -> None:
    out = Path("research/003-signal-identification/outputs") / date
    fig_dir = Path("papers/WP-1-data/figures")
    fig_dir.mkdir(parents=True, exist_ok=True)

    life = pd.read_csv(out / "lifecycle.csv")
    life = life[life["count"] >= 30]
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(life["dts"], 100 * life["median"], color=BLUE, linewidth=2)
    ax.axhline(0, color=INK2, linewidth=0.8)
    ax.invert_xaxis()
    ax.set_xlabel("Days before the show")
    ax.set_ylabel("Median ask vs 30 days out (%)")
    ax.set_title("Asking prices drift down into the show (exploration set, daily series)", color=INK, loc="left")
    for d in (90, 60, 30, 7, 0):  # how many shows each point rests on
        r = life[life["dts"] == d]
        if len(r):
            ax.annotate(f"n={int(r['count'].iloc[0])}", (d, 100 * r["median"].iloc[0]), textcoords="offset points",
                        xytext=(0, 8), ha="center", color=INK2, fontsize=8)
    fig.tight_layout()
    fig.savefig(fig_dir / "lifecycle.png", dpi=160)

    vol = pd.read_csv(out / "volatility.csv")
    v = vol[vol["origin"] == "series"]
    fig, ax = plt.subplots(figsize=(7, 3.4))
    ax.bar(v["bucket"], 100 * v["sd"], color=BLUE, width=0.6)
    ax.set_xlabel("Days before the show")
    ax.set_ylabel("Spread of daily moves (%, std. dev.)")
    ax.set_title("Daily moves are widest far out and in the last three days", color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(fig_dir / "volatility.png", dpi=160)

    F = json.loads((out / "explore_facts.json").read_text(encoding="utf-8"))
    names = {"S02": "Spotify listener growth", "S03": "Follower growth", "S04_1w": "Wikipedia views, 1 wk",
             "S04_4w": "Wikipedia views, 4 wk", "S05": "Google searches", "S06": "Listings change, last wk",
             "S07": "Listings vs capacity", "S10": "Weekend show", "S13_us": "US (vs Canada)",
             "S18": "Last week's price move", "S19": "Gap cheapest vs median", "S20": "Sales volume",
             "S23": "Competing shows, city-month", "S26": "Time to sell"}
    rows = [(names[k.split("/")[1]], v["mean_ic"], (v.get("t_ratio"), v.get("artist_t_ratio"))) for k, v in F["signals"].items()
            if k.startswith("forecast/") and k.endswith("/h7") and isinstance(v, dict) and k.split("/")[1] in names
            and v.get("mean_ic") is not None and (v.get("weeks") or 0) >= 5]
    rows.sort(key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.barh([r[0] for r in rows], [r[1] for r in rows], color=BLUE, height=0.6)
    hi = max(abs(r[1]) for r in rows)
    ax.set_xlim(-hi * 1.15, hi * 2.1)
    for i, (_, ic, t) in enumerate(rows):  # t-ratios in one column on the right, clear of the bars
        fmt = lambda x: "n/a" if x is None else f"{x:.1f}".replace("-", "−")
        ax.text(hi * 1.25, i, f"t {fmt(t[0])} (artist {fmt(t[1])})", va="center", ha="left", color=INK2, fontsize=8)
    ax.axvline(0, color=INK2, linewidth=0.8)
    ax.set_xlabel("Weekly rank correlation with next week's price change\n(after removing the usual lifecycle path)")
    ax.set_title("Signals vs next week's price move", color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(fig_dir / "signal_ic_1w.png", dpi=160)
    print("charts written to", fig_dir)


if __name__ == "__main__":
    main(sys.argv[1])
