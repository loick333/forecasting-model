"""006 Part A: the sale-price check (D-055), exactly as pre-specified in research/006-data-v2/PLAN.md.
Trial IDs E-1039 onward: 3 marks x 2 horizons x 2 halves (X primary, K check) = 12 rows.
Output: research/006-data-v2/outputs/sale_mark.json (deterministic)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.panel import vivid_daily  # noqa: E402
from src.targets import event_frame  # noqa: E402

RAW = Path("data/raw/2026-11-29")
OUT = Path("research/006-data-v2/outputs"); OUT.mkdir(parents=True, exist_ok=True)
CUTOFF = pd.Timestamp("2026-11-29")
MIN_SALES, WIN = 5, 3
MARKS = {"median_ask": "median", "p25_ask": "p25", "cheapest_ask": "floor"}

sa = pd.read_parquet(RAW / "ticker_sales.parquet")
sa = sa[(sa["marketplace"] == "vs") & sa["price"].gt(0)].copy()
sa["day"] = sa["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
sa = sa[sa["day"] <= CUTOFF]

# sale price index: median per-ticket price over the 3 days ending on t (each sale counted once, quantity ignored)
days = pd.date_range(sa["day"].min(), CUTOFF)
rows = []
for e, g in sa.groupby("event_id"):
    p = g.set_index("day")["price"].sort_index()
    for t in days[(days >= p.index.min()) & (days <= p.index.max() + pd.Timedelta(days=WIN - 1))]:
        w = p[(p.index > t - pd.Timedelta(days=WIN)) & (p.index <= t)]
        if len(w) >= MIN_SALES:
            rows.append((e, t, float(w.median()), len(w)))
S = pd.DataFrame(rows, columns=["event_id", "day", "sale_idx", "n_sales"])

P = vivid_daily(RAW)
P = P[P["day"] <= CUTOFF][["event_id", "day", "origin", *MARKS.values()]]
ev = event_frame(RAW)[["event_id", "performer_id", "sample"]]
X = S.merge(P, on=["event_id", "day"], how="inner").merge(ev, on="event_id", how="left")


def pairs(h):
    a = X.copy(); b = X.copy(); b["day"] = b["day"] - pd.Timedelta(days=h)
    m = a.merge(b, on=["event_id", "day"], suffixes=("_0", "_1"))
    m = m[m["origin_0"] == m["origin_1"]]  # never across a source switch (D-027)
    m["dS"] = np.log(m["sale_idx_1"] / m["sale_idx_0"])
    for k, c in MARKS.items():
        ok = (m[f"{c}_0"] > 0) & (m[f"{c}_1"] > 0)
        m[f"dA_{k}"] = np.where(ok, np.log(m[f"{c}_1"].where(ok) / m[f"{c}_0"].where(ok)), np.nan)
    return m.rename(columns={"performer_id_0": "performer_id", "sample_0": "sample"})


def metrics(d, k):
    d = d.dropna(subset=["dS", f"dA_{k}", "performer_id"])
    e = d["dS"] - d[f"dA_{k}"]
    fit = sm.OLS(d["dS"], sm.add_constant(d[f"dA_{k}"])).fit(cov_type="cluster", cov_kwds={"groups": d["performer_id"].astype(int)})
    return {"pairs": int(len(d)), "shows": int(d["event_id"].nunique()), "artists": int(d["performer_id"].nunique()),
            "rmse_mark": round(float(np.sqrt((e ** 2).mean())), 4), "rmse_no_change": round(float(np.sqrt((d["dS"] ** 2).mean())), 4),
            "beats_no_change": bool(np.sqrt((e ** 2).mean()) < np.sqrt((d["dS"] ** 2).mean())),
            "pearson": round(float(d["dS"].corr(d[f"dA_{k}"])), 3), "spearman": round(float(d["dS"].corr(d[f"dA_{k}"], method="spearman")), 3),
            "slope": round(float(fit.params.iloc[1]), 3), "slope_se_artist": round(float(fit.bse.iloc[1]), 3),
            "share_mark_unchanged": round(float((d[f"dA_{k}"] == 0).mean()), 3)}


res, trial = {}, 1039
for h in (7, 14):
    m = pairs(h)
    for half in ("X", "K"):
        for k in MARKS:
            res[f"h{h}/{half}/{k}"] = {"trial": f"E-{trial}", **metrics(m[m["sample"] == half], k)}
            trial += 1
res["_inputs"] = {"vivid_sales_used": int(len(sa)), "sale_index_rows": int(len(S)), "rows_with_ask": int(len(X)),
                  "min_sales_per_window": MIN_SALES, "window_days": WIN, "cutoff": str(CUTOFF.date())}
(OUT / "sale_mark.json").write_text(json.dumps(res, indent=1))
tab = pd.DataFrame({k: v for k, v in res.items() if not k.startswith("_")}).T
print(tab[["trial", "pairs", "shows", "artists", "rmse_mark", "rmse_no_change", "beats_no_change", "pearson", "slope", "slope_se_artist", "share_mark_unchanged"]].to_string())
print(res["_inputs"])
