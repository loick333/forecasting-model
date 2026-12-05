"""008 Stage 6 Part A: walk-forward on the development window, exactly as PLAN.md specifies (commit 4fe464d).
Outputs: research/008-walk-forward/outputs/{wf_scores.csv, wf_facts.json}; data/derived/008/predictions_h{1,7}.parquet."""
import importlib.util
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression, LogisticRegression

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
D7, D8 = Path("data/derived/007"), Path("data/derived/008"); D8.mkdir(parents=True, exist_ok=True)
OUT = Path("research/008-walk-forward/outputs"); OUT.mkdir(parents=True, exist_ok=True)
HURDLE = np.log(1.075)
SIGS = ["R1", "R2", "R3", "R4", "R5", "R6", "P18", "P19"]
MONTHS = pd.date_range("2026-05-01", "2026-11-01", freq="MS")
FEATS = {1: ["P19_R"], 7: ["R5_R", "P19_R"]}
HGB = dict(learning_rate=0.05, max_iter=300, max_leaf_nodes=15, min_samples_leaf=50, l2_regularization=1.0, early_stopping=False, random_state=20261205)
NW_LAGS = {1: 5, 7: 1}
SPA_BLOCK = {1: 5, 7: 2}
TRIAL0 = 1169


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def dummies(d, cols):
    X = pd.get_dummies(d["bucket"].astype(str), prefix="b", dtype=float)
    for c in cols:
        X[c] = d[c].astype(float)
    return X


def fit_predict_ols(tr, te, cols, ycol):
    Xtr, Xte = dummies(tr, cols), dummies(te, cols)
    Xte = Xte.reindex(columns=Xtr.columns, fill_value=0.0)
    m = LinearRegression().fit(Xtr.values, tr[ycol].values)
    return m.predict(Xte.values), m, list(Xtr.columns)


def fit_predict_logit(tr, te, cols, ycol):
    Xtr, Xte = dummies(tr, cols), dummies(te, cols)
    Xte = Xte.reindex(columns=Xtr.columns, fill_value=0.0)
    yb = (tr[ycol] > HURDLE).astype(int).values
    if yb.min() == yb.max():
        return np.full(len(te), yb.mean())
    m = LogisticRegression(C=1e6, max_iter=2000).fit(Xtr.values, yb)
    return m.predict_proba(Xte.values)[:, 1]


def nw_t(x: np.ndarray, lags: int) -> tuple:
    x = x - 0.0
    n = len(x)
    if n < 5:
        return np.nan, np.nan
    m = x.mean(); e = x - m
    v = (e @ e) / n
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        v += 2 * w * (e[L:] @ e[:-L]) / n
    t = m / np.sqrt(v / n) if v > 0 else np.nan
    return float(t), float(2 * stats.t.sf(abs(t), n - 1)) if np.isfinite(t) else np.nan


def stationary_idx(T, block, rng):
    idx = np.empty(T, dtype=int); idx[0] = rng.integers(T)
    for i in range(1, T):
        idx[i] = rng.integers(T) if rng.random() < 1 / block else (idx[i - 1] + 1) % T
    return idx


def spa(dmat: np.ndarray, block: int, B=2000, seed=20261205) -> float:
    """Hansen (2005) SPA_c p-value. dmat: T x K of (benchmark loss - model loss), per origin period."""
    T, K = dmat.shape
    rng = np.random.default_rng(seed)
    dbar = dmat.mean(0)
    boots = np.empty((B, K))
    for b in range(B):
        boots[b] = dmat[stationary_idx(T, block, rng)].mean(0)
    omega = np.sqrt(T) * boots.std(0, ddof=1)
    omega[omega == 0] = np.nan
    tstat = max(0.0, np.nanmax(np.sqrt(T) * dbar / omega))
    g = np.where(np.sqrt(T) * dbar / omega >= -np.sqrt(2 * np.log(np.log(T))), dbar, 0.0)
    Z = np.sqrt(T) * (boots - g) / omega
    Tstar = np.maximum(0.0, np.nanmax(Z, axis=1))
    return float((Tstar >= tstat).mean())


