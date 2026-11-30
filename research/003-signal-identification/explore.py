"""Stage 2 exploration on the exploration set X only (research/003-signal-identification/PLAN.md).

Run from the repo root:  .venv\\Scripts\\python research\\003-signal-identification\\explore.py 2026-11-29
Writes outputs/<date>/: explore_facts.json, CSV tables, exploration_ledger.csv. No verdicts.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.panel import vivid_daily  # noqa: E402
from src.signals import FOLLOWERS, _daily, _growth, _mean2, _wiki_sums, driver_changes, signal_frame  # noqa: E402
from src.targets import DTS_BUCKETS, DTS_LABELS, event_frame, targets  # noqa: E402

HORIZONS = (1, 7, 14)
MIN_XS = 30  # minimum events in a cross-section for an IC
FORECAST = ["S02", "S03", "S04_1w", "S04_4w", "S05", "S06", "S07", "S10", "S11", "S13_us", "S18", "S19", "S20", "S21", "S23", "S26"]
DRIVER = ["dS02", "dS03", "dS04", "dS06"]
OUT = Path("research/003-signal-identification/outputs")


def ic_stats(df: pd.DataFrame, sig: str, y: str, h: int) -> dict:
    d = df[[sig, y, "day", "event_id", "performer_id"]].dropna()
    if d.empty:
        return {"rows": 0}
    ics, spreads = [], []
    for day, g in d.groupby("day"):
        if len(g) < MIN_XS or g[sig].nunique() < 2:
            continue
        ics.append((day, spearmanr(g[sig], g[y]).statistic))
        q = pd.qcut(g[sig].rank(method="first"), 5, labels=False)
        spreads.append((day, g.loc[q == 4, y].mean() - g.loc[q == 0, y].mean()))
    if not ics:
        return {"rows": len(d), "cross_sections": 0}
    s = pd.Series(dict(ics))
    sp = pd.Series(dict(spreads))
    if h == 1:  # daily origins: average within calendar week, then across weeks
        s = s.groupby(s.index.to_period("W")).mean()
        sp = sp.groupby(sp.index.to_period("W")).mean()
    n = len(s)
    return {"rows": len(d), "events": int(d["event_id"].nunique()), "artists": int(d["performer_id"].nunique()),
            "weeks": n, "mean_ic": round(float(s.mean()), 4),
            "t_ratio": round(float(s.mean() / s.std(ddof=1) * np.sqrt(n)), 2) if n > 2 and s.std(ddof=1) > 0 else None,
            "share_positive": round(float((s > 0).mean()), 2), "q5_minus_q1": round(float(sp.mean()), 4)}


def main(date: str) -> None:
    raw = Path("data/raw") / date
    out = OUT / date
    out.mkdir(parents=True, exist_ok=True)
    F: dict = {"snapshot": date, "sample": "X only"}

    ev = event_frame(raw)
    X = set(ev.loc[(ev["sample"] == "X") & ~ev["addon"], "event_id"])
    P = vivid_daily(raw)
    P = P[P["event_id"].isin(X)].copy()
    assert set(P["event_id"]) <= X, "only X events may be loaded"
    P = P.merge(ev[["event_id", "local_date", "tier", "performer_id"]], on="event_id", how="left")
    P["dts"] = (P["local_date"] - P["day"]).dt.days
    F["coverage"] = {"events": int(P["event_id"].nunique()), "artists": int(P["performer_id"].nunique()),
                     "event_days": len(P), "addon_events_excluded": int(ev.loc[ev["sample"] == "X", "addon"].sum())}

    # ---------- Targets (same source), origins: daily for h=1, Mondays for h=7/14 ----------
    T = targets(P, HORIZONS)
    T = T[(T["h"] == 1) | (T["day"].dt.dayofweek == 0)]
    T = T.merge(ev[["event_id", "local_date", "tier", "performer_id"]], on="event_id", how="left")
    T["dts"] = (T["local_date"] - T["day"]).dt.days
    T = T[T["dts"] >= T["h"]]  # target must be on or before show day
    T["bucket"] = pd.cut(T["dts"], DTS_BUCKETS, labels=DTS_LABELS)
    T["y_adj"] = T["y"] - T.groupby(["h", "bucket", "tier"], observed=True)["y"].transform("mean")
    T["y_adj_dts"] = T["y"] - T.groupby(["h", "bucket"], observed=True)["y"].transform("mean")
    F["targets"] = {f"h{h}": {"pairs": int(len(g)), "events": int(g["event_id"].nunique()),
                              "by_origin": g["origin"].value_counts().to_dict()} for h, g in T.groupby("h")}

    # ---------- Stylized fact 1: lifecycle curve (series source; price vs day 30) ----------
    S = P[P["origin"] == "series"]
    ref = S[S["dts"].between(29, 31)].sort_values("dts").drop_duplicates("event_id").set_index("event_id")["median"]
    L = S[S["event_id"].isin(ref.index) & S["dts"].between(0, 90)].copy()
    L["rel"] = np.log(L["median"] / L["event_id"].map(ref))
    life = L.groupby("dts")["rel"].agg(["median", "count"]).reset_index()
    life_tier = L.groupby(["tier", "dts"])["rel"].median().unstack(0)
    life.to_csv(out / "lifecycle.csv", index=False)
    life_tier.to_csv(out / "lifecycle_by_tier.csv")
    pick = lambda d: round(float(life.set_index("dts").loc[d, "median"]), 4) if d in life["dts"].values else None
    F["lifecycle"] = {"events": int(L["event_id"].nunique()), "median_vs_day30": {d: pick(d) for d in (90, 60, 45, 30, 14, 7, 3, 1, 0)},
                      "by_tier_day0": {t: (round(float(life_tier.loc[0, t]), 4) if 0 in life_tier.index and pd.notna(life_tier.loc[0, t]) else None) for t in life_tier.columns}}

    # ---------- Stylized fact 2: volatility of daily changes by days to show and source ----------
    D1 = T[T["h"] == 1]
    vol = D1.groupby(["bucket", "origin"], observed=True)["y"].agg(sd="std", zero_share=lambda s: (s == 0).mean(), n="size").round(4)
    vol.to_csv(out / "volatility.csv")
    F["volatility"] = {f"{b}/{o}": {"sd": float(r["sd"]), "zero_share": float(r["zero_share"]), "n": int(r["n"])} for (b, o), r in vol.iterrows()}

    # ---------- Stylized fact 3: ask-to-trade gap (Vivid sales vs Vivid median ask, same day) ----------
    sa = pd.read_parquet(raw / "ticker_sales.parquet", columns=["event_id", "marketplace", "sold_at", "price", "section", "row", "quantity"])
    sa = sa[sa["event_id"].isin(X)].copy()
    sa["day"] = sa["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    vs_sales = sa[sa["marketplace"] == "vs"].groupby(["event_id", "day"]).agg(sale_med=("price", "median"), n=("price", "size")).reset_index()
    g = vs_sales[vs_sales["n"] >= 3].merge(P[["event_id", "day", "median", "floor", "dts", "origin"]], on=["event_id", "day"])
    g["ratio_median"] = g["sale_med"] / g["median"]
    g["ratio_floor"] = g["sale_med"] / g["floor"]
    g["bucket"] = pd.cut(g["dts"], DTS_BUCKETS, labels=DTS_LABELS)
    gap = g.groupby("bucket", observed=True).agg(ratio_median=("ratio_median", "median"), ratio_floor=("ratio_floor", "median"), event_days=("event_id", "size")).round(3)
    gap.to_csv(out / "ask_to_trade.csv")
    F["ask_to_trade"] = {"event_days": int(len(g)), "events": int(g["event_id"].nunique()),
                         "overall_ratio_to_median": round(float(g["ratio_median"].median()), 3),
                         "overall_ratio_to_floor": round(float(g["ratio_floor"].median()), 3),
                         "by_bucket": gap.reset_index().astype({"bucket": str}).to_dict("records")}

    # ---------- Signals at origin, and driver changes ----------
    Sg = signal_frame(raw, P, ev, T[["event_id", "day"]])
    M = T.merge(Sg.drop(columns=["performer_id", "dts", "tier", "origin"]), on=["event_id", "day"], how="left")
    Dc = driver_changes(raw, T, ev)
    M = M.merge(Dc.drop(columns=["dS06"]), on=["event_id", "day", "h"], how="left")
    M["dS06"] = M["dlistings"]
    cov = {s: round(float(M.loc[M["h"] == 7, s].notna().mean()), 3) for s in FORECAST + DRIVER}
    F["signal_coverage_h7"] = cov

    ledger, res = [], {}
    for h in HORIZONS:
        Mh = M[M["h"] == h]
        for sig in FORECAST:
            r = ic_stats(Mh, sig, "y_adj", h)
            r["raw_mean_ic"] = ic_stats(Mh, sig, "y", h).get("mean_ic")
            res[f"forecast/{sig}/h{h}"] = r
            ledger.append({"track": "forecast", "signal": sig, "h": h, **r})
        for sig in DRIVER:
            r = ic_stats(Mh, sig, "y_adj", h)
            res[f"driver/{sig}/h{h}"] = r
            ledger.append({"track": "driver", "signal": sig, "h": h, **r})
        tiers = Mh.groupby("tier")["y_adj_dts"].agg(["mean", "count"]).round(4)
        res[f"forecast/S09_tier/h{h}"] = tiers.reset_index().to_dict("records")
        ledger.append({"track": "forecast", "signal": "S09", "h": h, "rows": int(tiers["count"].sum())})
    pd.DataFrame(ledger).to_csv(out / "exploration_ledger.csv", index=False)
    F["signals"] = res
    F["n_exploration_statistics"] = len(ledger)

    # ---------- Decay: audience/attention IC at signal lags, h = 7 ----------
    M7 = M[M["h"] == 7][["event_id", "day", "performer_id", "y_adj"]].reset_index(drop=True)
    aud = _daily(raw, ["spotify_monthly_listeners", *FOLLOWERS])
    wiki = _wiki_sums(raw)
    decay = {}
    for lag in (0, 1, 7, 14, 28):
        Z = M7.copy()
        Z["S02"] = _growth(aud, Z, "spotify_monthly_listeners", lag, 28)
        Z["S03"] = _mean2([_growth(aud, Z, m, lag, 28) for m in FOLLOWERS])
        Z["S04_1w"] = _growth(wiki, Z, "wiki7", lag, 7)
        for sig in ("S02", "S03", "S04_1w"):
            decay[f"{sig}/lag{lag}"] = ic_stats(Z, sig, "y_adj", 7).get("mean_ic")
    F["decay_h7"] = decay
    F["n_exploration_statistics"] += len(decay)

    # ---------- Redundancy: signal correlations at origin, PCA on audience growth ----------
    U = M[M["h"] == 7].drop_duplicates(["event_id", "day"])
    cont = ["S02", "S03", "S04_1w", "S04_4w", "S05", "S06", "S07", "S18", "S19", "S20", "S21", "S23", "S26"]
    corr = U[cont].corr(method="spearman", min_periods=30).round(2)  # pairs with < 30 shared rows -> missing
    corr.to_csv(out / "signal_correlations.csv")
    pairs = [(a, b, float(corr.loc[a, b])) for i, a in enumerate(cont) for b in cont[i + 1:] if abs(corr.loc[a, b]) >= 0.5]
    G = U[["event_id", "day", "performer_id"]].reset_index(drop=True)
    grow = pd.DataFrame({m: _growth(aud, G, m, 7, 28) for m in ["spotify_monthly_listeners", *FOLLOWERS]})
    grow["wiki_4w"] = _growth(wiki, G, "wiki7", 7, 28)
    grow = grow.replace([np.inf, -np.inf], np.nan).dropna()
    z = (grow - grow.mean()) / grow.std(ddof=0)
    w, v = np.linalg.eigh(np.corrcoef(z.T.values))
    order = np.argsort(w)[::-1]
    F["redundancy"] = {"pairs_abs_rho_ge_0.5": pairs, "pca_rows": len(grow),
                       "pca_variance_share": [round(float(x), 3) for x in (w[order] / w.sum())[:3]],
                       "pc1_loadings": dict(zip(grow.columns, np.round(v[:, order[0]], 2).tolist()))}

    # ---------- Seat quality on completed sales (X; near-show trades only) ----------
    sa["rel"] = np.log(sa["price"]) - np.log(sa.groupby(["event_id", "day"])["price"].transform("median"))
    sa["n_day"] = sa.groupby(["event_id", "day"])["price"].transform("size")
    s3 = sa[sa["n_day"] >= 5].copy()
    rown = pd.to_numeric(s3["row"].where(s3["row"].fillna("").str.fullmatch(r"\d{1,3}")), errors="coerce")
    s3["row_bucket"] = pd.cut(rown, [0, 5, 10, 20, 1000], labels=["1-5", "6-10", "11-20", "21+"])
    s3["ga"] = s3["section"].fillna("").str.upper().str.contains(r"\bGA\b|GENERAL", regex=True) | s3["row"].fillna("").str.upper().eq("GA")
    rb = s3.groupby("row_bucket", observed=True)["rel"].agg(["median", "count"]).round(3)
    F["seat_quality_sales"] = {"sales": len(s3), "events": int(s3["event_id"].nunique()),
                               "share_numeric_row": round(float(rown.notna().mean()), 3),
                               "rel_price_by_row_bucket": rb.reset_index().astype({"row_bucket": str}).to_dict("records"),
                               "rel_price_ga_vs_reserved": s3.groupby("ga")["rel"].agg(["median", "count"]).round(3).reset_index().to_dict("records")}

    (out / "explore_facts.json").write_text(json.dumps(F, indent=2, default=str), encoding="utf-8")
    print(json.dumps(F, indent=1, default=str)[:6000])


if __name__ == "__main__":
    main(sys.argv[1])
