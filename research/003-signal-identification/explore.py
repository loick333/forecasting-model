"""Stage 2 exploration on the exploration set X only (research/003-signal-identification/PLAN.md).

Run from the repo root (about 2 minutes):
    .venv\\Scripts\\python research\\003-signal-identification\\explore.py 2026-11-29
Writes outputs/<date>/: explore_facts.json, CSV tables, exploration_ledger.csv. No verdicts.
K rows are read from disk with the full tables and dropped before any computation (D-034).
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from scipy.stats import t as tdist

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.panel import vivid_daily  # noqa: E402
from src.signals import FOLLOWERS, _daily, _growth, _mean2, _wiki_sums, driver_changes, signal_frame  # noqa: E402
from src.targets import DTS_BUCKETS, DTS_LABELS, event_frame, targets  # noqa: E402

HORIZONS = (1, 7, 14)
MIN_XS = 30       # minimum events in a cross-section
MIN_ARTISTS = 20  # minimum artists in an artist-level cross-section
FORECAST = ["S02", "S03", "S04_4w", "S04_1w", "S05", "S06", "S07", "S10", "S11", "S13_us",
            "S18", "S18_skip", "S19", "S19_skip", "S20", "S21", "S23", "S26"]
DRIVER = ["dS02", "dS03", "dS04", "dS06"]
EXPECTED = {"S02": "+", "S03": "+", "S04_4w": "+", "S04_1w": "+", "S05": "+", "S06": "-", "S07": "-", "S10": "+",
            "S11": "-", "S13_us": "?", "S18": "-", "S18_skip": "-", "S19": "?", "S19_skip": "?", "S20": "+",
            "S21": "-", "S23": "-", "S26": "-", "dS02": "+", "dS03": "+", "dS04": "+", "dS06": "-"}
OUT = Path("research/003-signal-identification/outputs")


def _nw_t(s: pd.Series, lags: int) -> float | None:
    """t-ratio of the mean with a Newey-West variance (Bartlett weights)."""
    x = s.values - s.values.mean()
    n = len(x)
    if n < 4:
        return None
    var = x @ x / n
    for l in range(1, lags + 1):
        var += 2 * (1 - l / (lags + 1)) * (x[l:] @ x[:-l]) / n
    return round(float(s.mean() / np.sqrt(var / n)), 2) if var > 0 else None


def ic_stats(df: pd.DataFrame, sig: str, y: str, h: int) -> dict:
    """Weekly cross-sectional IC, artist-level IC, quintile spread and effect size (points per SD)."""
    d = df[[sig, y, "day", "event_id", "performer_id"]].dropna()
    if d.empty:
        return {"rows": 0}
    ev_ic, ar_ic, wa_ic, spread, slope, slope_w = {}, {}, {}, {}, {}, {}
    for day, g in d.groupby("day"):
        if len(g) < MIN_XS or g[sig].nunique() < 2:
            continue
        ev_ic[day] = spearmanr(g[sig], g[y]).statistic
        q = pd.qcut(g[sig].rank(method="first"), 5, labels=False)
        spread[day] = g.loc[q == 4, y].mean() - g.loc[q == 0, y].mean()
        z = (g[sig] - g[sig].mean()) / g[sig].std(ddof=0)
        slope[day] = float((z * (g[y] - g[y].mean())).mean())  # OLS slope of y on z: change per 1 SD
        zc = z.clip(z.quantile(0.01), z.quantile(0.99))                # winsorized at 1st/99th percentiles (D-036)
        yc = g[y].clip(g[y].quantile(0.01), g[y].quantile(0.99))
        zc = (zc - zc.mean()) / zc.std(ddof=0) if zc.std(ddof=0) > 0 else zc * 0
        slope_w[day] = float((zc * (yc - yc.mean())).mean())
        multi = g[g.groupby("performer_id")["event_id"].transform("size") >= 2]
        if len(multi) >= MIN_XS:  # within-artist: demean signal and change inside each artist
            sw = multi[sig] - multi.groupby("performer_id")[sig].transform("mean")
            yw = multi[y] - multi.groupby("performer_id")[y].transform("mean")
            if sw.nunique() > 1:
                wa_ic[day] = spearmanr(sw, yw).statistic
        a = g.groupby("performer_id")[[sig, y]].mean()
        if len(a) >= MIN_ARTISTS and a[sig].nunique() > 1:
            ar_ic[day] = spearmanr(a[sig], a[y]).statistic
    if not ev_ic:
        return {"rows": len(d), "weeks": 0}

    def weekly(dct):
        s = pd.Series(dct, dtype=float)
        return s.groupby(s.index.to_period("W")).mean() if h == 1 else s

    s, sp, sl, sa = weekly(ev_ic), weekly(spread), weekly(slope), weekly(ar_ic) if ar_ic else pd.Series(dtype=float)
    slw = weekly(slope_w)
    sw_ = weekly(wa_ic) if wa_ic else pd.Series(dtype=float)
    n_art = d.groupby("day")["performer_id"].nunique()
    n = len(s)
    tr = lambda x: round(float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))), 2) if len(x) > 2 and x.std(ddof=1) > 0 else None
    return {"rows": len(d), "events": int(d["event_id"].nunique()), "artists": int(d["performer_id"].nunique()),
            "weeks": n, "mean_ic": round(float(s.mean()), 4), "t_ratio": tr(s),
            "t_newey_west": _nw_t(s, 1) if h == 14 else None,
            "share_positive": round(float((s > 0).mean()), 2), "q5_minus_q1": round(float(sp.mean()), 4),
            "effect_points_per_sd": round(100 * float(sl.mean()), 3),
            "artist_mean_ic": round(float(sa.mean()), 4) if len(sa) else None,
            "artist_t_ratio": tr(sa) if len(sa) else None, "artist_weeks": int(len(sa)),
            "effect_points_per_sd_winsorized": round(100 * float(slw.mean()), 3),
            "within_artist_mean_ic": round(float(sw_.mean()), 4) if len(sw_) else None,
            "within_artist_t_ratio": tr(sw_) if len(sw_) else None,
            "artists_per_cross_section_median": int(n_art.median())}


def main(date: str) -> None:
    raw = Path("data/raw") / date
    out = OUT / date
    out.mkdir(parents=True, exist_ok=True)
    F: dict = {"snapshot": date, "sample": "X only (K rows dropped before any computation)"}

    ev = event_frame(raw)
    X = set(ev.loc[(ev["sample"] == "X") & ~ev["addon"], "event_id"])
    P = vivid_daily(raw)
    P = P[P["event_id"].isin(X)].copy()
    P = P.merge(ev[["event_id", "local_date", "tier", "performer_id"]], on="event_id", how="left")
    P["dts"] = (P["local_date"] - P["day"]).dt.days
    F["coverage"] = {"events": int(P["event_id"].nunique()), "artists": int(P["performer_id"].nunique()),
                     "event_days": len(P),
                     "priced_addon_events_excluded": int(ev.loc[(ev["sample"] == "X") & ev["addon"], "event_id"].isin(vivid_daily(raw)["event_id"]).sum())}

    # ---------- Targets (same source), origins: daily for h=1, Mondays for h=7/14 ----------
    T = targets(P, HORIZONS)
    T = T[(T["h"] == 1) | (T["day"].dt.dayofweek == 0)]
    T = T.merge(ev[["event_id", "local_date", "tier", "performer_id"]], on="event_id", how="left")
    T["dts"] = (T["local_date"] - T["day"]).dt.days
    T = T[T["dts"] >= T["h"]]
    lab = T["performer_id"].map(pd.read_csv("research/002-data-pull/sample_split.csv").set_index("unit_id")["sample"])
    assert (lab == "X").all(), "a non-X performer reached the targets"
    T["bucket"] = pd.cut(T["dts"], DTS_BUCKETS, labels=DTS_LABELS)
    T["y_adj"] = T["y"] - T.groupby(["h", "bucket", "tier"], observed=True)["y"].transform("mean")
    T["y_adj_dts"] = T["y"] - T.groupby(["h", "bucket"], observed=True)["y"].transform("mean")
    T["y_floor_adj"] = T["y_floor"] - T.groupby(["h", "bucket", "tier"], observed=True)["y_floor"].transform("mean")
    F["targets"] = {f"h{h}": {"pairs": int(len(g)), "events": int(g["event_id"].nunique()),
                              "by_origin": g["origin"].value_counts().to_dict()} for h, g in T.groupby("h")}

    # ---------- Stylized fact 1: lifecycle curve (series source; price vs ~day 30) ----------
    S = P[P["origin"] == "series"].copy()
    near = S[S["dts"].between(29, 31)].assign(dist=lambda d: (d["dts"] - 30).abs()).sort_values(["dist", "dts"])
    ref = near.drop_duplicates("event_id").set_index("event_id")
    F["lifecycle_reference_day"] = ref["dts"].value_counts().to_dict()
    L = S[S["event_id"].isin(ref.index) & S["dts"].between(0, 90)].copy()
    L["rel"] = np.log(L["median"] / L["event_id"].map(ref["median"]))
    L["is_ref_day"] = L["dts"] == L["event_id"].map(ref["dts"])
    life = L.groupby("dts")["rel"].agg(median="median", count="count", share_at_reference=lambda s: (s == 0).mean()).reset_index()
    life_tier = L.groupby(["tier", "dts"])["rel"].median().unstack(0)
    life.round(4).to_csv(out / "lifecycle.csv", index=False)
    life_tier.round(4).to_csv(out / "lifecycle_by_tier.csv")
    li = life.set_index("dts")
    F["lifecycle"] = {"events": int(L["event_id"].nunique()),
                      "at_day": {int(d): {"median": round(float(li.loc[d, "median"]), 4), "events": int(li.loc[d, "count"]),
                                          "share_at_reference": round(float(li.loc[d, "share_at_reference"]), 3)}
                                 for d in (90, 60, 45, 43, 30, 19, 14, 7, 3, 1, 0) if d in li.index},
                      "share_at_reference_days_19_to_43_excluding_reference_day": (lambda w: [round(float(w.min()), 3), round(float(w.max()), 3)])(
                          L[~L["is_ref_day"] & L["dts"].between(19, 43)].groupby("dts")["rel"].apply(lambda s: (s == 0).mean())),
                      "median_60_to_90": {"min": round(float(li.loc[60:90, "median"].min()), 4), "max": round(float(li.loc[60:90, "median"].max()), 4),
                                          "argmax_days": int(li.loc[60:90, "median"].idxmax())},
                      "by_tier_day0": {t: (round(float(life_tier.loc[0, t]), 4) if 0 in life_tier.index and pd.notna(life_tier.loc[0, t]) else None)
                                       for t in life_tier.columns},
                      "tier_day0_events": L[L["dts"] == 0].groupby("tier")["event_id"].nunique().to_dict()}

    # ---------- Stylized fact 2: spread of daily changes by days to show and source ----------
    D1 = T[T["h"] == 1]
    vol = D1.groupby(["bucket", "origin"], observed=True)["y"].agg(sd="std", zero_share=lambda s: (s == 0).mean(), n="size").round(4)
    vol.to_csv(out / "volatility.csv")
    F["volatility"] = {f"{b}/{o}": {"sd": float(r["sd"]), "zero_share": float(r["zero_share"]), "n": int(r["n"])} for (b, o), r in vol.iterrows()}

    # ---------- Stylized fact 3: asks vs completed sales (Vivid, same event-day, priced sales only) ----------
    sa = pd.read_parquet(raw / "ticker_sales.parquet", columns=["event_id", "marketplace", "sold_at", "price", "section", "row", "quantity"])
    sa = sa[sa["event_id"].isin(X) & sa["price"].notna()].copy()
    sa["day"] = sa["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    vs_sales = sa[sa["marketplace"] == "vs"].groupby(["event_id", "day"]).agg(sale_med=("price", "median"), n=("price", "size")).reset_index()
    g = vs_sales[vs_sales["n"] >= 3].merge(P[["event_id", "day", "median", "floor", "dts"]], on=["event_id", "day"])
    g["ratio_median"] = g["sale_med"] / g["median"]
    g["ratio_floor"] = g["sale_med"] / g["floor"]
    g["bucket"] = pd.cut(g["dts"], DTS_BUCKETS, labels=DTS_LABELS)
    gap = g.groupby("bucket", observed=True).agg(ratio_median=("ratio_median", "median"), ratio_floor=("ratio_floor", "median"),
                                                event_days=("event_id", "size")).round(3)
    gap.to_csv(out / "ask_to_trade.csv")
    F["ask_to_trade"] = {"event_days": int(len(g)), "events": int(g["event_id"].nunique()),
                         "sale_over_median_ask": round(float(g["ratio_median"].median()), 3),
                         "sale_over_cheapest_ask": round(float(g["ratio_floor"].median()), 3),
                         "by_bucket": gap.reset_index().astype({"bucket": str}).to_dict("records")}

    # ---------- Signals at origin (incl. one-day-earlier S18/S19), driver changes ----------
    Sg = signal_frame(raw, P, ev, T[["event_id", "day"]])
    prev = P[["event_id", "day", "median", "floor", "origin"]]
    p1 = prev.assign(day=prev["day"] + pd.Timedelta(days=1)).rename(columns={"median": "m1", "floor": "f1", "origin": "o1"})
    p8 = prev.assign(day=prev["day"] + pd.Timedelta(days=8)).rename(columns={"median": "m8", "origin": "o8"})[["event_id", "day", "m8", "o8"]]
    Sg = Sg.merge(p1, on=["event_id", "day"], how="left").merge(p8, on=["event_id", "day"], how="left")
    ok = (Sg["o1"] == Sg["origin"]) & (Sg["o8"] == Sg["origin"])
    Sg["S18_skip"] = np.where(ok, np.log(Sg["m1"] / Sg["m8"]), np.nan)
    Sg["S19_skip"] = np.where(Sg["o1"] == Sg["origin"], np.log(Sg["m1"] / Sg["f1"]), np.nan)
    M = T.merge(Sg.drop(columns=["performer_id", "dts", "tier", "origin", "m1", "f1", "o1", "m8", "o8"]), on=["event_id", "day"], how="left")
    M = M.merge(driver_changes(raw, T, ev).drop(columns=["dS06"]), on=["event_id", "day", "h"], how="left")
    M["dS06"] = M["dlistings"]
    M = M.replace([np.inf, -np.inf], np.nan)
    F["signal_coverage_h7"] = {s: round(float(M.loc[M["h"] == 7, s].notna().mean()), 3) for s in FORECAST + DRIVER}

    ledger, res = [], {}
    for h in HORIZONS:
        Mh = M[M["h"] == h]
        for sig in FORECAST:
            r = ic_stats(Mh, sig, "y_adj", h)
            r["raw_mean_ic"] = ic_stats(Mh, sig, "y", h).get("mean_ic")
            res[f"forecast/{sig}/h{h}"] = r
            ledger.append({"track": "forecast", "signal": sig, "h": h, "expected": EXPECTED[sig], **r})
        for sig in DRIVER:
            r = ic_stats(Mh, sig, "y_adj", h)
            res[f"driver/{sig}/h{h}"] = r
            ledger.append({"track": "driver", "signal": sig, "h": h, "expected": EXPECTED[sig], **r})
        r = ic_stats(Mh, "dS06", "y_floor_adj", h)  # same-window listings vs the lifecycle-adjusted CHEAPEST ask
        res[f"driver/dS06_vs_cheapest/h{h}"] = r
        ledger.append({"track": "driver", "signal": "dS06_vs_cheapest", "h": h, "expected": "-", **r})
        tiers = Mh.groupby("tier")["y_adj_dts"].agg(["mean", "count"]).round(4)
        res[f"forecast/S09_tier/h{h}"] = tiers.reset_index().to_dict("records")
        res[f"forecast/S09_tier_range_points/h{h}"] = round(100 * float(tiers["mean"].max() - tiers["mean"].min()), 2)
        ledger.append({"track": "forecast", "signal": "S09", "h": h, "rows": int(tiers["count"].sum())})
    L_df = pd.DataFrame(ledger)
    L_df.to_csv(out / "exploration_ledger.csv", index=False)
    F["signals"] = res

    # Chance baseline: expected count of |t| >= 2 if every IC were pure noise (t with weeks - 1 df)
    def chance(df):
        d = df.dropna(subset=["t_ratio"])
        return {"statistics": len(d), "abs_t_ge_2": int((d["t_ratio"].abs() >= 2).sum()),
                "expected_by_chance": round(float(sum(2 * tdist.sf(2, w - 1) for w in d["weeks"])), 1)}
    F["multiple_looks"] = {"forecast": chance(L_df[L_df["track"] == "forecast"]),
                           "driver": chance(L_df[L_df["track"] == "driver"]),
                           "all": chance(L_df)}

    # ---------- Decay: base measures S02, S03, S04 (4-week) at signal lags, h = 7 ----------
    M7 = M[M["h"] == 7][["event_id", "day", "performer_id", "y_adj"]].reset_index(drop=True)
    aud = _daily(raw, ["spotify_monthly_listeners", *FOLLOWERS])
    wiki = _wiki_sums(raw)
    decay = {}
    for lag in (0, 1, 14, 28):  # lag 7 is the base measure, already in the ledger
        Z = M7.copy()
        Z["S02"] = _growth(aud, Z, "spotify_monthly_listeners", lag, 28)
        Z["S03"] = _mean2([_growth(aud, Z, m, lag, 28) for m in FOLLOWERS])
        Z["S04_4w"] = _growth(wiki, Z, "wiki7", lag, 28)
        Z = Z.replace([np.inf, -np.inf], np.nan)
        for sig in ("S02", "S03", "S04_4w"):
            decay[f"{sig}/lag{lag}"] = ic_stats(Z, sig, "y_adj", 7).get("mean_ic")
    for sig in ("S02", "S03", "S04_4w"):
        decay[f"{sig}/lag7"] = res[f"forecast/{sig}/h7"]["mean_ic"]
    F["decay_h7"] = dict(sorted(decay.items()))

    # ---------- Redundancy ----------
    U = M[M["h"] == 7].drop_duplicates(["event_id", "day"])
    cont = ["S02", "S03", "S04_4w", "S05", "S06", "S07", "S18", "S19", "S20", "S21", "S23", "S26"]
    corr = U[cont].corr(method="spearman", min_periods=30).round(2)
    corr.to_csv(out / "signal_correlations.csv")
    pairs = [(a, b, float(corr.loc[a, b])) for i, a in enumerate(cont) for b in cont[i + 1:] if abs(corr.loc[a, b]) >= 0.5]
    G = U[["event_id", "day", "performer_id"]].reset_index(drop=True)
    grow = pd.DataFrame({m: _growth(aud, G, m, 7, 28) for m in ["spotify_monthly_listeners", *FOLLOWERS]})
    grow = grow.replace([np.inf, -np.inf], np.nan).dropna()
    z = (grow - grow.mean()) / grow.std(ddof=0)
    w, v = np.linalg.eigh(np.corrcoef(z.T.values))
    order = np.argsort(w)[::-1]
    F["redundancy"] = {"pairs_abs_rho_ge_0.5_with_30_rows": pairs, "pca_audience_rows": len(grow),
                       "pca_variance_share": [round(float(x), 3) for x in (w[order] / w.sum())[:3]],
                       "pc1_loadings": dict(zip(grow.columns, np.round(v[:, order[0]], 2).tolist())),
                       "rho_spotify_followers_youtube_subscribers": round(float(grow["spotify_followers"].corr(grow["youtube_subscribers"], method="spearman")), 2)}

    # ---------- Seat quality on completed sales (X), within section and within event-day ----------
    sa["n_day"] = sa.groupby(["event_id", "day"])["price"].transform("size")
    s3 = sa[sa["n_day"] >= 5].copy()
    s3["rel_day"] = np.log(s3["price"]) - np.log(s3.groupby(["event_id", "day"])["price"].transform("median"))
    s3["n_sec"] = s3.groupby(["event_id", "day", "section"])["price"].transform("size")
    s3["rel_section"] = np.where(s3["n_sec"] >= 3, np.log(s3["price"]) - np.log(s3.groupby(["event_id", "day", "section"])["price"].transform("median")), np.nan)
    rown = pd.to_numeric(s3["row"].where(s3["row"].fillna("").str.fullmatch(r"\d{1,3}")), errors="coerce")
    s3["row_bucket"] = pd.cut(rown, [0, 5, 10, 20, 1000], labels=["1-5", "6-10", "11-20", "21+"])
    s3["ga"] = s3["section"].fillna("").str.upper().str.contains(r"\bGA\b|GENERAL", regex=True) | s3["row"].fillna("").str.upper().eq("GA")
    sales_dts = (s3["event_id"].map(ev.set_index("event_id")["local_date"]) - s3["day"]).dt.days
    within = s3.dropna(subset=["rel_section", "row_bucket"])
    rng = np.random.default_rng(20261201)
    def cluster_ci(df):
        evs = df["event_id"].unique()
        by = {e: g["rel_section"].values for e, g in df.groupby("event_id")}
        draws = [np.concatenate([by[e] for e in rng.choice(evs, len(evs))]).mean() for _ in range(2000)]
        return [round(float(np.quantile(draws, 0.025)), 3), round(float(np.quantile(draws, 0.975)), 3)]
    seat_ci = {str(b): cluster_ci(g) for b, g in within.groupby("row_bucket", observed=True)}
    F["seat_quality_sales"] = {
        "sales": len(s3), "events": int(s3["event_id"].nunique()), "by_marketplace": s3["marketplace"].value_counts().to_dict(),
        "days_to_show": {"p10": float(sales_dts.quantile(0.1)), "p50": float(sales_dts.median()), "p90": float(sales_dts.quantile(0.9))},
        "share_numeric_row": round(float(rown.notna().mean()), 3),
        "within_section": {"sales": len(within), "ci95_event_bootstrap": seat_ci, "events": int(within["event_id"].nunique()), "by_row_bucket": within.groupby("row_bucket", observed=True)["rel_section"]
                           .agg(median="median", mean="mean", count="count").round(3).reset_index().astype({"row_bucket": str}).to_dict("records")},
        "within_event_day_across_sections": s3.dropna(subset=["row_bucket"]).groupby("row_bucket", observed=True)["rel_day"]
        .agg(median="median", count="count").round(3).reset_index().astype({"row_bucket": str}).to_dict("records"),
        "ga_vs_reserved_within_event_day": s3.groupby("ga")["rel_day"].agg(median="median", count="count").round(3).reset_index().to_dict("records")}

    F["n_exploration_statistics"] = {"ledger_rows": len(L_df), "raw_change_ics": int(L_df["raw_mean_ic"].notna().sum()) if "raw_mean_ic" in L_df else 0,
                                     "decay_extra": len(decay) - 3}
    (out / "explore_facts.json").write_text(json.dumps(F, indent=2, default=str), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main(sys.argv[1])
