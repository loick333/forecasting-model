"""Event facts and same-source price changes. Shared by every stage.

    ev = event_frame(raw)                      # one row per event: local date, tier, country, sample, add-on flag
    T  = targets(panel, horizons=(1, 7, 14))   # one row per (event, origin day, h): y = log(P[t+h] / P[t])

Rules (D-027, D-029, D-030): origin and target come from the SAME source; h = 1 needs
the exact next day; h >= 7 accepts a target within +-1 day, nearest first.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ADDON = r"package|hotel|\bvip\b|parking|upgrade|suite|reservation|day pass|\d[- ]day ticket|\d[- ]day pass|add-on|addon"
DTS_BUCKETS = [-1, 3, 7, 14, 30, 60, 90, 180, 10_000]
DTS_LABELS = ["0-3", "4-7", "8-14", "15-30", "31-60", "61-90", "91-180", "181+"]


def tier(cap) -> str:
    if pd.isna(cap):
        return "unknown"
    return "small" if cap < 5000 else ("medium" if cap <= 20000 else "large")


def event_frame(raw: Path, split_csv: Path = Path("research/002-data-pull/sample_split.csv")) -> pd.DataFrame:
    ev = pd.read_parquet(raw / "events.parquet", columns=["id", "name", "performer_id", "venue_id", "event_date", "timezone"])
    ve = pd.read_parquet(raw / "venues.parquet", columns=["id", "city", "metro_area", "country", "capacity"])
    ev = ev.merge(ve.rename(columns={"id": "venue_id"}), on="venue_id", how="left").rename(columns={"id": "event_id"})
    ev = ev.dropna(subset=["event_date"])
    ev["local_dt"] = [d.tz_convert(z).tz_localize(None) for d, z in zip(ev["event_date"], ev["timezone"])]
    ev["local_date"] = ev["local_dt"].dt.normalize()
    ev["tier"] = ev["capacity"].map(tier)
    ev["weekend"] = ev["local_dt"].dt.dayofweek.isin([4, 5])  # Friday, Saturday
    ev["addon"] = ev["name"].fillna("").str.lower().str.contains(ADDON, regex=True)
    split = pd.read_csv(split_csv)
    ev["sample"] = ev["performer_id"].map(split.set_index("unit_id")["sample"])
    return ev


def targets(panel: pd.DataFrame, horizons=(1, 7, 14)) -> pd.DataFrame:
    """Same-source log changes of the median (and listings) from each origin day to t + h."""
    base = panel[["event_id", "day", "median", "floor", "listings", "origin", "mode"]]
    tgt = panel[["event_id", "day", "median", "floor", "listings", "origin"]].rename(
        columns={"day": "day_t", "median": "median_t", "floor": "floor_t", "listings": "listings_t", "origin": "origin_t"})
    out = []
    for h in horizons:
        found = None
        for k in ((0,) if h == 1 else (0, -1, 1)):  # nearest first
            m = base.assign(day_t=base["day"] + pd.Timedelta(days=h + k)).merge(tgt, on=["event_id", "day_t"], how="inner")
            m = m[m["origin_t"] == m["origin"]]  # same source only
            if found is not None:
                m = m.merge(found[["event_id", "day"]], on=["event_id", "day"], how="left", indicator=True)
                m = m[m["_merge"] == "left_only"].drop(columns="_merge")
            found = m if found is None else pd.concat([found, m], ignore_index=True)
        found = found.assign(h=h, y=np.log(found["median_t"] / found["median"]),
                             y_floor=np.log(found["floor_t"] / found["floor"]),
                             dlistings=np.log(found["listings_t"] / found["listings"]))
        out.append(found)
    T = pd.concat(out, ignore_index=True)
    return T.replace([np.inf, -np.inf], np.nan).dropna(subset=["y"])
