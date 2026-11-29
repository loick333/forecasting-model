"""The daily Vivid Seats price panel: one row per (event, day). Shared by every stage.

Two tables carry Vivid prices (WP-1 v0.2, section 4.1):
  - ticker_series_daily (source 'vs'): the end-of-day series. It holds the backfill
    and the pre-show archive, but after 2026-11-17 it only covers a few hundred
    events a day;
  - ticker_snapshots (vs_* columns): one or more reads a day for about 1,400
    events from 2026-11-17.
Rule (D-027): for each (event, day), keep the series row if one exists, else the
last snapshot read of that day (Toronto date). `origin` records which.
Collection mode: 'backfill' if day < LIVE_FROM, else 'live'.
"""
from pathlib import Path

import pandas as pd

LIVE_FROM = pd.Timestamp("2026-11-18")  # first full day of live collection after the 2026-11-17 backfill
PRICE_COLS = ["floor", "median", "p25", "p75", "floor_aip", "median_aip", "p25_aip", "p75_aip", "listings", "tickets"]


def vivid_daily(raw_dir: Path) -> pd.DataFrame:
    s = pd.read_parquet(raw_dir / "ticker_series_daily.parquet")
    s = s[s["source"] == "vs"].copy()
    s["day"] = pd.to_datetime(s["day"])
    s = s[["event_id", "ticker_event_id", "day", "currency", "fetched_at", *PRICE_COLS]].assign(origin="series")

    n = pd.read_parquet(raw_dir / "ticker_snapshots.parquet")
    n = n.dropna(subset=["vs_median"]).copy()
    n["day"] = n["fetched_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    n = n.rename(columns={f"vs_{c}": c for c in PRICE_COLS})
    n = (n.sort_values("fetched_at").groupby(["event_id", "day"], as_index=False).last()
         [["event_id", "ticker_event_id", "day", "currency", "fetched_at", *PRICE_COLS]].assign(origin="snapshot"))

    keys = pd.MultiIndex.from_frame(s[["event_id", "day"]])
    n = n[~pd.MultiIndex.from_frame(n[["event_id", "day"]]).isin(keys)]
    p = pd.concat([s, n], ignore_index=True).sort_values(["event_id", "day"]).reset_index(drop=True)
    p["mode"] = (p["day"] >= LIVE_FROM).map({True: "live", False: "backfill"})
    return p
