"""006 Part B: Stage 1 facts for the DataIQ data (descriptive; only rows up to 2026-11-29 except where labelled).
Output: research/006-data-v2/outputs/stage1_facts.json (deterministic for a finished pull)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import dataiq  # noqa: E402
from src.panel import vivid_daily  # noqa: E402

RAW = Path("data/raw/2026-11-29")
OUT = Path("research/006-data-v2/outputs")
DER = Path("data/derived/dataiq-2026-12-05")
calls = pd.DataFrame([json.loads(l) for l in (dataiq.PULL / "calls.jsonl").open(encoding="utf-8")])
link = pd.read_parquet(DER / "link.parquet")
P = vivid_daily(RAW)
panel = set(P["event_id"])
h = dataiq.history(); s = dataiq.sales()
F = {"pull": {"calls": int(len(calls)), "status": calls["status"].value_counts().astype(int).to_dict(),
              "duplicate_requests_D056": int(calls.assign(k=calls["path"] + calls["params"].astype(str) + calls["body"].astype(str))["k"].duplicated().sum()),
              "first_call_utc": calls["ts"].min(), "last_call_utc": calls["ts"].max()},
     "link": json.loads((DER / "link_summary.json").read_text())}
lp = link[link["event_id"].isin(panel)]
hp = h[h["event_id"].isin(set(lp["dq_id"]))]
first = hp.groupby("event_id")["date"].min()
F["history_panel_shows"] = {"shows": int(hp["event_id"].nunique()), "of_linked_panel_shows": int(len(lp)),
                            "first_day_quantiles": {q: str(first.quantile(q).date()) for q in (0.1, 0.25, 0.5, 0.75, 0.9)},
                            "days_of_history_to_cutoff_median": int((dataiq.CUTOFF - first).dt.days.median()),
                            "share_rows_with_seatgeek": round(float(hp["sg_get_in"].notna().mean()), 3),
                            "share_rows_with_ticketnetwork": round(float(hp["tn_get_in"].notna().mean()), 3),
                            "share_rows_with_td": round(float(hp["td_get_in"].notna().mean()), 3)}
# Ticker's own Vivid history for the same shows, for comparison (first panel day)
pf = P[P["event_id"].isin(set(lp["event_id"]))].groupby("event_id")["day"].min()
F["history_panel_shows"]["ticker_first_day_median"] = str(pf.median().date())
lag = (s["inserted_at"] - s["sold_at"]).dt.total_seconds() / 60
F["sales"] = {"rows_to_cutoff": int(len(s)), "shows": int(s["event_id"].nunique()),
              "first_sale": str(s["sold_at"].min().date()),
              "insert_lag_minutes_quantiles": {q: round(float(lag.quantile(q)), 1) for q in (0.1, 0.5, 0.9, 0.99)},
              "by_marketplace_share": (s["exchange"].value_counts(normalize=True).head(10).round(3)).to_dict()}
# AQ (Automatiq B2B) sale prices against retail sale prices for the same show and zone (descriptive)
s["b2b"] = s["exchange"].str.contains("automatiq", case=False, na=False)
g = s.groupby(["event_id", "zone", "b2b"])["price_per_ticket"].agg(["median", "size"]).unstack("b2b")
g = g.dropna()
g = g[(g[("size", True)] >= 3) & (g[("size", False)] >= 3)]
r = g[("median", True)] / g[("median", False)]
F["aq_b2b_vs_retail_sales"] = {"show_zones": int(len(r)), "shows": int(r.index.get_level_values(0).nunique()),
                               "ratio_median": round(float(r.median()), 3), "ratio_quartiles": [round(float(r.quantile(q)), 3) for q in (0.25, 0.75)],
                               "share_b2b_cheaper": round(float((r < 1).mean()), 3),
                               "caveat": "per-ticket price; the fee basis of each marketplace's price in DataIQ is not documented (StubHub about before-fee, Vivid about 1.2x before-fee in the 2026-12-04 sample)"}
(OUT / "stage1_facts.json").write_text(json.dumps(F, indent=1, default=str))
print(json.dumps(F, indent=1, default=str))
