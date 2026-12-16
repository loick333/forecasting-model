"""Live data for the daily scoring job (D-067): every DataIQ pull folder combined, with no cutoff.
For scoring, the paper book and outcomes only: nothing here feeds an estimate (frozen-v1 is never refitted).
Point in time is kept by the callers: scoring uses sales inserted before the run date and the history row of the
day before, so live data can't leak into a past date's inputs."""
from pathlib import Path

import pandas as pd

from src import dataiq

RAW = Path("data/raw")


def pulls() -> list:
    fixed = [RAW / "dataiq-2026-12-05", RAW / "dataiq-2026-12-05-sections"]
    daily = sorted((RAW / "dataiq-daily").glob("*")) if (RAW / "dataiq-daily").exists() else []
    return [p for p in fixed + daily if (p / "calls.jsonl").exists()]


_orig = {"sales": dataiq.sales, "history": dataiq.history}


def sales(pull=None, cutoff=None) -> pd.DataFrame:
    return pd.concat([_orig["sales"](pull=p, cutoff=None) for p in pulls()]).drop_duplicates("id", keep="last")


def history(pull=None, cutoff=None) -> pd.DataFrame:
    h = pd.concat([_orig["history"](pull=p, cutoff=None) for p in pulls()])
    return h.drop_duplicates(["event_id", "date"], keep="last")


def activate() -> None:
    """Point src.dataiq's loaders at the combined live data (used by scripts.score_daily --live)."""
    dataiq.sales, dataiq.history = sales, history
