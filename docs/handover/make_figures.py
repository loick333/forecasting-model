"""Figures for HANDOVER_REPORT.md. Reads committed outputs only; writes PNGs next to this file.

Run from the repository root:  python docs/handover/make_figures.py
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).parent
WF = json.loads(Path("research/008-walk-forward/outputs/wf_facts.json").read_text())

INK, MUTED, BAR, GRID = "#1f2328", "#6e7781", "#3b6fb6", "#d0d7de"


def fifths_chart():
    q = WF["h7"]["rank_A2"]["quintile_mean_pct"]
    vals = [q[str(i)] for i in range(1, 6)]
    labels = ["Bottom fifth\n(predicted\nto fall most)", "2", "3", "4", "Top fifth\n(predicted\nto rise most)"]
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=150)
    bars = ax.bar(range(5), vals, width=0.55, color=BAR, edgecolor="white", linewidth=2)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + (0.35 if v >= 0 else -0.35), f"{v:+.1f}%",
                ha="center", va="bottom" if v >= 0 else "top", color=INK, fontsize=10)
    ax.axhline(0, color=INK, linewidth=0.8)
    ax.axhline(7.5, color=MUTED, linewidth=1, linestyle="--")
    ax.text(4.45, 7.5, "break-even after fees (7.5%)", ha="right", va="bottom", color=MUTED, fontsize=9)
    ax.set_xticks(range(5), labels, fontsize=9, color=INK)
    ax.set_ylabel("Average change in sale price, next week", color=INK, fontsize=9)
    ax.set_ylim(min(vals) - 2, 9.5)
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("The 1-week formula on months it never saw (May to Nov 2026):\nshows sorted into fifths by their prediction",
                 fontsize=10.5, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(HERE / "fig_fifths_1w.png")


if __name__ == "__main__":
    fifths_chart()
    print("wrote", HERE / "fig_fifths_1w.png")
