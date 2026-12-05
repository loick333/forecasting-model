"""006 Part E: what we knew about the Eagles, P!NK and Ella Langley on 2026-11-29 (descriptive only; data up to the cutoff).
This is the starting point of the forward test (D-054); nothing here is estimated. Outputs: outputs/three_artists.json, three_artists.png."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import dataiq  # noqa: E402
from src.panel import vivid_daily  # noqa: E402

RAW = Path("data/raw/2026-11-29")
OUT = Path("research/006-data-v2/outputs")
core = json.loads((dataiq.PULL / "core_events.json").read_text())
perf = {k: ("The Eagles" if v["primary_performer"] == "The Eagles" else ("P!NK" if v["primary_performer"] == "Pink" else v["primary_performer"])) for k, v in core.items()}
h = dataiq.history(); h = h[h["event_id"].isin(core)]
s = dataiq.sales(); s = s[s["event_id"].isin(core)]
link = pd.read_parquet("data/derived/dataiq-2026-12-05/link.parquet")
F = {}
for a in ("The Eagles", "P!NK", "Ella Langley"):
    ids = [k for k, v in perf.items() if v == a]
    ha, sa = h[h["event_id"].isin(ids)], s[s["event_id"].isin(ids)]
    our = link[link["dq_id"].isin(ids)]["event_id"]
    F[a] = {"dataiq_shows": len(ids), "show_dates": [min(core[i]["date"][:10] for i in ids), max(core[i]["date"][:10] for i in ids)],
            "countries": pd.Series([core[i]["country"] for i in ids]).value_counts().to_dict(),
            "shows_with_history_by_cutoff": int(ha["event_id"].nunique()),
            "history_first_day": str(ha["date"].min().date()) if len(ha) else None,
            "sales_known_by_cutoff": int(len(sa)), "tickets_known_by_cutoff": int(sa["total_qty"].sum()) if len(sa) else 0,
            "median_price_per_ticket_by_cutoff": round(float(sa["price_per_ticket"].median()), 2) if len(sa) else None,
            "sales_by_marketplace": sa["exchange"].value_counts().head(6).to_dict(),
            "linked_to_our_shows": int(our.nunique())}
P = vivid_daily(RAW); P = P[P["event_id"].isin(set(link.loc[link["dq_id"].isin(core), "event_id"]))]
F["vivid_panel_rows_by_cutoff"] = int(len(P))
(OUT / "three_artists.json").write_text(json.dumps(F, indent=1, default=str))

fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
for a, c in (("The Eagles", "#2a6fb0"), ("P!NK", "#d9822b")):
    ids = [k for k, v in perf.items() if v == a]
    g = h[h["event_id"].isin(ids)].groupby("date")["sg_get_in"].median()
    ax[0].plot(g.index, g.values, color=c, label=a)
    w = s[s["event_id"].isin(ids)].groupby(s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.to_period("W").dt.start_time)["total_qty"].sum()
    ax[1].plot(w.index, w.values, color=c, marker="o", label=a)
ax[0].set_title("SeatGeek cheapest ask, median across the artist's shows listed that day (to 29 Nov)", fontsize=10, loc="left"); ax[0].set_ylabel("$"); ax[0].legend(frameon=False)
ax[1].set_title("Tickets sold per week, all marketplaces in DataIQ (to 29 Nov)", fontsize=10, loc="left"); ax[1].set_ylabel("tickets"); ax[1].legend(frameon=False)
import matplotlib.dates as mdates
for a_ in ax:
    a_.xaxis.set_major_locator(mdates.MonthLocator()); a_.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    a_.spines[["top", "right"]].set_visible(False); a_.grid(alpha=0.25)
fig.tight_layout(); fig.savefig(OUT / "three_artists.png", dpi=130)
print(json.dumps(F, indent=1, default=str))
