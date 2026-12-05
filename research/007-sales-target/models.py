"""007 Stage 5: in-sample models on the development data (X2 and K2, to 2026-11-29), as PLAN.md amendment 2 specifies.
Model A2 (OLS of the log change), Model B (logit: beats the 7.5% hurdle), the section model (Z3); BIC-based forward
selection in the pre-set order; sign stability in expanding and rolling windows (G5); diagnostics; in-sample forecast
checks (labelled optimistic). Outputs: outputs/models_facts.json, outputs/model_cards.md."""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import spearmanr
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.tsa.stattools import adfuller

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.inference import winsorize  # noqa: E402

DER, OUT = Path("data/derived/007"), Path("research/007-sales-target/outputs")
HURDLE = np.log(1.075)
EXP = {"R1": "+", "R2": "+", "R3": "-", "R4": "+", "R5": "-", "R6": "+", "P18": "-", "P19": "?", "Z3": "-"}


def design(d: pd.DataFrame, feats: list) -> pd.DataFrame:
    X = pd.get_dummies(d["bucket"].astype(str), prefix="b", drop_first=True, dtype=float)
    for f in feats:
        X[f] = d[f]
        m = f"miss_{f}"
        if m in d and d[m].std() > 0:
            X[m] = d[m]
    return sm.add_constant(X, has_constant="add")


def ols(d, ycol, feats):
    X = design(d, feats)
    return sm.OLS(d[ycol].values, X).fit(cov_type="cluster", cov_kwds={"groups": d["performer_id"].values})


def sign_ok(b, f):
    e = EXP[f.split("_")[0]]
    return e == "?" or (b > 0 if e == "+" else b < 0)


def select(d, ycol, order):
    base = ols(d, ycol, [])
    path, kept, bic = [{"step": "lifecycle only", "bic": round(float(base.bic), 1), "r2": round(float(base.rsquared), 4)}], [], base.bic
    for f in order:
        r = ols(d, ycol, kept + [f])
        ok = r.bic < bic and sign_ok(r.params[f], f)
        path.append({"step": f"+ {f}", "bic": round(float(r.bic), 1), "r2": round(float(r.rsquared), 4), "beta": round(float(r.params[f]), 5),
                     "t": round(float(r.tvalues[f]), 2), "kept": bool(ok)})
        if ok:
            kept.append(f); bic = r.bic
    return kept, path


def windows(d, ycol, kept):
    """Signs of the kept coefficients in expanding and rolling 3-month windows (embargo: target realized by the window end)."""
    out = {"expanding": [], "rolling_3m": []}
    for end in pd.date_range("2026-03-31", "2026-11-30", freq="ME"):
        for kind, start in (("expanding", pd.Timestamp("2000-01-01")), ("rolling_3m", end - pd.DateOffset(months=3))):
            w = d[(d["day"] > start) & (d["day_t"] <= end)]
            if len(w) < 200 or w["performer_id"].nunique() < 30:
                continue
            r = ols(w, ycol, kept)
            out[kind].append({"end": str(end.date()), "rows": int(len(w)), **{f: round(float(r.params[f]), 5) for f in kept}})
    share = {kind: {f: (round(float(np.mean([sign_ok(x[f], f) for x in v])), 3) if v else None) for f in kept} for kind, v in out.items()}
    return out, share


def diagnostics(d, r, ycol):
    e = pd.Series(r.resid, index=d.index)
    dd = d.assign(e=e).sort_values(["event_id", "day"])
    lag = dd.groupby("event_id")["e"].shift(1)
    ac = float(pd.concat([dd["e"], lag], axis=1).dropna().corr().iloc[0, 1])
    bp = het_breuschpagan(r.resid, r.model.exog)
    mean_y = d.groupby("day")[ycol].mean()
    adf = adfuller(mean_y.values, autolag="AIC")
    return {"residual_autocorr_lag1_within_show": round(ac, 3), "breusch_pagan_p": float(bp[1]),
            "adf_stat_mean_y_by_origin": round(float(adf[0]), 2), "adf_p": float(adf[1]), "origins": int(len(mean_y))}


