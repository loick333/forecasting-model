"""007 Part E rule 3: the X2 base rate for a new on-sale (used for Ella Langley's forward prediction). X2 only; data to 2026-11-29.

Shows: X2 shows whose first DataIQ sale is on or after 2025-10-01 (not cut off by the start of the data) and whose
on-sale rush (the day with the most tickets in the 28 days after the first sale) has at least 20 tickets.
Index: same cells (show x section x marketplace) as in three_artists_sections.py: ticket-weighted log price in week w
minus the cell's week-0 mean, per show; a show-week counts when it rests on at least 5 matched sales.
Week w is counted only when the whole week ends by 2026-11-12 (sales reported late). Secondary, labelled: tour
on-sales (the artist has at least 10 shows whose rush days fall within 7 days of each other), as Ella's tour is.
Output: outputs/onsale_baserate.json."""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import dataiq  # noqa: E402

OUT = Path("research/007-sales-target/outputs")
SPLIT = Path("research/007-sales-target/sample_split_v2.csv")
LAST_END = pd.Timestamp("2026-11-12")
CELL = ["event_id", "section", "exchange"]


def norm(x) -> str:
    return re.sub(r"[^a-z0-9]", "", str(x).lower().replace("&", "and"))


e = dataiq.events().set_index("id")
split = pd.read_csv(SPLIT).set_index("unit")["sample"]
s = dataiq.sales()
s = s[s["price_per_ticket"] > 0].copy()
s["unit"] = s["event_id"].map(e["primary_performer"]).map(norm)
s = s[s["unit"].map(split) == "X"]
s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
s["lp"] = np.log(s["price_per_ticket"])
first = s.groupby("event_id")["d"].min()
s = s[s["event_id"].map(first) >= pd.Timestamp("2025-10-01")]
daily = s.groupby(["event_id", "d"])["total_qty"].sum().reset_index()
daily = daily[daily["d"] < daily["event_id"].map(first) + pd.Timedelta(days=28)]
top = daily.loc[daily.groupby("event_id")["total_qty"].idxmax()].set_index("event_id")
rush = top.loc[top["total_qty"] >= 20, "d"]
s = s[s["event_id"].isin(rush.index)]
s["week"] = ((s["d"] - s["event_id"].map(rush)).dt.days // 7).astype(int)
s = s[(s["week"] >= 0) & (s["event_id"].map(rush) + pd.to_timedelta(7 * (s["week"] + 1), unit="D") <= LAST_END + pd.Timedelta(days=1))]
base = s[s["week"] == 0].groupby(CELL).apply(lambda g: np.average(g["lp"], weights=g["total_qty"]), include_groups=False).rename("lp0")
d = s[s["week"] > 0].merge(base.reset_index(), on=CELL, how="inner")
d["rel"] = d["lp"] - d["lp0"]
per = d.groupby(["event_id", "week"]).apply(lambda g: pd.Series({"idx": np.average(g["rel"], weights=g["total_qty"]), "n": len(g)}), include_groups=False).reset_index()
per = per[per["n"] >= 5]
r = rush.rename("rush").to_frame()
r["unit"] = r.index.map(lambda k: norm(e.loc[k, "primary_performer"]))
r = r.sort_values(["unit", "rush"])
r["grp"] = r.groupby("unit")["rush"].transform(lambda x: (x.diff().dt.days.fillna(99) > 7).cumsum())
r["batch_size"] = r.groupby(["unit", "grp"])["rush"].transform("size")
per["tour"] = per["event_id"].map(r["batch_size"]) >= 10
F = {"rule": __doc__.split("Shows:")[1].split("Output:")[0].strip(), "shows_with_rush": int(len(rush)), "artists": int(r["unit"].nunique())}
for lab, q in (("all", per), ("tour_on_sales", per[per["tour"]])):
    F[lab] = {f"week{w}": {"shows": int(len(g)), "artists": int(g["event_id"].map(r["unit"]).nunique()),
                           "median_pct": round(100 * float(np.expm1(g["idx"].median())), 1),
                           "quartiles_pct": [round(100 * float(np.expm1(g["idx"].quantile(x))), 1) for x in (0.25, 0.75)],
                           "share_up": round(float((g["idx"] > 0).mean()), 3)}
              for w, g in q.groupby("week") if w in (1, 2, 4, 8)}
(OUT / "onsale_baserate.json").write_text(json.dumps(F, indent=1))
print(json.dumps(F, indent=1))
