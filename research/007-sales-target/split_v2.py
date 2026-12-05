"""007 draw 3: split DataIQ headliners into X2 (explore) and K2 (confirm), by the rule in PLAN.md (seed 20261206).
Output: research/007-sales-target/sample_split_v2.csv (unit, sample, stratum, reason). Deterministic."""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import dataiq  # noqa: E402
from src.panel import vivid_daily  # noqa: E402

SEED = 20261206
RAW = Path("data/raw/2026-11-29")
OUT = Path("research/007-sales-target/sample_split_v2.csv")
CORE = {"theeagles", "eagles", "pink", "ellalangley"}


def norm(x) -> str:
    return re.sub(r"[^a-z0-9]", "", str(x).lower().replace("&", "and"))


def seen_names() -> set:
    sp = pd.read_csv("research/002-data-pull/sample_split.csv")
    pf = pd.read_parquet(RAW / "performers.parquet").set_index("id")
    seen = {norm(n) for n in pf.loc[pf.index.intersection(sp["unit_id"]), "name"]}
    link = pd.read_parquet("data/derived/dataiq-2026-12-05/link.parquet")
    panel = set(vivid_daily(RAW)["event_id"])
    return seen | {norm(x) for x in link.loc[link["event_id"].isin(panel), "primary_performer"]}


def main() -> None:
    e = dataiq.events().set_index("id")
    s = dataiq.sales()
    s["unit"] = s["event_id"].map(e["primary_performer"]).map(norm)
    s["country"] = s["event_id"].map(e["country"])
    s = s[~s["unit"].isin(CORE) & (s["unit"] != "")]
    u = s.groupby("unit").agg(sales=("id", "size"), country=("country", lambda c: c.mode().iat[0])).reset_index().sort_values("unit")
    u["country"] = u["country"].where(u["country"].isin(["US", "CA"]), "other")
    seen = seen_names()
    u["fresh"] = ~u["unit"].isin(seen)
    f = u[u["fresh"]].copy()
    f["tercile"] = pd.qcut(f["sales"].rank(method="first"), 3, labels=["low", "mid", "high"]).astype(str)
    f["stratum"] = f["country"] + " / " + f["tercile"]
    rng = np.random.default_rng(SEED)
    f["sample"] = ""
    for st in sorted(f["stratum"].unique()):
        idx = f.index[f["stratum"] == st].to_numpy()
        perm = rng.permutation(idx)
        k = len(perm) // 2
        f.loc[perm[:k], "sample"] = "K"
        f.loc[perm[k:], "sample"] = "X"
    f["reason"] = "fresh"
    sn = u[~u["fresh"]].assign(sample="X", stratum="seen", reason="already studied (draws 1 and 2, or linked to a panel show)")
    out = pd.concat([f, sn])[["unit", "sample", "stratum", "sales", "reason"]].sort_values(["sample", "unit"])
    out.to_csv(OUT, index=False)
    print(out.groupby(["reason", "sample"]).agg(artists=("unit", "size"), sales=("sales", "sum")).to_string())
    print(out[out["reason"] == "fresh"].pivot_table(index="stratum", columns="sample", values="unit", aggfunc="size").to_string())


if __name__ == "__main__":
    main()
