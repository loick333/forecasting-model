"""007 Part E: how the earlier on-sale batches of the Eagles and P!NK went, by seating level (descriptive only).

Data: DataIQ sales up to 2026-11-29 (src/dataiq.py removes later rows). The three artists are a forward test (D-054):
nothing here is used to estimate a model, and their rows never enter X2 or K2.

Method (a "same seat, base week" index, like a repeat-sales house index):
- On-sale day of a show = the day with the most tickets sold in the 28 days after its first DataIQ sale (the general
  on-sale rush). Sales before it are mostly speculative listings: resellers selling tickets they do not hold yet.
- A batch is a group of shows of one artist whose on-sale days fall within 7 days of each other.
- A cell is show x section x marketplace (the same seats, priced on the same marketplace's fee basis).
- Week w = (day - on-sale day) // 7, so week -1 holds the speculative sales before the rush. Base = week 0.
- For each cell with a sale in week 0: log(price in week w) minus log(mean price in week 0), ticket-weighted.
- The level index for week w = exp(ticket-weighted mean of those differences) - 1, shown when it rests on at least 20 tickets.
Outputs: outputs/three_artists_sections.json, three_artists_sections.png, three_artists_sections.csv."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import dataiq  # noqa: E402

OUT = Path("research/007-sales-target/outputs"); OUT.mkdir(parents=True, exist_ok=True)
core = json.loads((dataiq.PULL / "core_events.json").read_text())
LEVELS = ["100s", "200s", "300s", "400s", "Floor/GA"]


def level(zone: str) -> str:
    z = str(zone).upper().replace(" ", "")
    if z in ("100S", "200S", "300S", "400S"):
        return z[:3] + "s"
    if z in ("FLOOR", "GA", "UDGA", "PCGA", "UNDERDOGS", "UNDERDOG", "PARTYCRASHERS", "PIT", "GENERALADMISSION"):
        return "Floor/GA"
    return "other"


s = dataiq.sales()
s = s[s["event_id"].isin(core) & (s["price_per_ticket"] > 0)].copy()
s["artist"] = s["event_id"].map(lambda k: core[k]["primary_performer"]).replace({"Pink": "P!NK"})
s["show_date"] = s["event_id"].map(lambda k: core[k]["date"][:10])
s["lvl"] = s["zone"].map(level)
s["day"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
first = s.groupby("event_id")["day"].min()
daily = s.groupby(["event_id", "day"])["total_qty"].sum().reset_index()
daily = daily[daily["day"] < daily["event_id"].map(first) + pd.Timedelta(days=28)]
onsale = daily.loc[daily.groupby("event_id")["total_qty"].idxmax()].set_index("event_id")["day"]
s["week"] = ((s["day"] - s["event_id"].map(onsale)).dt.days // 7).astype(int)
s["lp"] = np.log(s["price_per_ticket"])

# batches: shows of the same artist whose first sale is within 3 days of each other
b = onsale.rename("first").to_frame().assign(artist=lambda q: q.index.map(lambda k: core[k]["primary_performer"]).str.replace("Pink", "P!NK"))
b = b.sort_values(["artist", "first"])
b["batch_no"] = b.groupby("artist")["first"].transform(lambda x: (x.diff().dt.days.fillna(99) > 7).cumsum())
b["batch"] = b["artist"] + " | on-sale rush " + b.groupby(["artist", "batch_no"])["first"].transform("min").dt.strftime("%d %b %Y")
s["batch"] = s["event_id"].map(b["batch"])
s = s[s["artist"].isin(["The Eagles", "P!NK"])]

cell = ["event_id", "section", "exchange"]
s = s[s["week"] >= -1]  # older speculative sales are too few to index
base = s[s["week"] == 0].groupby(cell).apply(lambda g: np.average(g["lp"], weights=g["total_qty"]), include_groups=False).rename("lp0")
d = s.merge(base.reset_index(), on=cell, how="inner")
d["rel"] = d["lp"] - d["lp0"]
rows = []
for (bt, lv, w), g in d.groupby(["batch", "lvl", "week"]):
    rows.append({"batch": bt, "level": lv, "week": w, "tickets": int(g["total_qty"].sum()),
                 "index_pct": round(100 * (np.exp(np.average(g["rel"], weights=g["total_qty"])) - 1), 1)})
for (bt, w), g in d.groupby(["batch", "week"]):
    rows.append({"batch": bt, "level": "all", "week": w, "tickets": int(g["total_qty"].sum()),
                 "index_pct": round(100 * (np.exp(np.average(g["rel"], weights=g["total_qty"])) - 1), 1)})
R = pd.DataFrame(rows)
R = R[R["tickets"] >= 20].sort_values(["batch", "level", "week"])
R.to_csv(OUT / "three_artists_sections.csv", index=False)

# tickets sold per week by level (all sales, not only matched cells), and median sale price by level
vol = s.groupby(["batch", "lvl", "week"])["total_qty"].sum().rename("tickets").reset_index()
F = {"batches": {}, "method": __doc__.split("Method")[1].split("Outputs")[0].strip()}
for bt, g in s.groupby("batch"):
    shows = sorted(g["show_date"].unique())
    lv = g.groupby("lvl").agg(tickets=("total_qty", "sum"), median_price=("price_per_ticket", "median"))
    first_week = g[g["week"] == 0].groupby("lvl")["total_qty"].sum()
    F["batches"][bt] = {"shows": shows, "first_sale": str(g["event_id"].map(first).min().date()), "weeks_observed_after_rush": int(g["week"].max()) + 1, "tickets": int(g["total_qty"].sum()),
                        "share_of_tickets_sold_in_week_0": round(float(g.loc[g["week"] == 0, "total_qty"].sum() / g["total_qty"].sum()), 3),
                        "share_sold_before_rush": round(float(g.loc[g["week"] < 0, "total_qty"].sum() / g["total_qty"].sum()), 3),
                        "by_level": {k: {"tickets": int(v["tickets"]), "median_price": round(float(v["median_price"]), 0),
                                         "share_sold_in_week_0": round(float(first_week.get(k, 0) / v["tickets"]), 3)} for k, v in lv.iterrows()},
                        "index_pct_by_week": {lvl: dict(zip(q["week"].astype(int), q["index_pct"])) for lvl, q in R[R["batch"] == bt].groupby("level")}}
(OUT / "three_artists_sections.json").write_text(json.dumps(F, indent=1, default=str))

# figure: one panel per batch, price index by level vs weeks since on-sale
bts = sorted(F["batches"], key=lambda k: (k.split(" |")[0], pd.Timestamp(k.split("on-sale rush ")[1])))
COL = {"100s": "#2a6fb0", "200s": "#d9822b", "300s": "#3a9e6f", "400s": "#8e5bb5", "Floor/GA": "#c4455a", "all": "#333333"}
fig, axes = plt.subplots(1, len(bts), figsize=(4.2 * len(bts), 4.2), sharey=True)
for ax, bt in zip(np.atleast_1d(axes), bts):
    q = R[R["batch"] == bt]
    for lv in LEVELS + ["all"]:
        z = q[q["level"] == lv]
        if len(z) >= 2:
            ax.plot(z["week"], z["index_pct"], color=COL[lv], lw=2.6 if lv == "all" else 1.6, marker="o", ms=3, label=lv)
    ax.axhline(0, color="#999", lw=0.8)
    ax.set_title(bt.replace(" | ", "\n"), fontsize=9, loc="left")
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); ax.axvline(0, color="#bbb", lw=0.8, ls=":"); ax.set_xlabel("weeks since the on-sale rush")
    ax.spines[["top", "right"]].set_visible(False); ax.grid(alpha=0.25)
np.atleast_1d(axes)[0].set_ylabel("sale price vs week 0, same seats (%)")
np.atleast_1d(axes)[0].legend(frameon=False, fontsize=8)
fig.suptitle("Eagles and P!NK at the Sphere: how sale prices moved after each batch went on sale (DataIQ sales to 29 Nov 2026)", fontsize=10, x=0.01, ha="left")
fig.tight_layout(); fig.savefig(OUT / "three_artists_sections.png", dpi=130)
print(json.dumps({k: {kk: v[kk] for kk in ("shows", "first_sale", "weeks_observed_after_rush", "tickets", "share_sold_before_rush", "share_of_tickets_sold_in_week_0")} | {"all": v["index_pct_by_week"].get("all")} for k, v in F["batches"].items()}, indent=1, default=str))
