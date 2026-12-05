"""008 amendment 1, robustness after the test (not pre-registered; trials E-1201, E-1202):
1. Non-overlapping: drop a position opened while the same show is still held under the exit rule (threshold 0).
2. Market drift: for each measured holding, the same-seats change over the same dates for every other show measurable
   over [t0, t1] (equal-weighted mean), so the rule's gain can be read net of what holding any show earned."""
import importlib.util, json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("b7", ROOT / "research/007-sales-target/build.py"); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
DAY = pd.Timedelta(days=1); FEE = 0.075
e, s, _ = B.load()
D = pd.read_parquet("data/derived/008/positions.parquet").sort_values(["t0", "event_id"]).reset_index(drop=True)
held, keep = {}, []
for r in D.itertuples():
    keep.append(r.t0 >= held.get(r.event_id, pd.Timestamp.min))
    if keep[-1]:
        held[r.event_id] = r.t1
D["non_overlap"] = keep
mk, mk1 = [], []
for r in D.itertuples():
    K = s[(s["ins"] < r.t0) & (s["d"] >= r.t0 - 7 * DAY) & (s["d"] < r.t0)]
    c = B.change(K, s[(s["d"] >= r.t1 - 7 * DAY) & (s["d"] < r.t1)], ["event_id"], 5).drop(r.event_id, errors="ignore")
    c1 = B.change(K, s[(s["d"] >= r.t0) & (s["d"] < r.t0 + 7 * DAY)], ["event_id"], 5).drop(r.event_id, errors="ignore")
    mk.append(float(c.mean()) if len(c) else np.nan); mk1.append(float(c1.mean()) if len(c1) else np.nan)
D["mkt_rule"], D["mkt_1w"] = mk, mk1
D["y_1w"] = np.log1p(D["net_1w"] + FEE)
D["excess_rule"] = D["y_rule"] - D["mkt_rule"]; D["excess_1w"] = D["y_1w"] - D["mkt_1w"]
out = {}
for name, sub in (("all", D), ("non_overlapping", D[D["non_overlap"]])):
    ok = sub[sub["y_rule"].notna()]
    out[name] = {"positions": int(len(sub)), "measured": int(len(ok)),
                 "rule_median_net_pct": round(100 * float(ok["net_rule"].median()), 2), "rule_mean_net_pct": round(100 * float(ok["net_rule"].mean()), 2),
                 "fixed_1w_median_net_pct": round(100 * float(ok["net_1w"].median()), 2), "fixed_1w_mean_net_pct": round(100 * float(ok["net_1w"].mean()), 2),
                 "market_same_dates_rule_mean_pct": round(100 * float(np.expm1(ok["mkt_rule"]).mean()), 2),
                 "market_same_dates_1w_mean_pct": round(100 * float(np.expm1(ok["mkt_1w"]).mean()), 2),
                 "excess_rule_mean_pct": round(100 * float(ok["excess_rule"].mean()), 2), "excess_1w_mean_pct": round(100 * float(ok["excess_1w"].mean()), 2),
                 "excess_rule_median_pct": round(100 * float(ok["excess_rule"].median()), 2), "excess_1w_median_pct": round(100 * float(ok["excess_1w"].median()), 2),
                 "unmeasured_1w_net_mean_pct": round(100 * float(sub.loc[sub["y_rule"].isna(), "net_1w"].mean()), 2)}
Path("research/008-walk-forward/outputs/exit_robustness.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
