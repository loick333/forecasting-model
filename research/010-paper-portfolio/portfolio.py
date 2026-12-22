"""010 paper portfolio (PLAN.md, commit 5d2d53e). Part A: buy candidates of 7 and 14 Dec held to 21 Dec, $1,000 each.
Part B: does a bigger prediction among buys mean a bigger result? Part C: Kelly fraction m / v.
Usage: python research/010-paper-portfolio/portfolio.py   (after score_daily for 2026-12-14 and 2026-12-21 into data/derived/010/)"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq, paper  # noqa: E402

D9, D10, D8 = ROOT / "data/derived/009", ROOT / "data/derived/010", ROOT / "data/derived/008"
OUT = ROOT / "research/010-paper-portfolio/outputs"
TODAY = "2026-12-21"
ORIG = {"2026-12-07": D9 / "2026-12-07", "2026-12-14": D10 / "2026-12-14"}
N = paper.NOTIONAL
DAY = pd.Timedelta(days=1)
VIEW = ("buy_candidate", "watch", "neutral", "avoid")


def wk(t):
    S = pd.read_csv(t / "shows.csv")
    return S[S["horizon"] == "1w"].drop_duplicates("dataiq_event_id")


def book(rows: pd.DataFrame, marks: pd.DataFrame, today: str) -> pd.DataFrame:
    """rows: run_date, dataiq_event_id, cost_sale, cost_ask, (+info). Returns per-position P&L on both bases."""
    R = rows.merge(marks, left_on="dataiq_event_id", right_index=True, how="left")
    R["days"] = (pd.Timestamp(today) - pd.to_datetime(R["run_date"])).dt.days
    qs = np.where(R["cost_sale"] > 0, N / R["cost_sale"], np.nan)
    qa = np.where(R["cost_ask"] > 0, N / R["cost_ask"], np.nan)
    R["pnl_sale"] = [paper.pnl(q, c, m, d) for q, c, m, d in zip(qs, R["cost_sale"], R["ref_sale_price_7d"], R["days"])]
    R["pnl_ask"] = [paper.pnl(q, c, m, d) for q, c, m, d in zip(qa, R["cost_ask"], R["ref_sale_q10_7d"], R["days"])]
    return R


def summ(R: pd.DataFrame, col: str) -> dict:
    x = R[col]
    m = x.dropna()
    return {"positions": int(len(R)), "marked": int(len(m)), "invested_marked": round(N * len(m)),
            "pnl_marked": round(float(m.sum()), 0), "return_marked_pct": round(100 * m.sum() / (N * len(m)), 2) if len(m) else None,
            "return_unmarked_flat_pct": round(100 * m.sum() / (N * len(R)), 2) if len(R) else None,
            "median_position_pct": round(100 * m.median() / N, 2) if len(m) else None,
            "share_positive": round(float((m > 0).mean()), 2) if len(m) else None,
            "best_pct": round(100 * m.max() / N, 1) if len(m) else None, "worst_pct": round(100 * m.min() / N, 1) if len(m) else None}


def kelly(x: np.ndarray, weeks: np.ndarray, seed=20261221) -> dict:
    x = np.asarray(x, float); ok = np.isfinite(x); x, weeks = x[ok], weeks[ok]
    m, v = x.mean(), x.var(ddof=1)
    rng = np.random.default_rng(seed)
    W = pd.Series(x).groupby(weeks)
    s, n = W.sum().values, W.size().values
    boots = [s[i].sum() / n[i].sum() for i in (rng.integers(len(s), size=len(s)) for _ in range(2000))]
    m10 = float(np.percentile(boots, 10))
    k = lambda mm: max(0.0, mm / v)
    return {"n": int(len(x)), "weeks": int(len(s)), "mean_pct": round(100 * m, 2), "median_pct": round(100 * np.median(x), 2),
            "sd_pct": round(100 * np.sqrt(v), 1), "mean_p10_boot_pct": round(100 * m10, 2),
            "kelly_full": round(k(m), 3), "kelly_half": round(k(m) / 2, 3), "kelly_cautious": round(k(m10), 3)}


def main():
    F = {"today": TODAY, "origins": list(ORIG)}
    T = wk(D10 / TODAY).set_index("dataiq_event_id")
    marks = T[["ref_sale_price_7d", "ref_sale_q10_7d"]]
    # ---- Part A
    buys, allv = [], []
    for t, d in ORIG.items():
        S = wk(d)
        S = S.assign(run_date=t, cost_sale=S["ref_sale_price_7d"], cost_ask=S["ask_get_in_sg"])
        buys.append(S[S["suggestion"] == "buy_candidate"]); allv.append(S[S["suggestion"].isin(VIEW)])
    keep = ["run_date", "dataiq_event_id", "artist", "event_name", "event_date", "days_to_show", "pred_change_pct",
            "p_beat_hurdle", "outside_training_range", "cost_sale", "cost_ask"]
    B = book(pd.concat(buys)[keep], marks, TODAY)
    A = book(pd.concat(allv)[keep], marks, TODAY)
    F["A_portfolio"] = {"ask_basis": summ(B, "pnl_ask"), "sale_basis": summ(B, "pnl_sale"),
                        "by_origin": {t: {"ask_basis": summ(g, "pnl_ask"), "sale_basis": summ(g, "pnl_sale")} for t, g in B.groupby("run_date")}}
    F["A_buy_the_market"] = {"ask_basis": summ(A, "pnl_ask"), "sale_basis": summ(A, "pnl_sale"),
                             "by_origin": {t: {"ask_basis": summ(g, "pnl_ask")} for t, g in A.groupby("run_date")}}
    P = pd.read_csv(ROOT / "data/derived/live/2026-12-04/paper_trades.csv")
    P = P[P["action"] == "open"].rename(columns={"unit_cost": "cost_sale", "unit_cost_ask": "cost_ask"})
    P4 = book(P[["run_date", "dataiq_event_id", "artist", "event_name", "event_date", "pred_change_pct", "p_beat_hurdle", "cost_sale", "cost_ask"]], marks, TODAY)
    F["A_published_4dec_book"] = {"ask_basis": summ(P4, "pnl_ask"), "sale_basis": summ(P4, "pnl_sale")}
    F["A_rows"] = B.assign(ret_ask_pct=100 * B["pnl_ask"] / N, ret_sale_pct=100 * B["pnl_sale"] / N)[
        keep + ["ref_sale_price_7d", "ref_sale_q10_7d", "ret_ask_pct", "ret_sale_pct"]].round(3).to_dict("records")
    F["A_4dec_rows"] = P4.assign(ret_ask_pct=100 * P4["pnl_ask"] / N, ret_sale_pct=100 * P4["pnl_sale"] / N)[
        ["artist", "event_date", "cost_ask", "ref_sale_q10_7d", "ret_ask_pct", "ret_sale_pct"]].round(3).to_dict("records")
    # ---- Part B
    Bm = B.dropna(subset=["pnl_ask"])
    F["B_live"] = {"n": int(len(Bm)),
                   "spearman_pred_vs_ask_pnl": round(Bm["pred_change_pct"].corr(Bm["pnl_ask"], method="spearman"), 3) if len(Bm) > 3 else None,
                   "spearman_pbeat_vs_ask_pnl": round(Bm["p_beat_hurdle"].corr(Bm["pnl_ask"], method="spearman"), 3) if len(Bm) > 3 else None}
    W = pd.read_parquet(D8 / "predictions_h7.parquet")
    W = W[np.isfinite(W["p_A2"]) & np.isfinite(W["y"])]
    rho, top, bot = [], [], []
    for _, g in W.groupby("day"):
        g = g[g["p_A2"] >= g["p_A2"].quantile(0.8)]
        if len(g) < 10:
            continue
        rho.append(g["p_A2"].corr(g["y"], method="spearman"))
        h = g["p_A2"] >= g["p_A2"].median()
        top.append(g.loc[h, "y"].mean()); bot.append(g.loc[~h, "y"].mean())
    rho = np.array(rho)
    F["B_walk_forward_top_fifth"] = {"origins": int(len(rho)), "mean_spearman": round(float(np.nanmean(rho)), 3),
                                     "share_origins_positive": round(float(np.nanmean(rho > 0)), 2),
                                     "top_half_mean_pct": round(100 * np.expm1(np.mean(top)), 2),
                                     "bottom_half_mean_pct": round(100 * np.expm1(np.mean(bot)), 2)}
    F["B_supported"] = bool(F["B_walk_forward_top_fifth"]["share_origins_positive"] >= 0.70 and (F["B_live"]["spearman_pred_vs_ask_pnl"] or 0) > 0)
    # ---- Part C: walk-forward positions at the ask (as E-1203, net of 7.5%)
    s = dataiq.sales(); s = s[s["price_per_ticket"] > 0].copy()
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    H = dataiq.history().set_index(["event_id", "date"])
    H["sg_get_in"] = H["sg_get_in"].where(H["sg_get_in"] > 0)
    D = pd.read_parquet(D8 / "positions.parquet")

    def trade(ev, t0, t1):
        b = H["sg_get_in"].get((ev, t0 - DAY), np.nan)
        w = s[(s["event_id"] == ev) & (s["d"] >= t1 - 7 * DAY) & (s["d"] < t1)]["price_per_ticket"]
        return (w.quantile(0.10) / b - 1 - 0.075) if len(w) >= 5 and b > 0 else np.nan
    D["ask_1w"] = [trade(r.event_id, r.t0, r.t0 + 7 * DAY) for r in D.itertuples()]
    D["ask_rule"] = [trade(r.event_id, r.t0, r.t1) for r in D.itertuples()]
    wks = D["t0"].dt.to_period("W").astype(str).values
    F["C_kelly"] = {"walk_forward_ask_fixed_1w": kelly(D["ask_1w"].values, wks),
                    "walk_forward_ask_exit_rule": kelly(D["ask_rule"].values, wks),
                    "walk_forward_sale_basis_1w_for_reference": kelly(D["net_1w"].values, wks),
                    "live_portfolio_ask": kelly((Bm["pnl_ask"] / N).values, Bm["run_date"].values)}
    same_week_artists = D.groupby(D["t0"].dt.to_period("W"))["event_id"].size()
    F["C_concurrency"] = {"max_positions_open_same_week_start": int(same_week_artists.max()),
                          "median_positions_per_week": float(same_week_artists.median())}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "portfolio_facts.json").write_text(json.dumps(F, indent=1, default=str))
    print(json.dumps({k: v for k, v in F.items() if not k.endswith("_rows")}, indent=1, default=str))


if __name__ == "__main__":
    main()