def checks(d, fitted, h):
    d = d.assign(f=fitted)
    ic = {t: spearmanr(g["f"], g["y_raw"]).statistic for t, g in d.groupby("day") if len(g) >= 30 and g["f"].nunique() > 1}
    s = pd.Series(ic, dtype=float)
    if h == 1 and len(s):
        s = s.groupby(s.index.to_period("W")).mean()
    q = pd.qcut(d["f"].rank(method="first"), 5, labels=False)
    qm = d.groupby(q)["y_raw"].mean()
    trig = d[d["f"] > HURDLE]
    gross = np.expm1(d["y_raw"])
    return {"mean_ic": round(float(s.mean()), 4) if len(s) else None, "ic_periods": int(len(s)),
            "share_periods_ic_positive": round(float((s > 0).mean()), 3) if len(s) else None,
            "quintile_mean_change_pct": {int(k) + 1: round(100 * float(np.expm1(v)), 2) for k, v in qm.items()},
            "top_minus_bottom_pct": round(100 * float(np.expm1(qm.iloc[-1]) - np.expm1(qm.iloc[0])), 2),
            "fitted_max_pct": round(100 * float(np.expm1(d["f"].max())), 2),
            "economic": {"trades_fitted_above_7_5pct": int(len(trig)),
                         "share_beating_hurdle": round(float((trig["y_raw"] > HURDLE).mean()), 3) if len(trig) else None,
                         "median_net_pct": round(100 * float((gross[trig.index] - 0.075).median()), 2) if len(trig) else None,
                         "top_quintile_rows": int((q == 4).sum()),
                         "top_quintile_share_beating_hurdle": round(float((d.loc[q == 4, "y_raw"] > HURDLE).mean()), 3),
                         "top_quintile_median_net_pct": round(100 * float((gross[q == 4] - 0.075).median()), 2),
                         "all_rows_share_beating_hurdle": round(float((d["y_raw"] > HURDLE).mean()), 3)}}


def card(name, d, ycol, kept, path, share, diag, chk, logit):
    r = ols(d, ycol, kept)
    rows = "\n".join(f"| {f} | {r.params[f]:+.4f} | {r.tvalues[f]:.2f} | {100 * r.params[f]:+.2f} points per SD |" for f in kept) or "| (none kept) | | | |"
    return f"""## {name}
Rows {len(d):,}; artists {d['performer_id'].nunique()}; origins {d['day'].nunique()}. R-squared {r.rsquared:.4f} (lifecycle only {path[0]['r2']}).

| Feature | Coefficient | t (artist-clustered) | Reading |
|---|---|---|---|
{rows}

- Selection path: {'; '.join(f"{p['step']} BIC {p['bic']}" + (' (kept)' if p.get('kept') else (' (dropped)' if 'kept' in p else '')) for p in path)}.
- Sign stability (share of windows with the expected sign): expanding {share['expanding']}, rolling 3 months {share['rolling_3m']}.
- Diagnostics: {diag}.
- In-sample checks (optimistic): mean IC {chk['mean_ic']} over {chk['ic_periods']} periods, positive in {chk['share_periods_ic_positive']}; quintile means {chk['quintile_mean_change_pct']}; top minus bottom {chk['top_minus_bottom_pct']} points.
- Economic test after 7.5%: {chk['economic']}.
- Model B (logit, beats 7.5%): {logit}.
"""


