"""Stage 4 feature engineering (research/005-features/PLAN.md, D-047).

Run from the repo root (about 3 minutes):
    .venv\\Scripts\\python -W ignore research\\005-features\\features.py 2026-11-29
Writes outputs/<date>/: features_facts.json, feature_catalogue.csv, feature_diagnostics.csv, feature_correlations.csv.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.features import COMBINED, DEFAULT_DRIVER, DEFAULT_FORECAST, PLAN_DEFAULT_FORECAST, feature_frame, origin_features  # noqa: E402

spec = importlib.util.spec_from_file_location("ht", ROOT / "research/004-hypothesis-tests/hypothesis_tests.py")
ht = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ht)

OUT = Path(__file__).parent / "outputs"
TRIAL_START = 943  # after E-811 to E-942
G3 = {"S19": "passed G3", "S02": "passed G3 (provisional)", "S18": "passed G3 (provisional, knife-edge)", "S20": "rejected at G3 after the look-ahead fix (D-050); variants kept for the record",
      "dS06": "passed G3 (driver, provisional)", "dS03": "passed G3 (driver, provisional, knife-edge)"}
CATALOGUE = {  # feature: (signal, hypothesis, family, formula, point-in-time rule)
    "S19_R": ("S19", "H19", "neutralized", "residual of log(median/cheapest) on bucket and tier dummies, per origin date", "same-day prices; same-date cross-section"),
    "S19_N": ("S19", "H19", "normalized", "z-score of S19 within bucket x origin date", "same-day prices; same-date cross-section"),
    "S19_ma7": ("S19", "H19", "smoothed", "mean of S19 over t-6..t, same source, at least 4 values", "prices up to t"),
    "S19_ma7_R": ("S19", "H19", "smoothed, neutralized", "S19_ma7 neutralized", "prices up to t"),
    "S19_ma7_N": ("S19", "H19", "smoothed, normalized", "S19_ma7 normalized", "prices up to t"),
    "S02_R": ("S02", "H2", "neutralized", "residual of 4-week log growth of Spotify listeners (lag 7)", "audience data up to t-7"),
    "S02_N": ("S02", "H2", "normalized", "z-score of S02 within bucket x origin date", "audience data up to t-7"),
    "S02_lag14": ("S02", "H2", "lag (decay)", "4-week log growth of Spotify listeners, lag 14", "audience data up to t-14"),
    "S02_lag14_R": ("S02", "H2", "lag, neutralized", "S02_lag14 neutralized", "audience data up to t-14"),
    "S02_lag14_N": ("S02", "H2", "lag, normalized", "S02_lag14 normalized", "audience data up to t-14"),
    "S18_r1": ("S18", "H18", "autoregressive (D-039)", "log(m_t / m_t-1), same source", "prices up to t"),
    "S18_r7": ("S18", "H18", "autoregressive (base)", "log(m_t / m_t-7), same source", "prices up to t"),
    "S18_r14": ("S18", "H18", "autoregressive (D-039)", "log(m_t / m_t-14), same source", "prices up to t"),
    "S18_lvl": ("S18", "H18", "level vs trailing mean (D-039)", "log m_t minus mean log m over t-27..t, at least 14 values", "prices up to t"),
    "S20_R": ("S20", "H20", "neutralized", "residual of 7-day completed sales / listings", "sales dated up to t (overlaps the 1-day target window)"),
    "S20_N": ("S20", "H20", "normalized", "z-score of S20", "sales dated up to t"),
    "S20_prev": ("S20", "H20", "shifted window", "S20 with sales in (t-8, t-1]", "sales dated up to t-1"),
    "S20_prev_R": ("S20", "H20", "shifted, neutralized", "S20_prev neutralized", "sales dated up to t-1"),
    "S20_prev_N": ("S20", "H20", "shifted, normalized", "S20_prev normalized", "sales dated up to t-1"),
    "S02xSmall": ("S02", "H2 x H6", "interaction (H6)", "S02_R x small venue (under 5,000 seats)", "audience data up to t-7; static venue"),
    "S02xSizeSM": ("S02", "H2 (data-informed)", "interaction (data-informed, D-045)", "S02_R x small or medium artist (Spotify listener terciles)", "audience data up to t-7; snapshot artist size"),
    "S18_long_idx": ("S18", "H18", "combined index (D-048)", "mean of the within-date z-scores of S18_r14_R and S18_lvl_R", "prices up to t; same-date cross-section"),
    "dS06_N": ("dS06", "H4", "normalized driver", "z-score of the listing change over [t, t+h] within horizon x bucket x date", "driver: uses the target window by design"),
    "dS03_N": ("dS03", "H2", "normalized driver", "z-score of the follower change over [t, t+h] within horizon x bucket x date", "driver: uses the target window by design"),
}
for x in ("S18_r1", "S18_r7", "S18_r14", "S18_lvl"):
    for k, fam in (("R", "neutralized"), ("N", "normalized")):
        CATALOGUE[f"{x}_{k}"] = ("S18", "H18", f"{CATALOGUE[x][2]}, {fam}", f"{x} {fam}", "prices up to t")


def vif(df: pd.DataFrame, cols: list[str], controls=("bucket", "tier")) -> dict:
    d = df.dropna(subset=cols).copy()
    C = pd.get_dummies(d[list(controls)].astype(str), drop_first=True, dtype=float)
    out = {}
    for c in cols:
        others = [o for o in cols if o != c]
        X = pd.concat([d[others], C], axis=1).assign(const=1.0).values
        y = d[c].values
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        r2 = 1 - ((y - X @ b) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        out[c] = round(float(1 / (1 - r2)), 3) if r2 < 1 else float("inf")
    return {"rows": len(d), "vif": out}


def main(date: str) -> None:
    raw = Path("data/raw") / date
    out = OUT / date
    out.mkdir(parents=True, exist_ok=True)
    M, ev, keep, P = ht.build(raw)
    O = origin_features(raw, P[P["event_id"].isin(keep)].copy(), ev)
    F = feature_frame(M, O)
    assert (F["day_t"] > F["day"]).all(), "a target is not after its origin"
    assert F["sample"].isin(["X", "K"]).all()
    R: dict = {"snapshot": date, "origin_rows_for_cross_sections": len(O)}

    # ---------- Catalogue with coverage ----------
    cat = []
    for f, (sig, hyp, fam, formula, pit) in CATALOGUE.items():
        cov = {f"h{h}": {"rows": int(g[f].notna().sum()), "events": int(g.loc[g[f].notna(), "event_id"].nunique()),
                         "artists": int(g.loc[g[f].notna(), "performer_id"].nunique())} for h, g in F.groupby("h")}
        cat.append({"feature": f, "signal": sig, "hypothesis": hyp, "g3_status": G3[sig], "family": fam, "formula": formula,
                    "point_in_time": pit, "default": f in DEFAULT_FORECAST + DEFAULT_DRIVER,
                    "usable_in_models": sig != "S20",  # S20 rejected at G3 (D-050): its variants are kept for the record only
                    **{f"{h}_{k}": v for h, d in cov.items() for k, v in d.items()}})
    C = pd.DataFrame(cat)
    C.to_csv(out / "feature_catalogue.csv", index=False)
    R["catalogue"] = {"features": len(C), "from_passing_signals": int(C["usable_in_models"].sum()),
                      "kept_for_record_rejected_S20": int((~C["usable_in_models"]).sum()), "default": C.loc[C["default"], "feature"].tolist()}
    assert C.loc[C["default"], "usable_in_models"].all(), "G4: a default feature traces to a rejected signal"
    one_week = F[F["h"] == 7]
    cc = one_week.dropna(subset=DEFAULT_FORECAST + DEFAULT_DRIVER)
    cf = one_week.dropna(subset=DEFAULT_FORECAST)
    R["complete_cases_h7"] = {"rows_total": len(one_week), "artists_total": int(one_week["performer_id"].nunique()),
                              "forecast_set_rows": len(cf), "forecast_set_artists": int(cf["performer_id"].nunique()),
                              "forecast_and_driver_rows": len(cc), "forecast_and_driver_artists": int(cc["performer_id"].nunique())}
    # Observation date vs fetch date (referee v0.1 major 1): the truncation test uses observation dates
    s = pd.read_parquet(raw / "ticker_series_daily.parquet", columns=["source", "day", "fetched_at"])
    s["day"] = pd.to_datetime(s["day"])
    s["fd"] = s["fetched_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    sa = pd.read_parquet(raw / "ticker_sales.parquet", columns=["sold_at", "fetched_at"])
    sa["sd"] = sa["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    sa["fd"] = sa["fetched_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    vs = s[s["source"] == "vs"]
    live = vs[(vs["day"] >= "2026-11-18") & (vs["day"] <= "2026-11-20")]
    R["fetch_vs_observation"] = {
        "series_median_lag_days": float((s["fd"] - s["day"]).dt.days.median()),
        "vivid_series_median_lag_days": float((vs["fd"] - vs["day"]).dt.days.median()),
        "sales_median_lag_days": float((sa["fd"] - sa["sd"]).dt.days.median()),
        "share_fetched_on_or_after_2026_11_17": {D: {"series": round(float((s.loc[s["day"] <= D, "fd"] >= "2026-11-17").mean()), 4),
                                                     "sales": round(float((sa.loc[sa["sd"] <= D, "fd"] >= "2026-11-17").mean()), 4),
                                                     "series_rows": int((s["day"] <= D).sum()), "sales_rows": int((sa["sd"] <= D).sum())}
                                                 for D in ("2026-10-15", "2026-11-10")},
        "vivid_series_rows_2026_11_18_to_20": len(live), "of_which_fetched_after_2026_11_20": int((live["fd"] > "2026-11-20").sum())}

    # ---------- Correlations and the combine rule ----------
    U = F[F["h"] == 7].drop_duplicates(["event_id", "day"])
    corr = U[PLAN_DEFAULT_FORECAST].corr(method="spearman", min_periods=30).round(3)
    corr.to_csv(out / "feature_correlations.csv")
    pairs = [(a, b, float(corr.loc[a, b])) for i, a in enumerate(PLAN_DEFAULT_FORECAST) for b in PLAN_DEFAULT_FORECAST[i + 1:] if abs(corr.loc[a, b]) >= 0.7]
    assert {tuple(sorted(p[:2])) for p in pairs} == {tuple(sorted(v)) for v in COMBINED.values()}, f"combine rule pairs changed: {pairs}"
    R["combine_rule"] = {"pairs_abs_rho_ge_0.7": pairs, "indices": {k: list(v) for k, v in COMBINED.items()}}
    R["correlations_final_default_h7"] = U[DEFAULT_FORECAST].corr(method="spearman", min_periods=30).round(3).to_dict()

    # ---------- VIF (G4) ----------
    sets = {"h1": DEFAULT_FORECAST, "h7": DEFAULT_FORECAST, "h14": DEFAULT_FORECAST}
    R["vif"] = {k: vif(F[F["h"] == int(k[1:])], cols) for k, cols in sets.items()}
    R["vif"]["driver_h7"] = vif(F[F["h"] == 7], DEFAULT_DRIVER)
    R["vif_plan_set_before_combining"] = {f"h{h}": vif(F[F["h"] == h], [c for c in PLAN_DEFAULT_FORECAST if h == 14 or c != "S20_R"]) for h in ht.HORIZONS}
    R["vif_max"] = max(v for s in R["vif"].values() for v in s["vif"].values())
    assert R["vif_max"] <= 10, "G4: VIF above 10"

    # ---------- Diagnostics: the Stage 3 headline regression for every feature (trials; not used for selection) ----------
    rows = []
    for f in CATALOGUE:
        track = "driver" if f.startswith("d") else "forecast"
        for h in ht.HORIZONS:
            r = ht.one_test(F, f, h, "X+K", "headline")
            rows.append({"feature": f, "signal": CATALOGUE[f][0], "track": track, "h": h, "default": f in DEFAULT_FORECAST + DEFAULT_DRIVER, **(r or {})})
    D = pd.DataFrame(rows).drop(columns=["se_all"], errors="ignore")
    D["trial"] = [f"E-{TRIAL_START + i:03d}" for i in range(len(D))]
    cols = ["trial", "feature", "signal", "track", "h", "default", "status", "effect_points", "t", "p", "se_used", "n", "artists", "weeks"]
    D[[c for c in cols if c in D.columns]].round(6).to_csv(out / "feature_diagnostics.csv", index=False)
    R["diagnostics"] = {f"{r.feature}/h{r.h}": {"effect": None if pd.isna(r.effect_points) else round(r.effect_points, 3),
                                                 "t": None if pd.isna(r.t) else round(r.t, 2), "status": r.status} for r in D.itertuples()}
    R["trials"] = {"first": D["trial"].iloc[0], "last": D["trial"].iloc[-1], "count": len(D)}
    (out / "features_facts.json").write_text(json.dumps(R, indent=2, default=str), encoding="utf-8")
    print("catalogue", len(C), "| combine pairs", pairs, "| vif max", R["vif_max"], "| trials", R["trials"])
    print({k: v["vif"] for k, v in R["vif"].items()})


if __name__ == "__main__":
    main(sys.argv[1])
