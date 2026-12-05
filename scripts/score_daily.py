"""Daily scoring job: frozen models + rule -> the UI contract (research/UI/ARCHITECTURE.md v0.2, section 4).
Usage: python -m scripts.score_daily <as_of YYYY-MM-DD> <out_dir> [--dry-run | --live [--snap <company snapshot>]] [--prev <previous run dir>]
As of day t: sales inserted before t (00:00 Toronto), and yesterday's (t - 1) daily history row; today's row is partial.
The three forward-test artists are not scored (D-059, pending Loick). holdings.csv is not written (no inventory read).
Writes shows.csv, sections.csv, then run.json last."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import frozen, links, paper, rules  # noqa: E402
from src.targets import DTS_BUCKETS, DTS_LABELS  # noqa: E402

DAY = pd.Timedelta(days=1)
SELLER_FEE_PCT = 6.8  # constitution section 11
SNAP = Path("data/raw/2026-11-29")
LIVE = "--live" in sys.argv
if LIVE:
    from src import live  # noqa: E402
    live.activate()
    SNAP = Path(sys.argv[sys.argv.index("--snap") + 1]) if "--snap" in sys.argv else Path("data/raw/2026-12-05-pm")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def reason(r) -> str:
    parts = []
    if r.get("inputs_missing"):
        return "Fewer than 5 sales last week (or no ask data): outside what the model was tested on, so no view."
    if "contrib_R5" in r and abs(r["contrib_R5"]) >= 0.005:
        parts.append(("listings shrank last week, which usually comes before firmer prices" if r["contrib_R5"] > 0
                      else "listings grew last week, which usually comes before softer prices", abs(r["contrib_R5"])))
    if abs(r.get("contrib_P19", 0)) >= 0.005:
        parts.append(("sales ran close to the cheapest ask, so less room to fall back" if r["contrib_P19"] > 0
                      else "sales ran well above the cheapest ask, which usually falls back", abs(r["contrib_P19"])))
    if not parts:
        return "Inputs near normal; the prediction is mostly the usual drift at this distance from the show."
    parts.sort(key=lambda x: -x[1])
    return ("Mainly: " + parts[0][0] + (". Also: " + parts[1][0] if len(parts) > 1 else "") + ".")


def main(as_of: str, out: Path, dry: bool) -> None:
    t = pd.Timestamp(as_of)
    B = _load("build007", "research/007-sales-target/build.py")
    Fm = _load("features007", "research/007-sales-target/features.py")
    e, s, H = B.load()
    s = s[s["ins"] < t]
    m = frozen.load()
    U0 = pd.read_parquet("data/derived/007/show_universe.parquet")
    U0 = U0[U0["day"] < t]
    extra = pd.date_range(U0["day"].max() + DAY, t, freq="D")
    U = pd.concat([U0, Fm.universe(s, H, e, extra)], ignore_index=True) if len(extra) else U0
    for c in ("R5", "P19"):
        U[f"{c}_R"] = Fm.neutral_z(U, c)
    X = U[U["day"] == t].copy()
    X = X[X["dts"] >= 1]
    for c in ("R5_R", "P19_R"):
        X[f"miss_{c}"] = X[c].isna().astype(float); X[c] = X[c].fillna(0.0)
    # reference sale price: geometric mean of last week's knowable sales
    wk = s[(s["d"] >= t - 7 * DAY) & (s["d"] < t)]
    ref = np.exp(wk.groupby("event_id")["lp"].mean())
    q10 = wk.groupby("event_id")["price_per_ticket"].quantile(0.10).where(wk.groupby("event_id").size() >= 5)
    L = links.link(e.reset_index().rename(columns={"index": "id"}) if "id" not in e.columns else e, SNAP).set_index("dataiq_event_id")
    ev = e.loc[X["event_id"]]
    rows = []
    for hz in ("1w", "1d"):
        P = frozen.predict(m, hz, X)
        D = pd.DataFrame({"run_date": as_of, "dataiq_event_id": X["event_id"].values,
                          "company_event_id": L["company_event_id"].reindex(X["event_id"]).values,
                          "link_status": L["link_status"].reindex(X["event_id"]).fillna("none").values,
                          "ticketmaster_id": ev["tm_id"].values, "artist": ev["primary_performer"].values, "event_name": ev["name"].values,
                          "venue": (ev["venue"] + ", " + ev["city"]).values, "event_date": ev["date"].values,
                          "days_to_show": X["dts"].astype(int).values, "horizon": hz, "bucket": X["bucket"].values})
        feats = frozen.FEATS[hz]
        for c in ("R5_R", "P19_R"):
            D[c] = X[c].values if c in feats else np.nan
            D[f"miss_{c}"] = X[f"miss_{c}"].values if c in feats else np.nan
        for c in P.columns:
            D[c] = P[c].values
        # scoreable only inside the tested population: every tested row had at least 5 sales in the past week,
        # so P19 (median sale vs cheapest ask, needs 5 sales) was present; without it the model extrapolates
        D["inputs_missing"] = X["miss_P19_R"].astype(int).values
        tr = pd.read_parquet(f"data/derived/007/features_h{1 if hz == '1d' else 7}.parquet")
        out_rng = np.zeros(len(D), dtype=bool)
        for c in feats:
            lo, hi = tr.loc[tr[f"miss_{c}"] == 0, c].quantile([0.005, 0.995])
            out_rng |= ((X[c] < lo) | (X[c] > hi)).values & (X[f"miss_{c}"] == 0).values
        D["outside_training_range"] = out_rng.astype(int)  # an input beyond the 0.5th to 99.5th percentile of training: treat the size with caution
        D["pred_change_pct"] = 100 * np.expm1(D["pred"])
        D["p_beat_hurdle"] = D["p_beat"]
        D["ref_sale_price_7d"] = ref.reindex(X["event_id"]).values
        D["pred_sale_price"] = D["ref_sale_price_7d"] * np.exp(D["pred"])
        D["ref_sale_q10_7d"] = q10.reindex(X["event_id"]).values  # cheap-seat sale level: the exit value matching an ask-based entry
        D["ask_get_in_sg"] = H["sg_get_in"].reindex(pd.MultiIndex.from_arrays([X["event_id"], [t - DAY] * len(X)])).values
        D["breakeven_sell_vs_ask"] = D["ask_get_in_sg"] * 1.075
        D["entry_check"] = "not_computed (needs section asks; untested)"
        D["model_status"] = frozen.STATUS[hz]
        rows.append(D)
    S = pd.concat(rows, ignore_index=True)
    w = S[(S["horizon"] == "1w") & (S["inputs_missing"] == 0) & S["pred"].notna()]
    top, bot = (w["pred"].quantile(0.8), w["pred"].quantile(0.2)) if len(w) else (None, None)
    sug, why = [], []
    for r in S.to_dict("records"):
        if r["horizon"] == "1d":
            sug.append("info_only"); why.append("1-day model is informational")
            continue
        en = rules.entry(r["pred"] if pd.notna(r["pred"]) else None, r["p_beat"] if pd.notna(r["p_beat"]) else None,
                         bool(r["inputs_missing"]), int(r["days_to_show"]),
                         linked=True, top_fifth=top, bottom_fifth=bot)
        sug.append(en.suggestion); why.append(en.reason)
    S["suggestion"], S["suggestion_reason"] = sug, why
    S["reason_text"] = [reason(r) for r in S.to_dict("records")]
    S = S.drop(columns=["pred", "p_beat"]).rename(columns={"contrib_lifecycle": "contrib_lifecycle"})
    for c in [c for c in S.columns if c.startswith("contrib_")]:
        S[c] = (100 * S[c]).round(3)  # points of log change x100
    out.mkdir(parents=True, exist_ok=True)
    S.round(5).to_csv(out / "shows.csv", index=False)

    # sections: history only (Z3 failed out of sample)
    K28 = s[(s["d"] >= t - 28 * DAY) & (s["d"] < t)]
    Pt = K28.groupby(["event_id", "section"]).agg(lp=("lp", "mean"), venue=("venue", "first"), unit=("unit", "first"),
                                                 sales_28d=("lp", "size"), median_sale_28d=("price_per_ticket", "median")).reset_index()
    Pt["P"] = Pt["lp"] - Pt["event_id"].map(K28.groupby("event_id")["lp"].mean())
    keep = Pt[Pt["event_id"].isin(set(X["event_id"]))]
    need = Pt[Pt.set_index(["venue", "section"]).index.isin(keep.set_index(["venue", "section"]).index)].copy()
    need["comp"] = B.comps(need)
    Z = need[need["event_id"].isin(set(X["event_id"]))].copy()
    Z = pd.DataFrame({"run_date": as_of, "dataiq_event_id": Z["event_id"], "section": Z["section"], "sales_28d": Z["sales_28d"],
                      "median_sale_28d": Z["median_sale_28d"].round(2), "premium_vs_show_pct": (100 * np.expm1(Z["P"])).round(2),
                      "premium_vs_comparables_pct": (100 * np.expm1(Z["P"] - Z["comp"])).round(2),
                      "status": "history, not a forecast (section model failed out of sample)"})
    Z.to_csv(out / "sections.csv", index=False)

    # paper book (paper-v1): carries open lines from the previous run's paper_state.csv
    prev = Path(sys.argv[sys.argv.index("--prev") + 1]) if "--prev" in sys.argv else None
    book = pd.read_csv(prev / "paper_state.csv") if prev and (prev / "paper_state.csv").exists() else pd.DataFrame()
    book, ledger = paper.step(book, S, as_of, m["version"])
    ledger.to_csv(out / "paper_trades.csv", index=False)
    book.to_csv(out / "paper_state.csv", index=False)
    paper.holdings_view(book, S, as_of).to_csv(out / "paper_holdings.csv", index=False)

    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    except Exception:
        commit = None
    w1 = S[S["horizon"] == "1w"]
    run = {"run_date": as_of, "as_of_rule": "sales inserted before run_date 00:00 Toronto; daily history row of run_date - 1",
           "data_cutoff_utc": str(s["inserted_at"].max()), "newest_sale_time_utc": str(s["sold_at"].max()),
           "dataiq_pull_id": ([str(p) for p in live.pulls()] if LIVE else "dataiq-2026-12-05 (development cutoff 2026-11-29)"),
           "feed": "dataiq", "company_snapshot": str(SNAP), "mode": "live" if LIVE else "dry run",
           "model_version": m["version"], "rule_version": rules.RULE_VERSION, "git_commit": commit,
           "status": "shadow (dry run on development data)" if dry else "shadow (live, paper only)",
           "seller_fee_pct": SELLER_FEE_PCT, "hurdle_1w": rules.HURDLE_1W, "hurdle_1w_pct": 7.5, "hold_threshold": rules.HOLD_THRESHOLD,
           "fit_window": "development rows to 2026-11-29 (last 1w origin 2026-11-09)", "holdout": "HO-001 (origins after 2026-11-29), locked until G6",
           "units": {"pred_change_pct": "percent change in the average sale price of the same seats, next 7 days (1w) or next day (1d) vs the past 7 days",
                     "contrib_*": "log points x100; contrib_lifecycle + contrib_R5 + contrib_P19 = 100 x log(1 + pred_change_pct/100)",
                     "prices": "DataIQ currency as reported (mostly USD)"},
           "rows": {"shows_1w": int(len(w1)), "shows_1d": int((S["horizon"] == "1d").sum()), "sections": int(len(Z)),
                    "suggestions_1w": w1["suggestion"].value_counts().to_dict(), "link_status": w1["link_status"].value_counts().to_dict(),
                    "paper_opens": int((ledger["action"] == "open").sum()), "paper_closes": int((ledger["action"] == "close").sum()),
                    "paper_open_lines": int(len(book))},
           "paper": {"version": paper.PAPER_VERSION, "notional_per_line": paper.NOTIONAL,
                     "entry_basis": "ref_sale_price_7d (tested basis), with unit_cost_ask (cheapest SeatGeek ask) beside it; E-1203: paying the ask removed the buy edge",
                     "marks_and_pnl": "shown (D-064). Sale basis: mark = show's past-week sale level (ref_sale_price_7d) vs unit_cost. Ask basis: mark = past-week 10th-percentile sale (ref_sale_q10_7d) vs unit_cost_ask. Both after the 6.8% seller fee and 1%/month financing",
                     "forward_test_note": "honest forward test only while frozen-v1, rule-v1 and paper-v2 are unchanged; any change after seeing P&L is logged and restarts the clock"},
           "warnings": ["Eagles, P!NK and Ella Langley not scored (D-059; Loick to decide)",
                        "holdings.csv not written: inventory not read (needs Loick's OK)",
                        "entry_check not computed: needs section-level asks (test pending)",
                        "shows under 15 days out have no lifecycle bucket in the frozen model: no_view",
                        "shows with fewer than 5 sales last week (P19 missing) are no_view: outside the tested population"]}
    (out / "run.json").write_text(json.dumps(run, indent=1, default=str))
    print(json.dumps(run, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), "--dry-run" in sys.argv)
