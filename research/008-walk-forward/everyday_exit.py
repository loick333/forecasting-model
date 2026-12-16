"""008 amendment 1 (commit b0757fd): Part C, the 1-week formula scored on every origin day; Part D, an exit rule.
Development data only (outcomes end by 2026-11-12). Models are fitted on Monday rows exactly as in Part A.
Outputs: research/008-walk-forward/outputs/everyday_exit_facts.json; data/derived/008/{everyday_h7,positions}.parquet."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.targets import DTS_BUCKETS, DTS_LABELS  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


B = load("build007", "research/007-sales-target/build.py")
Fm = load("features007", "research/007-sales-target/features.py")
W = load("wf008", "research/008-walk-forward/walk_forward.py")
W.NW_LAGS[7] = 6  # amendment 1: daily origins of a 1-week outcome share 6 of 7 days
D7, D8, OUT = Path("data/derived/007"), Path("data/derived/008"), Path("research/008-walk-forward/outputs")
DAY = pd.Timedelta(days=1)
HURDLE, FEE = np.log(1.075), 0.075
COLS = ["R5_R", "P19_R", "miss_R5_R", "miss_P19_R"]
THRESH = {"E-1199": 0.0, "E-1200": np.log(1.01)}


def everyday_targets(s):
    rows = []
    for t in pd.date_range(B.FIRST_ORIGIN, B.LAST_END - 7 * DAY, freq="D"):
        K = s[s["ins"] < t]
        Bk = K[(K["d"] >= t - 7 * DAY) & (K["d"] < t)]
        if Bk.empty:
            continue
        E = s[(s["d"] >= t) & (s["d"] < t + 7 * DAY)]
        y = B.change(Bk, E, ["event_id"], 5).rename("y")
        if len(y):
            rows.append(y.reset_index().assign(day=t))
    return pd.concat(rows, ignore_index=True)


def fit(tr):
    X = W.dummies(tr, COLS)
    return LinearRegression().fit(X.values, tr["yw"].values), list(X.columns)


def predict(mc, d):
    m, cols = mc
    return m.predict(W.dummies(d, COLS).reindex(columns=cols, fill_value=0.0).values)


def holding_return(s, ev, t0, t1):
    se = s[s["event_id"] == ev]
    Bk = se[(se["ins"] < t0) & (se["d"] >= t0 - 7 * DAY) & (se["d"] < t0)]
    E = se[(se["d"] >= t1 - 7 * DAY) & (se["d"] < t1)]
    r = B.change(Bk, E, ["event_id"], 5)
    return float(r.iloc[0]) if len(r) else np.nan


def main() -> None:
    e, s, _ = B.load()
    U = pd.read_parquet(D7 / "show_universe.parquet")
    for c in ("R5", "P19"):
        U[f"{c}_R"] = Fm.neutral_z(U, c)
    for c in ("R5_R", "P19_R"):
        U[f"miss_{c}"] = U[c].isna().astype(float); U[c] = U[c].fillna(0.0)
    U["R1_ar"] = U["R1"].fillna(0.0); U["miss_R1_ar"] = U["R1"].isna().astype(float)

    # Part C rows
    Y = everyday_targets(s)
    Y["local_date"] = pd.to_datetime(Y["event_id"].map(e["local_date"]))
    Y["dts"] = (Y["local_date"] - Y["day"]).dt.days
    Y = Y[Y["dts"] >= 7].copy()
    Y["bucket"] = pd.cut(Y["dts"], DTS_BUCKETS, labels=DTS_LABELS).astype(str)
    Y["unit"] = Y["event_id"].map(e["primary_performer"]).map(B.norm)
    Y = Y.merge(U[["event_id", "day", "R5_R", "P19_R", "miss_R5_R", "miss_P19_R", "R1_ar", "miss_R1_ar"]], on=["event_id", "day"], how="left")
    for c in ("R5_R", "P19_R", "R1_ar"):
        Y[f"miss_{c}"] = Y[f"miss_{c}"].fillna(1.0); Y[c] = Y[c].fillna(0.0)
    Y["day_t"] = Y["day"] + 7 * DAY
    Y["weekday"] = Y["day"].dt.day_name()
    Y["performer_id"] = Y["unit"].astype("category").cat.codes
    Y.to_parquet(D8 / "everyday_h7.parquet")

    Mon = pd.read_parquet(D7 / "features_h7.parquet")
    Mon["R1_ar"] = Mon["R1"].fillna(0.0); Mon["miss_R1_ar"] = Mon["R1"].isna().astype(float)
    chk = Mon.merge(Y, on=["event_id", "day"], suffixes=("", "_e"))
    R = {"check_monday_rows": {"part_a_rows": int(len(Mon)), "matched": int(len(chk)),
                               "y_equal": bool(np.allclose(chk["y"], chk["y_e"], atol=1e-9)),
                               "inputs_equal": bool(all(np.allclose(chk[c], chk[f"{c}_e"], atol=1e-9) for c in ("R5_R", "P19_R")))}}

    # Part C folds: fit on Monday rows (Part A), predict every day of the month and the universe of the month
    preds, upreds, models = [], [], {}
    for M in W.MONTHS:
        nxt = M + pd.offsets.MonthBegin(1)
        tr = Mon[Mon["day_t"] < M].copy()
        te = Y[(Y["day"] >= M) & (Y["day"] < nxt)].copy()
        if len(te) == 0 or len(tr) < 200:
            continue
        lo, hi = tr["y"].quantile([0.01, 0.99])
        tr["yw"] = tr["y"].clip(lo, hi); te["yw"] = te["y"].clip(lo, hi)
        te["p_none"] = 0.0
        te["p_life"] = te["bucket"].map(tr.groupby("bucket")["yw"].mean()).fillna(tr["yw"].mean())
        te["p_ar"], *_ = W.fit_predict_ols(tr, te, ["R1_ar", "miss_R1_ar"], "yw")
        mc = fit(tr); models[M] = mc
        te["p_A2"] = predict(mc, te)
        te["q_none"] = float((tr["y"] > HURDLE).mean())
        te["q_B"] = W.fit_predict_logit(tr, te, COLS, "y")
        te["fold"] = str(M.date())[:7]
        preds.append(te)
        uu = U[(U["day"] >= M) & (U["day"] < nxt)].copy()
        uu["p_A2"] = predict(mc, uu)
        upreds.append(uu[["event_id", "day", "p_A2"]])
    P = pd.concat(preds, ignore_index=True)
    UP = pd.concat(upreds, ignore_index=True).set_index(["event_id", "day"])["p_A2"]
    for m in ("none", "life", "ar", "A2"):
        P[f"se_{m}"] = (P["yw"] - P[f"p_{m}"]) ** 2
    beat = (P["y"] > HURDLE).astype(float)
    for m in ("none", "B"):
        P[f"br_{m}"] = (beat - P[f"q_{m}"]) ** 2
    rng = np.random.default_rng(20261205)
    rows = []
    for i, b in enumerate(("none", "life", "ar")):
        rows.append({"trial": f"E-{1195 + i}", **W.compare(P, "A2", b, "se", 7, rng)})
    rows.append({"trial": "E-1198", **W.compare(P, "B", "none", "br", 7, rng)})
    T = pd.DataFrame(rows)
    T["beats"] = (T["mean_gain"] > 0) & ((T["dm_p"] < 0.05) | (T["boot_win_share"] >= 0.90))
    R["part_c"] = {"rows": int(len(P)), "origins": int(P["day"].nunique()), "shows": int(P["event_id"].nunique()), "artists": int(P["unit"].nunique()),
                   "mse": {m: float(P[f"se_{m}"].mean()) for m in ("none", "life", "ar", "A2")},
                   "tests": T.to_dict(orient="records"),
                   "verdict_A2": "beats all three benchmarks" if T.iloc[:3]["beats"].all() else "does not beat all three"}
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    g = P.assign(gain=P["se_none"] - P["se_A2"], sig=P["p_A2"] > HURDLE).groupby("weekday")
    R["part_c"]["by_weekday"] = {d: {"rows": int(len(x)), "mse_gain_vs_none_x1000": round(1000 * float(x["gain"].mean()), 3),
                                     "share_of_days_A2_better": None, "signals_above_7_5": int(x["sig"].sum())}
                                 for d, x in ((d, g.get_group(d)) for d in order if d in g.groups)}
    for d in R["part_c"]["by_weekday"]:
        x = g.get_group(d).groupby("day")["gain"].mean()
        R["part_c"]["by_weekday"][d]["share_of_days_A2_better"] = round(float((x > 0).mean()), 3)

    # positions, once per show
    pos, nxt_ok = [], {}
    for r in P.sort_values(["day", "event_id"]).itertuples():
        if r.p_A2 > HURDLE and r.day >= nxt_ok.get(r.event_id, pd.Timestamp.min):
            pos.append({"event_id": r.event_id, "unit": r.unit, "t0": r.day, "pred": r.p_A2, "y": r.y, "weekday": r.weekday,
                        "local_date": r.local_date, "fold": r.fold})
            nxt_ok[r.event_id] = r.day + 7 * DAY
    Q = pd.DataFrame(pos)
    Q["net_1w"] = np.expm1(Q["y"]) - FEE
    R["part_c"]["positions"] = {"positions": int(len(Q)), "shows": int(Q["event_id"].nunique()), "artists": int(Q["unit"].nunique()),
                                "share_beating_7_5": round(float((Q["net_1w"] > 0).mean()), 3),
                                "median_net_pct": round(100 * float(Q["net_1w"].median()), 2), "mean_net_pct": round(100 * float(Q["net_1w"].mean()), 2),
                                "by_month": Q.groupby("fold").agg(n=("net_1w", "size"), median_net_pct=("net_1w", lambda x: round(100 * x.median(), 2))).to_dict(orient="index"),
                                "by_weekday": Q.groupby("weekday").agg(n=("net_1w", "size"), median_net_pct=("net_1w", lambda x: round(100 * x.median(), 2))).reindex(order).dropna().to_dict(orient="index"),
                                "monday_positions": int((Q["weekday"] == "Monday").sum())}

    # Part D: exit rule
    def bucket_of(dts):
        return str(pd.cut(pd.Series([dts]), DTS_BUCKETS, labels=DTS_LABELS).astype(str).iat[0])

    def pred_at(ev, c, show):
        if (ev, c) in UP.index:
            return float(UP[(ev, c)])
        M = c.to_period("M").to_timestamp()
        d = pd.DataFrame([{"bucket": bucket_of((show - c).days), "R5_R": 0.0, "P19_R": 0.0, "miss_R5_R": 1.0, "miss_P19_R": 1.0}])
        return float(predict(models[M], d)[0])

    R["part_d"] = {}
    for trial, thr in THRESH.items():
        out = []
        for q in Q.itertuples():
            c, forced, checks = q.t0 + 7 * DAY, None, 0
            while True:
                if c + 7 * DAY > B.LAST_END:
                    forced = "data_end"; break
                if (q.local_date - (c + 7 * DAY)).days < 7:
                    forced = "show"; break
                p = pred_at(q.event_id, c, q.local_date); checks += 1
                if p > thr:
                    c += 7 * DAY
                else:
                    break
            r = q.y if c == q.t0 + 7 * DAY else holding_return(s, q.event_id, q.t0, c)
            out.append({"event_id": q.event_id, "t0": q.t0, "t1": c, "days": (c - q.t0).days, "forced": forced, "y_rule": r,
                        "net_rule": np.expm1(r) - FEE if np.isfinite(r) else np.nan, "net_1w": q.net_1w})
        D = pd.DataFrame(out)
        ok = D[D["net_rule"].notna()].copy()
        ok["diff"] = ok["net_rule"] - ok["net_1w"]
        wk = ok.groupby(ok["t0"].dt.to_period("W"))["diff"]
        ws, wn = wk.sum().values, wk.size().values
        brng = np.random.default_rng(20261205)
        wins = [(ws[i].sum() / wn[i].sum()) > 0 for i in (brng.integers(len(ws), size=len(ws)) for _ in range(2000))]
        R["part_d"][trial] = {"threshold_pct_per_week": round(100 * float(np.expm1(thr)), 2), "positions": int(len(D)),
                              "measured": int(len(ok)), "unmeasured_exit_window": int(D["net_rule"].isna().sum()),
                              "held_longer_than_1w": int((D["days"] > 7).sum()), "mean_days_held": round(float(D["days"].mean()), 1),
                              "forced_show": int((D["forced"] == "show").sum()), "forced_data_end": int((D["forced"] == "data_end").sum()),
                              "rule_mean_net_pct": round(100 * float(ok["net_rule"].mean()), 2), "rule_median_net_pct": round(100 * float(ok["net_rule"].median()), 2),
                              "rule_share_positive": round(float((ok["net_rule"] > 0).mean()), 3),
                              "fixed_1w_mean_net_pct": round(100 * float(ok["net_1w"].mean()), 2), "fixed_1w_median_net_pct": round(100 * float(ok["net_1w"].median()), 2),
                              "fixed_1w_share_positive": round(float((ok["net_1w"] > 0).mean()), 3),
                              "mean_paired_diff_pct": round(100 * float(ok["diff"].mean()), 2), "boot_win_share": round(float(np.mean(wins)), 3),
                              "helps": bool(ok["diff"].mean() > 0 and np.mean(wins) >= 0.90)}
        if trial == "E-1199":
            D.to_parquet(D8 / "positions.parquet")
            R["part_d"][trial]["positions_list"] = D.assign(t0=D["t0"].dt.date.astype(str), t1=D["t1"].dt.date.astype(str),
                                                            net_rule=(100 * D["net_rule"]).round(1), net_1w=(100 * D["net_1w"]).round(1)
                                                            ).drop(columns=["y_rule"]).to_dict(orient="records")
    (OUT / "everyday_exit_facts.json").write_text(json.dumps(R, indent=1, default=str))
    print(json.dumps({k: v for k, v in R.items()}, indent=1, default=str)[:12000])


if __name__ == "__main__":
    main()