def main() -> None:
    k3_7 = pd.read_csv(OUT / "stage3_tests.csv")
    k3_1 = pd.read_csv(OUT / "stage3_tests_h1.csv")
    F, cards = {}, ["# Stage 5 model cards (in sample, development data to 2026-11-29)\n"]
    for h, k3 in ((1, k3_1), (7, k3_7)):
        p = Path(DER / f"features_h{h}.parquet")
        d = pd.read_parquet(p)
        passed = k3[(k3["h"] == h) & (k3["variant"] == "headline") & (k3["passes"] == True) & (k3["level"] == "show")]  # noqa: E712
        order = [f"{s}_R" for s in passed.reindex(passed["t"].abs().sort_values(ascending=False).index)["signal"]]
        d["y_raw"] = d["y"]
        d["yw"] = winsorize(d["y"])
        if not order:
            F[f"h{h}"] = {"note": "no show-level signal passed Stage 3 at this horizon; the model is the lifecycle only"}
            r = ols(d, "yw", [])
            F[f"h{h}"]["lifecycle_only"] = {"rows": int(len(d)), "r2": round(float(r.rsquared), 4), "bic": round(float(r.bic), 1)}
            continue
        kept, path = select(d, "yw", order)
        r = ols(d, "yw", kept)
        win, share = windows(d, "yw", kept)
        diag = diagnostics(d, r, "yw")
        chk = checks(d, r.fittedvalues, h)
        Xb = design(d, kept)
        be = (d["y_raw"] > HURDLE).astype(float)
        try:
            lg = sm.Logit(be.values, Xb).fit(disp=0, cov_type="cluster", cov_kwds={"groups": d["performer_id"].values})
            logit = {f: {"coef": round(float(lg.params[f]), 4), "t": round(float(lg.tvalues[f]), 2),
                         "marginal_points_per_sd": round(100 * float(lg.get_margeff().summary_frame().loc[f, "dy/dx"]), 2)} for f in kept}
            logit["share_beating_hurdle"] = round(float(be.mean()), 3)
        except Exception as ex:  # perfect separation or too few events
            logit = {"error": str(ex)[:120]}
        g5 = {"regressors": int(Xb.shape[1] - 1), "at_most_12": bool(Xb.shape[1] - 1 <= 12),
              "signs_stable_80pct": {f: all((v or 0) >= 0.8 for v in (share["expanding"][f], share["rolling_3m"][f])) for f in kept}}
        F[f"h{h}"] = {"order": order, "kept": kept, "path": path, "coef": {f: round(float(r.params[f]), 5) for f in kept},
                      "t": {f: round(float(r.tvalues[f]), 2) for f in kept}, "r2": round(float(r.rsquared), 4),
                      "windows": win, "sign_share": share, "diagnostics": diag, "checks": chk, "logit": logit, "g5": g5}
        cards.append(card(f"Model A2, {'1 day' if h == 1 else '1 week'} ahead (show level)", d, "yw", kept, path, share, diag, chk, logit))

    # section models at 1 day and 1 week (Z3 passed at both)
    Zall = pd.read_parquet(DER / "section_frame.parquet")
    for h in (1, 7):
        Zs = Zall[Zall["h"] == h].copy()
        Zs["day_t"] = Zs["day"] + pd.to_timedelta(Zs["h"], unit="D")
        Zs = Zs[Zs.groupby(["event_id_show", "day"])["event_id"].transform("size") >= 2].copy()  # y_rel identically 0 otherwise (D-058)
        Zs["miss_Z3"] = Zs["Z3"].isna().astype(float)
        Zs["Z3"] = Zs["Z3"].fillna(0.0)
        Zs["yw"] = winsorize(Zs["y_rel"])
        kept, path = select(Zs, "yw", ["Z3"])
        rr = ols(Zs, "yw", ["Z3"])
        win, share = windows(Zs, "yw", ["Z3"])
        F[f"section_h{h}"] = {"rows": int(len(Zs)), "artists": int(Zs["performer_id"].nunique()), "path": path, "kept": kept,
                              "coef_Z3": round(float(rr.params["Z3"]), 5), "t_Z3": round(float(rr.tvalues["Z3"]), 2), "sign_share": share,
                              "g5_stable": all((v or 0) >= 0.8 for v in (share["expanding"]["Z3"], share["rolling_3m"]["Z3"]))}
        cards.append(f"""## Section model, {'1 day' if h == 1 else '1 week'} ahead: which sections beat their show
Rows {len(Zs):,} from {Zs['performer_id'].nunique()} artists (shows with at least two sections). Z3 coefficient {rr.params['Z3']:+.4f} (t {rr.tvalues['Z3']:.2f}): a section priced 10% above its comparables changes about {abs(10 * rr.params['Z3']):.2f} points {'less' if rr.params['Z3'] < 0 else 'more'} than its show. Kept by BIC: {bool(kept)}. Selection: {path}. Sign stability: {share}.
""")
    (OUT / "models_facts.json").write_text(json.dumps(F, indent=1, default=str))
    (OUT / "model_cards.md").write_text("\n".join(cards), encoding="utf-8")
    print(json.dumps({k: {kk: v.get(kk) for kk in ("kept", "coef", "t", "r2", "g5", "note")} for k, v in F.items()}, indent=1, default=str))
    print("\n".join(cards))


if __name__ == "__main__":
    main()