def per_period(df, col, h):
    key = df["day"].dt.to_period("W") if h == 1 else df["day"]
    return df.groupby(key)[col].mean()


def compare(P, model, bench, lossname, h, rng):
    d = P.assign(diff=P[f"{lossname}_{bench}"] - P[f"{lossname}_{model}"])
    s = d.groupby("day")["diff"].mean()
    t, p = nw_t(s.values, NW_LAGS[h])
    wk = d.groupby(d["day"].dt.to_period("W"))
    ws = wk["diff"].sum().values; wn = wk.size().values
    wins = []
    for _ in range(2000):
        i = rng.integers(len(ws), size=len(ws))
        wins.append(ws[i].sum() / wn[i].sum() > 0)
    return {"model": model, "benchmark": bench, "loss": lossname, "mean_gain": float(d["diff"].mean()),
            "dm_t": t, "dm_p": p, "boot_win_share": float(np.mean(wins)), "periods": int(len(s))}


def run_show(h, U, F):
    d = pd.read_parquet(D7 / f"features_h{h}.parquet")
    d = d.merge(F, on=["event_id", "day"], how="left")
    d["dts_num"] = d["dts"].astype(float)
    ml_cols = ["dts_num"] + [f"{s}_ML" for s in SIGS]
    d["R1_ar"] = d["R1"].fillna(0.0); d["miss_R1_ar"] = d["R1"].isna().astype(float)
    cols = FEATS[h] + [f"miss_{c}" for c in FEATS[h]]
    preds, imps = [], []
    for M in MONTHS:
        te = d[(d["day"] >= M) & (d["day"] < M + pd.offsets.MonthBegin(1))].copy()
        tr = d[d["day_t"] < M].copy()
        if len(te) == 0 or len(tr) < 200:
            continue
        lo, hi = tr["y"].quantile([0.01, 0.99])
        tr["yw"] = tr["y"].clip(lo, hi); te["yw"] = te["y"].clip(lo, hi)
        te["p_none"] = 0.0
        te["p_life"] = te["bucket"].map(tr.groupby("bucket")["yw"].mean()).fillna(tr["yw"].mean())
        te["p_ar"], *_ = fit_predict_ols(tr, te, ["R1_ar", "miss_R1_ar"], "yw")
        te["p_A2"], *_ = fit_predict_ols(tr, te, cols, "yw")
        ml = HistGradientBoostingRegressor(**HGB).fit(tr[ml_cols].values, tr["yw"].values)
        te["p_ML"] = ml.predict(te[ml_cols].values)
        base = float((tr["y"] > HURDLE).mean())
        te["q_none"] = base
        te["q_B"] = fit_predict_logit(tr, te, cols, "y")
        yb = (tr["y"] > HURDLE).astype(int).values
        te["q_MLB"] = HistGradientBoostingClassifier(**HGB).fit(tr[ml_cols].values, yb).predict_proba(te[ml_cols].values)[:, 1] if yb.min() != yb.max() else base
        pi = permutation_importance(ml, te[ml_cols].values, te["yw"].values, n_repeats=5, random_state=0, scoring="neg_mean_squared_error")
        imps.append(pd.Series(pi.importances_mean, index=ml_cols) * len(te))
        te["fold"] = str(M.date())[:7]
        preds.append(te)
    P = pd.concat(preds, ignore_index=True)
    for m in ("none", "life", "ar", "A2", "ML"):
        P[f"se_{m}"] = (P["yw"] - P[f"p_{m}"]) ** 2
        P[f"ae_{m}"] = (P["yw"] - P[f"p_{m}"]).abs()
    beat = (P["y"] > HURDLE).astype(float)
    for m in ("none", "B", "MLB"):
        P[f"br_{m}"] = (beat - P[f"q_{m}"]) ** 2
    P.to_parquet(D8 / f"predictions_h{h}.parquet")
    imp = (sum(imps) / len(P)).sort_values(ascending=False)
    return P, imp


