"""009 early read (PLAN.md, commit 1921440): frozen-v1 at 1 week on daily origins 2026-11-30 to 2026-12-13.
Step 1 scores each origin with scripts.score_daily (live, unchanged) and writes outcomes with scripts.outcomes (unchanged).
Step 2 summarizes (descriptive only; not G6). Output: research/009-early-read/outputs/early_read_facts.json.
Usage: python research/009-early-read/early_read.py [score|summarize|all]"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import live  # noqa: E402

OUT = ROOT / "data/derived/009"
FACTS = ROOT / "research/009-early-read/outputs"
SNAP = "data/raw/2026-12-06"
ORIGINS = [d.strftime("%Y-%m-%d") for d in pd.date_range("2026-11-30", "2026-12-13", freq="D")]
DAY = pd.Timedelta(days=1)
HURDLE = 0.075
FEE, FIN_WEEK = 0.068, 0.01 * 7 / 30
DEV_BASE_RATE = 0.162  # 008 Part A, 1-week share beating log(1.075)


def py(*args):
    subprocess.run([sys.executable, "-m", *map(str, args)], check=True, cwd=ROOT)


def score():
    pulls = [str(p) for p in live.pulls()]
    for t in ORIGINS:
        d = OUT / t
        if not (d / "run.json").exists():
            py("scripts.score_daily", t, d, "--live", "--snap", SNAP)
        py("scripts.outcomes", d, *pulls)


def nw_t(x: np.ndarray, lags: int = 6) -> float:
    x = np.asarray(x, float); n = len(x); e = x - x.mean()
    v = e @ e / n
    for k in range(1, min(lags, n - 1) + 1):
        v += 2 * (1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / n
    return float(x.mean() / np.sqrt(v / n)) if v > 0 else float("nan")


def load() -> pd.DataFrame:
    rows = []
    for t in ORIGINS:
        S = pd.read_csv(OUT / t / "shows.csv")
        S = S[(S["horizon"] == "1w") & (S["inputs_missing"] == 0) & S["pred_change_pct"].notna()].copy()
        S["pred"] = np.log1p(S["pred_change_pct"] / 100)
        S["p_beat"] = S["p_beat_hurdle"]
        O = pd.read_csv(OUT / t / "outcomes.csv")
        O = O[O["horizon"] == "1w"][["dataiq_event_id", "realized_change_pct", "realizable", "n_sales_after", "status"]]
        rows.append(S.merge(O, on="dataiq_event_id", how="left"))
    return pd.concat(rows, ignore_index=True)


def exit_q10() -> pd.Series:
    """10th-percentile sale price in [t, t + 7), at least 5 sales, per (origin, show): the ask-basis exit."""
    s = live.sales()
    s = s[s["price_per_ticket"] > 0]
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    out = {}
    for t in ORIGINS:
        T = pd.Timestamp(t)
        w = s[(s["d"] >= T) & (s["d"] < T + 7 * DAY)]
        g = w.groupby("event_id")["price_per_ticket"]
        q = g.quantile(0.10).where(g.size() >= 5).dropna()
        for k, v in q.items():
            out[(t, k)] = v
    return pd.Series(out)


def summarize():
    A = load()
    scored = len(A)
    A = A[A["realizable"] == 1].copy()
    A["y"] = np.log1p(A["realized_change_pct"] / 100)
    A["lc"] = A["contrib_lifecycle"] / 100
    f = {"origins": ORIGINS, "scored_rows": scored, "rows_with_outcome": len(A),
         "shows": int(A["dataiq_event_id"].nunique()), "artists": int(A["artist"].nunique()),
         "status": sorted(A["status"].dropna().unique().tolist())}
    # 1. accuracy, per origin
    g = A.groupby("run_date")
    per = pd.DataFrame({"n": g.size(),
                        "mse_formula": g.apply(lambda d: ((d["y"] - d["pred"]) ** 2).mean()),
                        "mse_nochange": g.apply(lambda d: (d["y"] ** 2).mean()),
                        "mse_lifecycle": g.apply(lambda d: ((d["y"] - d["lc"]) ** 2).mean()),
                        "ic": g.apply(lambda d: d["pred"].corr(d["y"], method="spearman") if len(d) >= 10 else np.nan),
                        "mean_y": g["y"].mean()})
    f["per_origin"] = per.round(5).reset_index().to_dict("records")
    for b in ("nochange", "lifecycle"):
        diff = (per[f"mse_{b}"] - per["mse_formula"]).values
        f[f"mse_gain_vs_{b}_x1000"] = round(1000 * diff.mean(), 3)
        f[f"mse_gain_vs_{b}_nw_t"] = round(nw_t(diff), 2)
        f[f"origins_formula_wins_vs_{b}"] = int((diff > 0).sum())
    f["pooled_mse_x1000"] = {"formula": round(1000 * ((A["y"] - A["pred"]) ** 2).mean(), 2),
                             "no_change": round(1000 * (A["y"] ** 2).mean(), 2),
                             "lifecycle": round(1000 * ((A["y"] - A["lc"]) ** 2).mean(), 2)}
    # 2. ranking
    f["ic_mean"] = round(per["ic"].mean(), 3)
    f["ic_share_positive"] = round((per["ic"] > 0).mean(), 2)
    # 3. fifths within origin
    A["fifth"] = A.groupby("run_date")["pred"].transform(lambda p: pd.qcut(p.rank(method="first"), 5, labels=False) + 1)
    f["fifths_mean_pct"] = (100 * np.expm1(A.groupby("fifth")["y"].mean())).round(2).to_dict()
    f["fifths_mean_pred_pct"] = (100 * np.expm1(A.groupby("fifth")["pred"].mean())).round(2).to_dict()
    # 6. labels and weeks
    f["by_label_mean_pct"] = {k: {"n": int(len(d)), "mean": round(100 * np.expm1(d["y"].mean()), 2)}
                              for k, d in A.groupby("suggestion")}
    A["week"] = np.where(pd.to_datetime(A["run_date"]) <= "2026-12-06", "30 Nov to 6 Dec", "7 to 13 Dec")
    f["by_week"] = {w: {"rows": int(len(d)), "ic": round(d.groupby("run_date").apply(
        lambda x: x["pred"].corr(x["y"], method="spearman")).mean(), 3),
        "mse_gain_vs_nochange_x1000": round(1000 * ((d["y"] ** 2).mean() - ((d["y"] - d["pred"]) ** 2).mean()), 3),
        "mean_change_pct": round(100 * np.expm1(d["y"].mean()), 2)} for w, d in A.groupby("week")}
    # 4. buy candidates, one position per show (first day flagged), fixed week
    B = load()
    B = B[B["suggestion"] == "buy_candidate"].sort_values("run_date").drop_duplicates("dataiq_event_id")
    q = exit_q10()
    B["exit_q10"] = [q.get((r.run_date, r.dataiq_event_id), np.nan) for r in B.itertuples()]
    B["net_sale"] = B["realized_change_pct"] / 100 - HURDLE
    B["net_ask"] = B["exit_q10"] * (1 - FEE) / B["ask_get_in_sg"] - 1 - FIN_WEEK
    def stats(x):
        x = x.dropna()
        return {"n": int(len(x)), "median_pct": round(100 * x.median(), 2) if len(x) else None,
                "mean_pct": round(100 * x.mean(), 2) if len(x) else None,
                "share_positive": round((x > 0).mean(), 2) if len(x) else None}
    f["buy_candidates"] = {"positions": int(len(B)), "shows_flagged_unusual_inputs": int(B["outside_training_range"].sum()),
                           "sale_basis_after_7_5pct": stats(B["net_sale"]), "ask_basis": stats(B["net_ask"])}
    f["buy_candidate_rows"] = B[["run_date", "artist", "event_date", "days_to_show", "pred_change_pct", "p_beat_hurdle",
                                 "realized_change_pct", "ask_get_in_sg", "exit_q10", "net_sale", "net_ask",
                                 "outside_training_range"]].round(4).to_dict("records")
    # 5. Model B
    hit = (A["y"] > np.log(1 + HURDLE)).astype(float)
    f["brier"] = {"logit": round(((A["p_beat"] - hit) ** 2).mean(), 4),
                  "dev_base_rate": round(((DEV_BASE_RATE - hit) ** 2).mean(), 4),
                  "window_base_rate": round(((hit.mean() - hit) ** 2).mean(), 4), "share_beating_hurdle": round(hit.mean(), 3)}
    FACTS.mkdir(parents=True, exist_ok=True)
    (FACTS / "early_read_facts.json").write_text(json.dumps(f, indent=1, default=str))
    print(json.dumps({k: v for k, v in f.items() if k not in ("per_origin", "buy_candidate_rows")}, indent=1, default=str))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("score", "all"):
        score()
    if step in ("summarize", "all"):
        summarize()
