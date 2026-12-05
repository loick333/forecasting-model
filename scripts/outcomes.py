"""Realized outcomes for a scoring run (TRACK screen; D-065). Same definition as the target and pred_change_pct:
the same-seats (section x marketplace) change in mean log sale price, sales knowable before the run date in
[t - 7, t) against all sales in [t, t + 7) at 1w (at least 5 matched sales each side) or [t, t + 1) at 1d (at least 3).
Written only once the window has closed in the data; "provisional" until 21 days after the window (about 10% of sales
reach DataIQ more than 18 days late), then "final". Reads sales after the 2026-11-29 cutoff: allowed because HO-001 is
watched by Loick's decision (D-064, D-065); nothing here feeds an estimate.
Usage: python -m scripts.outcomes <run_dir> [<dataiq pull dir> ...]"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import dataiq  # noqa: E402

DAY = pd.Timedelta(days=1)
spec = importlib.util.spec_from_file_location("b7", ROOT / "research/007-sales-target/build.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)


def main(run_dir: Path, pulls: list) -> None:
    run = json.loads((run_dir / "run.json").read_text())
    t = pd.Timestamp(run["run_date"])
    S = pd.read_csv(run_dir / "shows.csv")
    s = pd.concat([dataiq.sales(pull=p, cutoff=None) for p in pulls]).drop_duplicates("id")
    s = s[s["price_per_ticket"] > 0].copy()
    s["lp"] = np.log(s["price_per_ticket"])
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    s["ins"] = s["inserted_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None)
    s["section"] = s["section"].astype(str).str.strip().str.upper()
    data_end = s["ins"].max()
    Bk = s[(s["ins"] < t) & (s["d"] >= t - 7 * DAY) & (s["d"] < t)]
    out = []
    for hz, h, minn in (("1w", 7, 5), ("1d", 1, 3)):
        end = t + h * DAY
        if data_end < end:
            print(f"{hz}: window [{t.date()}, {end.date()}) not closed in the data (data end {data_end}); not written")
            continue
        E = s[(s["d"] >= t) & (s["d"] < end)]
        ids = S.loc[S["horizon"] == hz, "dataiq_event_id"]
        y = B.change(Bk[Bk["event_id"].isin(ids)], E[E["event_id"].isin(ids)], ["event_id"], minn)
        n = E.groupby("event_id").size()
        final = data_end >= end + 21 * DAY
        out.append(pd.DataFrame({"run_date": run["run_date"], "dataiq_event_id": ids.values, "horizon": hz,
                                 "window_start": str(t.date()), "window_end_exclusive": str(end.date()),
                                 "realized_change_pct": (100 * np.expm1(y.reindex(ids))).round(4).values,
                                 "realizable": ids.isin(y.index).astype(int).values,
                                 "n_sales_after": n.reindex(ids).fillna(0).astype(int).values,
                                 "status": "final" if final else "provisional (late sales still arriving)",
                                 "data_end": str(data_end), "label": "forward test, frozen-v1 / rule-v1" if hz == "1w" else "informational"}))
    if out:
        O = pd.concat(out, ignore_index=True)
        O.to_csv(run_dir / "outcomes.csv", index=False)
        print(O.groupby("horizon").agg(rows=("realizable", "size"), realizable=("realizable", "sum"),
                                       median_realized=("realized_change_pct", "median")).to_string())


if __name__ == "__main__":
    pulls = [Path(p) for p in sys.argv[2:]] or [dataiq.PULL]
    main(Path(sys.argv[1]), pulls)