def summary(P, h, models=("none", "life", "ar", "A2", "ML")):
    S = {"rows": int(len(P)), "origins": int(P["day"].nunique()), "artists": int(P["performer_id"].nunique()),
         "folds": P["fold"].value_counts().sort_index().to_dict(),
         "mse": {m: float(P[f"se_{m}"].mean()) for m in models}, "mae": {m: float(P[f"ae_{m}"].mean()) for m in models},
         "mse_by_fold": P.groupby("fold")[[f"se_{m}" for m in models]].mean().round(6).to_dict(orient="index"),
         "brier": {m: float(P[f"br_{m}"].mean()) for m in ("none", "B", "MLB")}}
    for m in ("A2", "ML", "ar"):
        ic = {t: spearmanr(g[f"p_{m}"], g["y"]).statistic for t, g in P.groupby("day") if len(g) >= 30 and g[f"p_{m}"].nunique() > 1}
        s = pd.Series(ic, dtype=float)
        if h == 1 and len(s):
            s = s.groupby(s.index.to_period("W")).mean()
        q = pd.qcut(P[f"p_{m}"].rank(method="first"), 5, labels=False)
        qm = P.groupby(q)["y"].mean()
        trig = P[P[f"p_{m}"] > HURDLE]
        gross = np.expm1(P["y"])
        S[f"rank_{m}"] = {"mean_ic": round(float(s.mean()), 4) if len(s) else None, "periods": int(len(s)),
                          "share_positive": round(float((s > 0).mean()), 3) if len(s) else None,
                          "quintile_mean_pct": {int(k) + 1: round(100 * float(np.expm1(v)), 2) for k, v in qm.items()},
                          "trades_above_7_5": int(len(trig)), "trades_share_beating": round(float((trig["y"] > HURDLE).mean()), 3) if len(trig) else None,
                          "trades_median_net_pct": round(100 * float((gross[trig.index] - 0.075).median()), 2) if len(trig) else None,
                          "top_fifth_share_beating": round(float((P.loc[q == 4, "y"] > HURDLE).mean()), 3),
                          "top_fifth_median_net_pct": round(100 * float((gross[q == 4] - 0.075).median()), 2)}
    for m in ("B", "MLB"):
        sel = P[P[f"q_{m}"] > 0.5]
        S[f"prob_{m}"] = {"trades_p_above_half": int(len(sel)), "share_beating": round(float((sel["y"] > HURDLE).mean()), 3) if len(sel) else None,
                          "median_net_pct": round(100 * float((np.expm1(sel["y"]) - 0.075).median()), 2) if len(sel) else None}
    return S


def run_sections(h):
    Z = pd.read_parquet(D7 / "section_frame.parquet")
    Z = Z[Z["h"] == h].copy()
    Z["day_t"] = Z["day"] + pd.to_timedelta(Z["h"], unit="D")
    Z = Z[Z.groupby(["event_id_show", "day"])["event_id"].transform("size") >= 2].copy()
    Z["miss_Z3"] = Z["Z3"].isna().astype(float); Z["Z3"] = Z["Z3"].fillna(0.0)
    preds = []
    for M in MONTHS:
        te = Z[(Z["day"] >= M) & (Z["day"] < M + pd.offsets.MonthBegin(1))].copy()
        tr = Z[Z["day_t"] < M].copy()
        if len(te) == 0 or len(tr) < 200:
            continue
        lo, hi = tr["y_rel"].quantile([0.01, 0.99])
        tr["yw"] = tr["y_rel"].clip(lo, hi); te["yw"] = te["y_rel"].clip(lo, hi)
        te["p_zero"] = 0.0
        te["p_S"], *_ = fit_predict_ols(tr, te, ["Z3", "miss_Z3"], "yw")
        te["fold"] = str(M.date())[:7]
        preds.append(te)
    P = pd.concat(preds, ignore_index=True)
    for m in ("zero", "S"):
        P[f"se_{m}"] = (P["yw"] - P[f"p_{m}"]) ** 2
    return P


