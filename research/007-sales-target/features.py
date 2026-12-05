"""007 Stage 4: features from the signals that passed Stage 3, as PLAN.md amendment 2 specifies, with the G4 checks.

Departures, written before any model result (logged as D-058):
- Neutralizing uses the **universe** of shows with the signal on each date (every show with a knowable sale in the past
  week), not only rows that later had a target: which shows have a target depends on future sales.
- Standardizing uses the expanding standard deviation over dates up to t (point in time), not the whole sample.
- Z3 is already a difference from comparables and needs every section's comparables to neutralize; it enters raw (log units).
Outputs: data/derived/007/{show_universe,features_h1,features_h7,section_features_h7,...}.parquet;
research/007-sales-target/outputs/features_facts.json."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.features import embargo_mask  # noqa: E402
from src.targets import DTS_BUCKETS, DTS_LABELS  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


B = load("build007", "research/007-sales-target/build.py")
V = load("features005", "research/005-features/features.py")
DER, OUT = Path("data/derived/007"), Path("research/007-sales-target/outputs")
DAY = pd.Timedelta(days=1)
FIRST, LAST = pd.Timestamp("2025-10-06"), pd.Timestamp("2026-11-11")
SIGS = ["R1", "R2", "R3", "R4", "R5", "R6", "P18", "P19"]


def universe(s, H, e, dates) -> pd.DataFrame:
    out = []
    for t in dates:
        S = B.show_signals(s[s["ins"] < t], H, t)
        if len(S):
            out.append(S.assign(day=t).reset_index())
    U = pd.concat(out, ignore_index=True)
    U["dts"] = (pd.to_datetime(U["event_id"].map(e["local_date"])) - U["day"]).dt.days
    U["bucket"] = pd.cut(U["dts"], DTS_BUCKETS, labels=DTS_LABELS).astype(str)
    return U[U["dts"] >= 0]


def neutral_z(U: pd.DataFrame, col: str) -> pd.Series:
    """Residual on days-to-show buckets within the date (at least 10 shows), else minus the expanding bucket mean;
    then divided by the expanding standard deviation of the residual (dates up to t). Point in time."""
    d = U[["day", "bucket", col]].dropna().copy()
    n_day = d.groupby("day")[col].transform("size")
    within = d[col] - d.groupby(["day", "bucket"])[col].transform("mean")
    # expanding bucket mean over dates up to and including t
    g = d.groupby(["bucket", "day"])[col].agg(["sum", "size"]).groupby(level=0).cumsum()
    exp_mean = (g["sum"] / g["size"]).rename("m")
    em = d.join(exp_mean, on=["bucket", "day"])["m"]
    res = pd.Series(np.where(n_day >= 10, within, d[col] - em), index=d.index)
    q = pd.DataFrame({"day": d["day"], "r": res}).groupby("day")["r"].agg(n="size", s="sum", ss=lambda x: (x ** 2).sum()).cumsum()
    sd = np.sqrt(q["ss"] / q["n"] - (q["s"] / q["n"]) ** 2)
    z = res / d["day"].map(sd)
    return z.reindex(U.index)


def features(U: pd.DataFrame, cols) -> pd.DataFrame:
    F = U[["event_id", "day"]].copy()
    for c in cols:
        F[f"{c}_R"] = neutral_z(U, c)
    return F


def main() -> None:
    e, s, H = B.load()
    dates = pd.date_range(FIRST, LAST, freq="D")
    U = universe(s, H, e, dates)
    U.to_parquet(DER / "show_universe.parquet")
    pass7 = json.loads((OUT / "stage3_facts.json").read_text())["passes"]
    pass1 = json.loads((OUT / "stage3_facts_h1.json").read_text())["passes"]
    use = {1: [p for p in pass1 if p in SIGS], 7: [p for p in pass7 if p in SIGS]}
    cols = sorted(set(use[1]) | set(use[7]))
    Fu = features(U, cols)
    R = {"inputs": {"h1": pass1, "h7": pass7}, "universe_rows": int(len(U)), "universe_shows": int(U["event_id"].nunique())}

    # G4 check 1: truncation test at two cutoffs
    R["truncation"] = {}
    for D in (pd.Timestamp("2026-10-15"), pd.Timestamp("2026-11-10")):
        sD, HD = s[s["ins"] < D], H[H.index.get_level_values("date") < D]
        dD = [t for t in dates if t <= D]
        UD = universe(sD, HD, e, dD)
        FD = features(UD, cols)
        a = U[U["day"] <= D].set_index(["event_id", "day"])[SIGS].sort_index()
        b = UD.set_index(["event_id", "day"])[SIGS].sort_index()
        fa = Fu[Fu["day"] <= D].set_index(["event_id", "day"]).sort_index()
        fb = FD.set_index(["event_id", "day"]).sort_index()
        same_rows = a.index.equals(b.index)
        sig_ok = same_rows and bool(np.allclose(a.values, b.values, atol=1e-9, equal_nan=True))
        feat_ok = fa.index.equals(fb.index) and bool(np.allclose(fa.values, fb.values, atol=1e-9, equal_nan=True))
        R["truncation"][str(D.date())] = {"origins": len(dD), "rows": int(len(a)), "same_rows": bool(same_rows),
                                          "signals_equal": sig_ok, "features_equal": feat_ok}

    # attach features to the target frames
    M = pd.read_parquet(DER / "show_frame.parquet")
    Z = pd.read_parquet(DER / "section_frame.parquet")
    for h in (1, 7):
        X = M[M["h"] == h].merge(Fu, on=["event_id", "day"], how="left")
        X["day_t"] = X["day"] + pd.to_timedelta(X["h"], unit="D")
        fc = [f"{c}_R" for c in use[h]]
        for c in fc:
            X[f"miss_{c}"] = X[c].isna().astype(float)
            X[c] = X[c].fillna(0.0)
        X.to_parquet(DER / f"features_h{h}.parquet")
        R[f"h{h}"] = {"features": fc, "rows": int(len(X)), "missing_share": {c: round(float(X[f"miss_{c}"].mean()), 3) for c in fc},
                      "vif": V.vif(X, fc + [f"miss_{c}" for c in fc if X[f"miss_{c}"].std() > 0], controls=("bucket",)) if fc else None}
    Zs = Z[Z["h"] == 7].copy()
    Zs["day_t"] = Zs["day"] + pd.to_timedelta(Zs["h"], unit="D")
    Zs["miss_Z3"] = Zs["Z3"].isna().astype(float)
    Zs["Z3_raw"] = Zs["Z3"].fillna(0.0)
    Zs.to_parquet(DER / "section_features_h7.parquet")
    R["section_h7"] = {"feature": "Z3_raw (log units)", "rows": int(len(Zs)), "missing_share": round(float(Zs["miss_Z3"].mean()), 3)}

    # G4 check 2: embargo helper on these rows (no training row whose target is realized after T)
    T = pd.Timestamp("2026-09-30")
    X7 = pd.read_parquet(DER / "features_h7.parquet")
    R["embargo"] = {"T": str(T.date()), "rows_allowed": int(embargo_mask(X7, T).sum()),
                    "max_day_t_allowed": str(X7.loc[embargo_mask(X7, T), "day_t"].max().date())}
    R["catalogue"] = {f"{c}_R": {"signal": c, "stage3": f"passed at {'1 day' if c in pass1 else ''}{' and ' if c in pass1 and c in pass7 else ''}{'1 week' if c in pass7 else ''}",
                                 "form": "residual on days-to-show buckets within date (universe), expanding z-score"} for c in cols}
    R["catalogue"]["Z3_raw"] = {"signal": "Z3", "stage3": "passed at 1 week (provisional)", "form": "raw, log units"}
    R["g4"] = {"truncation": all(v["signals_equal"] and v["features_equal"] for v in R["truncation"].values()),
               "embargo": R["embargo"]["max_day_t_allowed"] <= str(T.date()),
               "vif_max": max([max(R[f"h{h}"]["vif"]["vif"].values()) for h in (1, 7) if R[f"h{h}"]["vif"]] or [0])}
    (OUT / "features_facts.json").write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps(R, indent=1, default=str))


if __name__ == "__main__":
    main()
