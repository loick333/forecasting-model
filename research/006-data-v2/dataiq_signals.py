"""006 Part C: DataIQ candidate signals N1 to N3, exactly as specified in PLAN.md (commit 99240c3).
Stage 2: mean weekly IC on X (as in 003). Stage 3: one_test headline and raw on K only (data-found standard).
Outputs: research/006-data-v2/outputs/dataiq_signals.json and dataiq_tests.csv (deterministic)."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


H = load("hypothesis_tests", "research/004-hypothesis-tests/hypothesis_tests.py")
E = load("explore", "research/003-signal-identification/explore.py")
RAW = Path("data/raw/2026-11-29")
OUT = Path("research/006-data-v2/outputs"); OUT.mkdir(parents=True, exist_ok=True)
DER = Path("data/derived/dataiq-2026-12-05")
EXPECTED = {"N1": "+", "N2": "+", "N3": "+"}
TRIAL0 = 1051


def covered(path):
    out = set()
    for line in (dataiq.PULL / "calls.jsonl").open(encoding="utf-8"):
        r = json.loads(line)
        if r["path"] == path and r["status"] == 200 and r.get("body") and r["body"].get("event_id"):
            out.update(r["body"]["event_id"])
    return out


M, ev, keep, P = H.build(RAW)
link = pd.read_parquet(DER / "link.parquet")[["event_id", "dq_id"]]
M = M.merge(link, on="event_id", how="left")
F = {"rows_stage3_frame": int(len(M)), "rows_linked": int(M["dq_id"].notna().sum()),
     "shows_linked": int(M.loc[M["dq_id"].notna(), "event_id"].nunique())}

# N1, N2: DataIQ row dated t - 1 against Vivid cheapest ask on t - 1 (any panel source)
hist = dataiq.history()  # rows after 2026-11-29 already removed
hist = hist.assign(day=hist["date"] + pd.Timedelta(days=1))[["event_id", "day", "sg_get_in", "tn_get_in"]].rename(columns={"event_id": "dq_id"})
vprev = P[["event_id", "day", "floor"]].assign(day=lambda q: q["day"] + pd.Timedelta(days=1)).rename(columns={"floor": "vs_floor_prev"})
M = M.merge(hist, on=["dq_id", "day"], how="left").merge(vprev, on=["event_id", "day"], how="left")
for n, c in (("N1", "sg_get_in"), ("N2", "tn_get_in")):
    ok = (M[c] > 0) & (M["vs_floor_prev"] > 0)
    M[n] = np.where(ok, np.log(M[c].where(ok)) - np.log(M["vs_floor_prev"].where(ok)), np.nan)

# N3: DataIQ sales inserted in the 7 days before day t (00:00 Toronto), shows whose sales were pulled only
sl = dataiq.sales()
pulled = covered("/v1/sales")
sl = sl[sl["event_id"].isin(pulled)]
ins = sl["inserted_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None)
counts = {}
o = M.loc[M["dq_id"].isin(pulled), ["dq_id", "day"]].drop_duplicates()
by = {k: np.sort(v.values) for k, v in ins.groupby(sl["event_id"])}
for d, t in zip(o["dq_id"], o["day"]):
    a = by.get(d, np.array([], dtype="datetime64[ns]"))
    counts[(d, t)] = int(np.searchsorted(a, np.datetime64(t)) - np.searchsorted(a, np.datetime64(t - pd.Timedelta(days=7))))
M["N3"] = [np.log1p(counts[(d, t)]) if (d, t) in counts else np.nan for d, t in zip(M["dq_id"], M["day"])]
M = M.replace([np.inf, -np.inf], np.nan)
F["coverage"] = {n: {"rows": int(M[n].notna().sum()), "shows": int(M.loc[M[n].notna(), "event_id"].nunique()),
                     "artists": int(M.loc[M[n].notna(), "performer_id"].nunique()),
                     "by_sample": M.loc[M[n].notna()].groupby("sample")["performer_id"].nunique().astype(int).to_dict()} for n in EXPECTED}

# Stage 2: X only, mean weekly IC with the lifecycle-adjusted change (as 003)
M["y_adj"] = M["y"] - M.groupby(["h", "bucket", "tier"], observed=True)["y"].transform("mean")
F["stage2_X"] = {f"{n}/h{h}": E.ic_stats(M[(M["h"] == h) & (M["sample"] == "X")], n, "y_adj", h) for n in EXPECTED for h in (1, 7, 14)}

# Stage 3: K only, data-found standard
rows, trial = [], TRIAL0
for n in EXPECTED:
    for h in (1, 7, 14):
        for v in ("headline", "raw"):
            r = H.one_test(M, n, h, "K", v) or {}
            rows.append({"trial": f"E-{trial}", "signal": n, "h": h, "variant": v, "expected": EXPECTED[n], **r}); trial += 1
T = pd.DataFrame(rows)
if "t" in T:
    T["passes_data_found"] = (T["variant"] == "headline") & (T["status"] == "ok") & (T["t"].abs() >= 3) & \
        [H.sign_ok(b, EXPECTED[s]) if pd.notna(b) else False for b, s in zip(T.get("beta"), T["signal"])] & (T["effect_points"].abs() >= 0.25)
T.to_csv(OUT / "dataiq_tests.csv", index=False)
F["trials"] = f"E-{TRIAL0} to E-{trial - 1}"
(OUT / "dataiq_signals.json").write_text(json.dumps(F, indent=1, default=str))
print(json.dumps({k: F[k] for k in ("rows_linked", "shows_linked", "coverage")}, indent=1))
cols = [c for c in ["trial", "signal", "h", "variant", "status", "n", "artists", "effect_points", "t", "p", "passes_data_found"] if c in T]
print(T[cols].to_string())
print({k: (v.get("mean_ic"), v.get("t_ratio"), v.get("weeks")) for k, v in F["stage2_X"].items()})
