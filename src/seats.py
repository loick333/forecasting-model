"""Seat-quality parsing of completed sales (moved from Stage 2's explore.py, no logic change).

Used by Stage 2 (description) and Stage 3 (tests of S14 and S15).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROW_BUCKETS = [0, 5, 10, 20, 1000]
ROW_LABELS = ["1-5", "6-10", "11-20", "21+"]


def load_sales(raw: Path, events) -> pd.DataFrame:
    """Priced completed sales for the given events, with the Toronto sale day."""
    sa = pd.read_parquet(raw / "ticker_sales.parquet", columns=["event_id", "marketplace", "sold_at", "price", "section", "row", "quantity"])
    sa = sa[sa["event_id"].isin(events) & sa["price"].notna()].copy()
    sa["day"] = sa["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    return sa


def seat_frame(sa: pd.DataFrame) -> pd.DataFrame:
    """Sales in event-days with at least 5 sales, priced relative to the event-day median (rel_day)
    and, where the section-day has at least 3 sales, to the section-day median (rel_section).
    Adds the numeric row (rown), its bucket and a GA flag."""
    sa = sa.copy()
    sa["n_day"] = sa.groupby(["event_id", "day"])["price"].transform("size")
    s3 = sa[sa["n_day"] >= 5].copy()
    s3["rel_day"] = np.log(s3["price"]) - np.log(s3.groupby(["event_id", "day"])["price"].transform("median"))
    s3["n_sec"] = s3.groupby(["event_id", "day", "section"])["price"].transform("size")
    s3["rel_section"] = np.where(s3["n_sec"] >= 3, np.log(s3["price"]) - np.log(s3.groupby(["event_id", "day", "section"])["price"].transform("median")), np.nan)
    s3["rown"] = pd.to_numeric(s3["row"].where(s3["row"].fillna("").str.fullmatch(r"\d{1,3}")), errors="coerce")
    s3["row_bucket"] = pd.cut(s3["rown"], ROW_BUCKETS, labels=ROW_LABELS)
    s3["ga"] = s3["section"].fillna("").str.upper().str.contains(r"\bGA\b|GENERAL", regex=True) | s3["row"].fillna("").str.upper().eq("GA")
    return s3
