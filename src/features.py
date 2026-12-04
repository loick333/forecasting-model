"""Stage 4 features (research/005-features/PLAN.md, D-047).

Every feature at origin t uses only data dated on or before t (audience data lagged as in src/signals.py).
Cross-sectional transforms (normalize, neutralize) use only the shows observed on the same origin date.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

FORECAST_BASE = ["S19", "S02", "S18", "S20"]
PLAN_DEFAULT_FORECAST = ["S19_R", "S02_R", "S18_r1_R", "S18_r7_R", "S18_r14_R", "S18_lvl_R", "S20_R", "S02xSmall"]
# The plan's combine rule (|Spearman| >= 0.7 on 1-week rows) fired for S18_r14_R and S18_lvl_R (rho 0.842; D-048):
# they are replaced by their equal-weight z-index, built within each origin date.
COMBINED = {"S18_long_idx": ("S18_r14_R", "S18_lvl_R")}
# S20 was rejected at G3 after the look-ahead fix (D-050), so S20_R leaves the default set.
DEFAULT_FORECAST = ["S19_R", "S02_R", "S18_r1_R", "S18_r7_R", "S18_long_idx", "S02xSmall"]
DEFAULT_DRIVER = ["dS06_N", "dS03_N"]


def panel_features(P: pd.DataFrame) -> pd.DataFrame:
    """Price-history features per event-day, same source only: S18_r1, S18_r14, S18_lvl, S19_ma7."""
    p = P[["event_id", "day", "median", "floor", "origin"]].sort_values(["event_id", "origin", "day"]).copy()
    p["lm"] = np.log(p["median"])
    p["gap"] = np.log(p["median"] / p["floor"])
    out = p[["event_id", "day", "origin"]].copy()
    for k, name in ((1, "S18_r1"), (14, "S18_r14")):
        past = p[["event_id", "day", "lm", "origin"]].assign(day=p["day"] + pd.Timedelta(days=k)).rename(columns={"lm": "lm_k", "origin": "o_k"})
        m = p[["event_id", "day", "lm", "origin"]].merge(past, on=["event_id", "day"], how="left")
        out[name] = np.where(m["o_k"].values == m["origin"].values, m["lm"].values - m["lm_k"].values, np.nan)
    roll = p.set_index("day").groupby(["event_id", "origin"])
    lvl_mean = roll["lm"].rolling("28D", min_periods=14).mean().reset_index().rename(columns={"lm": "lm28"})
    gap_mean = roll["gap"].rolling("7D", min_periods=4).mean().reset_index().rename(columns={"gap": "S19_ma7"})
    out = out.merge(lvl_mean, on=["event_id", "origin", "day"], how="left").merge(gap_mean, on=["event_id", "origin", "day"], how="left")
    out = out.merge(p[["event_id", "day", "lm"]], on=["event_id", "day"], how="left")
    out["S18_lvl"] = out["lm"] - out["lm28"]
    return out[["event_id", "day", "S18_r1", "S18_r14", "S18_lvl", "S19_ma7"]].replace([np.inf, -np.inf], np.nan)


def normalize(df: pd.DataFrame, col: str, cell=("bucket", "day"), min_n: int = 10) -> pd.Series:
    """z-score within days-to-show bucket x origin date; cells under min_n fall back to the origin date."""
    g = df.groupby(list(cell))[col]
    n = g.transform("count")
    z = (df[col] - g.transform("mean")) / g.transform("std", ddof=0)
    gd = df.groupby("day")[col]
    zd = (df[col] - gd.transform("mean")) / gd.transform("std", ddof=0)
    return z.where(n >= min_n, zd).replace([np.inf, -np.inf], np.nan)


def neutralize(df: pd.DataFrame, col: str, by=("bucket", "tier")) -> pd.Series:
    """Residual of col from a cross-sectional OLS at each origin date on dummies of `by` (with intercept)."""
    res = pd.Series(np.nan, index=df.index)
    d = df.dropna(subset=[col])
    for _, g in d.groupby("day"):
        X = pd.get_dummies(g[list(by)].astype(str), drop_first=True, dtype=float)
        X.insert(0, "const", 1.0)
        b, *_ = np.linalg.lstsq(X.values, g[col].values, rcond=None)
        res.loc[g.index] = g[col].values - X.values @ b
    return res


def embargo_mask(rows: pd.DataFrame, T) -> pd.Series:
    """Training rows usable at test origin T: the target was realized by T (constitution 4.1)."""
    return rows["day_t"] <= pd.Timestamp(T)


def artist_size(raw: Path, performers) -> pd.Series:
    """Small / medium / large by Spotify listeners (platform tier table, snapshot value; grouping only)."""
    t = pd.read_parquet(raw / "performer_tiers.parquet", columns=["performer_id", "listeners"]).set_index("performer_id")["listeners"]
    lis = pd.Series(pd.unique(performers)).map(t)
    cuts = t.quantile([1 / 3, 2 / 3]).values  # terciles over the whole tier table, not the sample (D-049)
    lab = np.where(lis.isna(), "unknown", np.where(lis <= cuts[0], "small", np.where(lis <= cuts[1], "medium", "large")))
    return pd.Series(lab, index=pd.unique(performers))


def origin_features(raw: Path, P: pd.DataFrame, ev: pd.DataFrame) -> pd.DataFrame:
    """Every forecast feature for every event-day in the panel P (not only rows with a realized target), so that
    the cross-section used by normalize and neutralize at date t is known at t."""
    from src.signals import FOLLOWERS, _daily, _growth, signal_frame  # noqa: F401
    from src.targets import DTS_BUCKETS, DTS_LABELS
    O = signal_frame(raw, P, ev, P[["event_id", "day"]])
    O["bucket"] = pd.cut(O["dts"], DTS_BUCKETS, labels=DTS_LABELS).astype(str)
    O = O[O["dts"] >= 0].copy()
    prev = O[["event_id", "day", "S20"]].assign(day=O["day"] + pd.Timedelta(days=1)).rename(columns={"S20": "S20_prev"})
    O = O.merge(prev, on=["event_id", "day"], how="left")
    aud = _daily(raw, ["spotify_monthly_listeners"])
    O["S02_lag14"] = _growth(aud, O[["event_id", "day", "performer_id"]].reset_index(drop=True), "spotify_monthly_listeners", 14, 28).values
    O = O.merge(panel_features(P), on=["event_id", "day"], how="left")
    O["S18_r7"] = O["S18"]
    O = O.replace([np.inf, -np.inf], np.nan)
    for x in ["S19", "S02", "S02_lag14", "S18_r1", "S18_r7", "S18_r14", "S18_lvl", "S20", "S20_prev", "S19_ma7"]:
        O[f"{x}_N"] = normalize(O, x)
        O[f"{x}_R"] = neutralize(O, x)
    for name, (a, b) in COMBINED.items():
        za = O.groupby("day")[a].transform(lambda s: (s - s.mean()) / s.std(ddof=0))
        zb = O.groupby("day")[b].transform(lambda s: (s - s.mean()) / s.std(ddof=0))
        O[name] = pd.concat([za, zb], axis=1).mean(axis=1, skipna=False)
    O["small_venue"] = (O["tier"] == "small").astype(float)
    O["S02xSmall"] = O["S02_R"] * O["small_venue"]
    size = artist_size(raw, O["performer_id"])
    O["size_small_medium"] = O["performer_id"].map(size).isin(["small", "medium"]).astype(float)
    O["S02xSizeSM"] = O["S02_R"] * O["size_small_medium"]
    return O


FEATURE_COLS = ["S18_long_idx", "S19_ma7", "S02_lag14", "S20_prev", "S18_r1", "S18_r7", "S18_r14", "S18_lvl", "small_venue", "S02xSmall", "size_small_medium", "S02xSizeSM"] +     [f"{x}_{k}" for x in ["S19", "S02", "S02_lag14", "S18_r1", "S18_r7", "S18_r14", "S18_lvl", "S20", "S20_prev", "S19_ma7"] for k in ("N", "R")]


def feature_frame(M: pd.DataFrame, O: pd.DataFrame) -> pd.DataFrame:
    """Join the origin features O onto the Stage 3 analysis frame M, and add the driver features (normalized
    within horizon x bucket x origin date; drivers use the target window by design)."""
    F = M.merge(O[["event_id", "day", *[c for c in FEATURE_COLS if c not in M.columns]]], on=["event_id", "day"], how="left")
    for x in ("dS06", "dS03"):
        F[f"{x}_N"] = pd.concat([normalize(g, x) for _, g in F.groupby("h")]).reindex(F.index)
    return F
