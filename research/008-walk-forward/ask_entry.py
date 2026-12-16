"""008 amendment 2, Part E (commit 3fbcdb6): the cheapest-seat trade paying the ask. Development data only.
Buy at the show's cheapest ask the day before entry; sell at the 10th percentile of the show's sales in the exit week.
Output: research/008-walk-forward/outputs/ask_entry_facts.json"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq  # noqa: E402

DAY = pd.Timedelta(days=1); FEE = 0.075; MINN = 5
D8, OUT = Path("data/derived/008"), Path("research/008-walk-forward/outputs")


def main() -> None:
    s = dataiq.sales()
    s = s[s["price_per_ticket"] > 0].copy()
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    H = dataiq.history().set_index(["event_id", "date"])
    for c in ("sg_get_in", "tn_get_in", "td_get_in"):
        H[c] = H[c].where(H[c] > 0)
    H["any_get_in"] = H[["sg_get_in", "tn_get_in", "td_get_in"]].min(axis=1)
    cache = {}

    def sell(t1, q):
        k = (t1, q)
        if k not in cache:
            w = s[(s["d"] >= t1 - 7 * DAY) & (s["d"] < t1)].groupby("event_id")["price_per_ticket"]
            cache[k] = w.quantile(q).where(w.size() >= MINN)
        return cache[k]

    def trade(ev, t0, t1, ask="sg_get_in", q=0.10):
        b = H[ask].reindex(pd.MultiIndex.from_arrays([pd.Index(ev), pd.Index([t0 - DAY] * len(ev))])).values
        x = sell(t1, q).reindex(ev).values
        return x / b - 1 - FEE

    D = pd.read_parquet(D8 / "positions.parquet")
    D["t1_1w"] = D["t0"] + 7 * DAY
    Y = pd.read_parquet(D8 / "everyday_h7.parquet")
    R = {}
    for label, t1c in (("fixed_1w", "t1_1w"), ("exit_rule", "t1")):
        res = {}
        for sens, ask, q in (("primary", "sg_get_in", 0.10), ("cheapest_any_marketplace", "any_get_in", 0.10), ("sell_at_25th_pct", "sg_get_in", 0.25)):
            pos = np.array([trade([r.event_id], r.t0, getattr(r, t1c), ask, q)[0] for r in D.itertuples()])
            base = []
            for r in D.itertuples():
                evs = Y.loc[Y["day"] == r.t0, "event_id"].tolist()
                b = trade(evs, r.t0, getattr(r, t1c), ask, q)
                b = b[np.isfinite(b)]
                base.append(b.mean() if len(b) >= 10 else np.nan)
            base = np.array(base)
            ok = np.isfinite(pos) & np.isfinite(base)
            diff = pos[ok] - base[ok]
            wk = pd.Series(diff).groupby(D.loc[ok, "t0"].dt.to_period("W").values)
            ws, wn = wk.sum().values, wk.size().values
            rng = np.random.default_rng(20261205)
            wins = [(ws[i].sum() / wn[i].sum()) > 0 for i in (rng.integers(len(ws), size=len(ws)) for _ in range(2000))]
            fp = pos[np.isfinite(pos)]
            res[sens] = {"positions": int(len(D)), "measured": int(len(fp)),
                         "median_net_pct": round(100 * float(np.median(fp)), 2), "mean_net_pct": round(100 * float(fp.mean()), 2),
                         "share_positive": round(float((fp > 0).mean()), 3),
                         "baseline_mean_net_pct": round(100 * float(np.nanmean(base[ok])), 2),
                         "mean_excess_vs_baseline_pct": round(100 * float(diff.mean()), 2), "median_excess_pct": round(100 * float(np.median(diff)), 2),
                         "boot_win_share": round(float(np.mean(wins)), 3), "paired": int(ok.sum())}
            if sens == "primary":
                res[sens]["E-1203_pays"] = bool(np.median(fp) > 0)
                res[sens]["E-1204_skill"] = bool(diff.mean() > 0 and np.mean(wins) >= 0.90)
        R[label] = res
    # for comparison: the same positions under the earlier same-seats sale-price measure
    R["earlier_sale_price_measure"] = {"fixed_1w_median_net_pct": round(100 * float(D["net_1w"].median()), 2),
                                       "exit_rule_median_net_pct": round(100 * float(D["net_rule"].median()), 2)}
    (OUT / "ask_entry_facts.json").write_text(json.dumps(R, indent=1))
    print(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
