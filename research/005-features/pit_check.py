"""G4 point-in-time (truncation) test for every Stage 4 feature (research/005-features/PLAN.md, check 1).

For each cutoff D, rebuild the features on raw tables truncated at D (Toronto date) and compare, for every origin
t <= D, with the full-data features. Forecast features must match exactly (NaN equals NaN, tolerance 1e-9).
Driver features are compared on rows whose target window ended by D - 1 (the +-1 day target rule).
Static tables (events, venues, performer tiers) are as of the snapshot: a documented exception.

Run from the repo root (about 5 to 8 minutes):
    .venv\\Scripts\\python -W ignore research\\005-features\\pit_check.py 2026-11-29
Writes outputs/<date>/pit_check.json. Truncated copies go to data/tmp/ (never committed).
"""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.features import FEATURE_COLS, feature_frame, origin_features  # noqa: E402

spec = importlib.util.spec_from_file_location("ht", ROOT / "research/004-hypothesis-tests/hypothesis_tests.py")
ht = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ht)

CUTOFFS = ["2026-10-15", "2026-11-10", "2026-11-20"]
TIME_COL = {"ticker_series_daily.parquet": "day", "ticker_snapshots.parquet": "fetched_at", "signals.parquet": "ts", "ticker_sales.parquet": "sold_at"}
STATIC = ["events.parquet", "venues.parquet", "performer_tiers.parquet"]
BASE = ["S19", "S02", "S18", "S20"]


def toronto_day(s: pd.Series) -> pd.Series:
    if isinstance(s.dtype, pd.DatetimeTZDtype):
        return s.dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    return pd.to_datetime(s).dt.normalize()  # plain dates (the daily series' observation day)


def truncate(raw: Path, dest: Path, cutoff: str) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    for f, col in TIME_COL.items():
        d = pd.read_parquet(raw / f)
        d[d[col].pipe(toronto_day) <= pd.Timestamp(cutoff)].to_parquet(dest / f)
    for f in STATIC:
        shutil.copy2(raw / f, dest / f)


def build_all(raw: Path):
    M, ev, keep, P = ht.build(raw)
    O = origin_features(raw, P[P["event_id"].isin(keep)].copy(), ev)
    return O, feature_frame(M, O)


def compare(a: pd.DataFrame, b: pd.DataFrame, keys: list[str], cols: list[str]) -> dict:
    m = a[keys + cols].merge(b[keys + cols], on=keys, how="left", suffixes=("_full", "_cut"), indicator=True)
    res = {"rows": len(m), "missing_in_truncated": int((m["_merge"] != "both").sum()), "mismatches": {}}
    for c in cols:
        x, y = m[f"{c}_full"].astype(float), m[f"{c}_cut"].astype(float)
        bad = ~((x.isna() & y.isna()) | (np.abs(x - y) <= 1e-9))
        if bad.any():
            res["mismatches"][c] = int(bad.sum())
    res["pass"] = res["missing_in_truncated"] == 0 and not res["mismatches"]
    return res


def main(date: str) -> None:
    raw = Path("data/raw") / date
    out = Path(__file__).parent / "outputs" / date
    O_full, F_full = build_all(raw)
    forecast_cols = BASE + [c for c in FEATURE_COLS if c in O_full.columns]
    result = {"snapshot": date, "cutoffs": {}}
    for D in CUTOFFS:
        tmp = Path("data/tmp") / f"pit_{date}_{D}"
        truncate(raw, tmp, D)
        O_cut, F_cut = build_all(tmp)
        cut = pd.Timestamp(D)
        fc = compare(O_full[O_full["day"] <= cut], O_cut, ["event_id", "day"], forecast_cols)
        a = F_full[(F_full["day_t"] <= cut - pd.Timedelta(days=1))]
        dc = compare(a, F_cut, ["event_id", "day", "h"], ["dS06_N", "dS03_N", "dS06", "dS03"])
        result["cutoffs"][D] = {"forecast_features": fc, "driver_features": dc}
        shutil.rmtree(tmp)
        print(D, "forecast pass:", fc["pass"], fc["mismatches"], "| driver pass:", dc["pass"], dc["mismatches"])
    result["pass"] = all(v["forecast_features"]["pass"] and v["driver_features"]["pass"] for v in result["cutoffs"].values())
    (out / "pit_check.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("ALL PASS" if result["pass"] else "FAIL")


if __name__ == "__main__":
    main(sys.argv[1])
