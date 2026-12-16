"""Frozen show-level models (008 Part B: fitted once on all development rows, never refitted on later data).
fit() writes models/frozen_v1.json; predict() returns the prediction and its exact split into contributions."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

MODEL_PATH = Path("models/frozen_v1.json")
MODEL_VERSION = "frozen-v1 (A2 and B, 1 day and 1 week; development rows to 2026-11-29)"
FEATS = {"1d": ["P19_R"], "1w": ["R5_R", "P19_R"]}
STATUS = {"1d": "marginal (beats benchmarks by rule, SPA p 0.24); informational", "1w": "walk-forward passed (SPA p 0.005); holdout pending"}
HURDLE = math.log(1.075)


def _X(d: pd.DataFrame, cols: list) -> pd.DataFrame:
    X = pd.get_dummies(d["bucket"].astype(str), prefix="b", dtype=float)
    for c in cols:
        X[c] = d[c].astype(float)
    return X


def fit(D7: Path = Path("data/derived/007")) -> dict:
    out = {"version": MODEL_VERSION, "hurdle": HURDLE, "horizons": {}}
    for hz, h in (("1d", 1), ("1w", 7)):
        d = pd.read_parquet(D7 / f"features_h{h}.parquet")
        cols = FEATS[hz] + [f"miss_{c}" for c in FEATS[hz]]
        lo, hi = d["y"].quantile([0.01, 0.99])
        X = _X(d, cols)
        ols = LinearRegression().fit(X.values, d["y"].clip(lo, hi).values)
        lg = LogisticRegression(C=1e6, max_iter=2000).fit(X.values, (d["y"] > HURDLE).astype(int).values)
        out["horizons"][hz] = {"rows": int(len(d)), "origins": int(d["day"].nunique()), "last_origin": str(d["day"].max().date()),
                               "winsor": [float(lo), float(hi)], "columns": list(X.columns), "status": STATUS[hz],
                               "ols": {"intercept": float(ols.intercept_), "coef": dict(zip(X.columns, map(float, ols.coef_)))},
                               "logit": {"intercept": float(lg.intercept_[0]), "coef": dict(zip(X.columns, map(float, lg.coef_[0])))}}
    MODEL_PATH.parent.mkdir(exist_ok=True)
    MODEL_PATH.write_text(json.dumps(out, indent=1))
    return out


def load() -> dict:
    return json.loads(MODEL_PATH.read_text())


def predict(m: dict, hz: str, d: pd.DataFrame) -> pd.DataFrame:
    """d: bucket, the features and their miss_ flags. Returns pred (log change), p_beat and contrib_* columns."""
    H = m["horizons"][hz]
    o, lg = H["ols"], H["logit"]
    out = pd.DataFrame(index=d.index)
    known = d["bucket"].astype(str).map(lambda b: f"b_{b}" in o["coef"])
    out["contrib_lifecycle"] = o["intercept"] + d["bucket"].astype(str).map(lambda b: o["coef"].get(f"b_{b}", np.nan))
    z = lg["intercept"] + d["bucket"].astype(str).map(lambda b: lg["coef"].get(f"b_{b}", np.nan))
    for c in FEATS[hz]:
        out[f"contrib_{c.split('_')[0]}"] = o["coef"][c] * d[c] + o["coef"][f"miss_{c}"] * d[f"miss_{c}"]
        z = z + lg["coef"][c] * d[c] + lg["coef"][f"miss_{c}"] * d[f"miss_{c}"]
    out["pred"] = out.filter(like="contrib_").sum(axis=1).where(known)
    out["p_beat"] = (1 / (1 + np.exp(-z))).where(known)
    return out


if __name__ == "__main__":
    print(json.dumps(fit(), indent=1))
