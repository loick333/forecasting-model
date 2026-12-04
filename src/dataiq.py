"""Load the DataIQ pull (data/raw/dataiq-2026-12-05) into tables.

The holdout rule (D-054) is applied here, at load: by default every row dated after CUTOFF is removed before any caller
sees it. History rows are dated by `date`; sales by the time DataIQ inserted them (`inserted_at`), so a sale only counts
once it could have been known. Pass cutoff=None only for descriptive counts that never feed an estimate.
"""
import gzip
import json
from pathlib import Path

import pandas as pd

PULL = Path("data/raw/dataiq-2026-12-05")
CUTOFF = pd.Timestamp("2026-11-29")


def _items(kind: str, pull: Path = PULL) -> list:
    tags = {"events": ("_cat_", "_artist_"), "hist": ("_hist",), "sales": ("_sales",)}[kind]
    out = []
    for f in sorted((pull / "pages").glob("*.json.gz")):
        if any(t in f.name for t in tags):
            out += json.load(gzip.open(f)).get("items", [])
    return out


def events(pull: Path = PULL) -> pd.DataFrame:
    e = pd.DataFrame(_items("events", pull)).drop_duplicates("id")
    e = e[~e["name"].str.contains("parking", case=False, na=False)]
    e["local_date"] = pd.to_datetime(e["date"].str[:10])
    return e.reset_index(drop=True)


def history(pull: Path = PULL, cutoff=CUTOFF) -> pd.DataFrame:
    h = pd.DataFrame(_items("hist", pull))
    if h.empty:
        return h
    h["date"] = pd.to_datetime(h["date"])
    h = h.drop_duplicates(["event_id", "date"], keep="last")
    if cutoff is not None:
        h = h[h["date"] <= cutoff]
    return h.sort_values(["event_id", "date"]).reset_index(drop=True)


def sales(pull: Path = PULL, cutoff=CUTOFF) -> pd.DataFrame:
    s = pd.DataFrame(_items("sales", pull))
    if s.empty:
        return s
    s = s.drop_duplicates("id")
    s["sold_at"] = pd.to_datetime(s["invoice_datetime_utc"], utc=True)
    s["inserted_at"] = pd.to_datetime(s["inserted_at"], utc=True)
    s["price_per_ticket"] = s["total_sales"] / s["total_qty"]
    if cutoff is not None:
        end = (cutoff + pd.Timedelta(days=1)).tz_localize("America/Toronto")
        s = s[s["inserted_at"] < end]
    return s.reset_index(drop=True)