def main() -> None:
    Fm = load("features007", "research/007-sales-target/features.py")
    U = pd.read_parquet(D7 / "show_universe.parquet")
    F = U[["event_id", "day"]].copy()
    for s in SIGS:
        F[f"{s}_ML"] = Fm.neutral_z(U, s)
    rng = np.random.default_rng(20261205)
    R, rows, trial = {}, [], TRIAL0
    for h in (1, 7):
        P, imp = run_show(h, U, F)
        R[f"h{h}"] = summary(P, h)
        R[f"h{h}"]["ml_permutation_importance"] = imp.round(6).to_dict()
        for m in ("A2", "ML", "ar", "life"):
            for b in ("none", "life", "ar"):
                if m == b or (m in ("ar", "life") and b != "none"):
                    continue
                rows.append({"trial": f"E-{trial}", "h": h, **compare(P, m, b, "se", h, rng)}); trial += 1
        rows.append({"trial": f"E-{trial}", "h": h, **compare(P, "ML", "A2", "se", h, rng)}); trial += 1
        for m in ("B", "MLB"):
            rows.append({"trial": f"E-{trial}", "h": h, **compare(P, m, "none", "br", h, rng)}); trial += 1
        rows.append({"trial": f"E-{trial}", "h": h, **compare(P, "MLB", "B", "br", h, rng)}); trial += 1
        dm = pd.DataFrame({m: per_period(P.assign(d=P["se_none"] - P[f"se_{m}"]), "d", 7) for m in ("life", "ar", "A2", "ML")}).dropna()
        R[f"h{h}"]["spa_p_vs_no_change"] = spa(dm.values, SPA_BLOCK[h])
        R[f"h{h}"]["spa_models"] = ["life", "ar", "A2", "ML"]
        Zp = run_sections(h)
        c = compare(Zp, "S", "zero", "se", h, rng)
        rows.append({"trial": f"E-{trial}", "h": h, **c}); trial += 1
        R[f"section_h{h}"] = {"rows": int(len(Zp)), "mse_zero": float(Zp["se_zero"].mean()), "mse_S": float(Zp["se_S"].mean()), **{k: c[k] for k in ("dm_t", "dm_p", "boot_win_share")}}
    T = pd.DataFrame(rows)
    T["beats"] = (T["mean_gain"] > 0) & ((T["dm_p"] < 0.05) | (T["boot_win_share"] >= 0.90))
    for h in (1, 7):
        for m in ("A2", "ML"):
            sub = T[(T["h"] == h) & (T["model"] == m) & (T["benchmark"].isin(["none", "life", "ar"]))]
            R[f"h{h}"][f"verdict_{m}"] = "beats all three benchmarks" if len(sub) == 3 and sub["beats"].all() else "does not beat all three"
        mm = T[(T["h"] == h) & (T["model"] == "ML") & (T["benchmark"] == "A2")]
        R[f"h{h}"]["ml_adds"] = bool(mm["beats"].iloc[0]) and R[f"h{h}"]["verdict_ML"] == "beats all three benchmarks"
    T.to_csv(OUT / "wf_scores.csv", index=False)
    R["trials"] = f"E-{TRIAL0} to E-{trial - 1}"
    (OUT / "wf_facts.json").write_text(json.dumps(R, indent=1, default=str))
    pd.set_option("display.width", 220)
    print(T.round(5).to_string())
    print(json.dumps({k: {kk: v.get(kk) for kk in ("rows", "mse", "brier", "verdict_A2", "verdict_ML", "ml_adds", "spa_p_vs_no_change", "rank_A2", "rank_ML", "prob_B", "prob_MLB", "ml_permutation_importance")} if k.startswith("h") else v for k, v in R.items()}, indent=1, default=str))


if __name__ == "__main__":
    main()
