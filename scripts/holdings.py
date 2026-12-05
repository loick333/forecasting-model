"""holdings.csv for a scoring run: the owner's open inventory lines with marks, P&L and rule-v1's hold/sell suggestion.
Contains the owner's book: written under data/ only, never committed (D-063). Read-only inventory from the company
snapshot (indy_inventories, explicit columns, no payment or buyer fields).
Link: inventory pos_event_id = AQ event id = DataIQ b2b_id (94 of 96 active lines on 2026-12-05).
Mark: the line's section past-week sale level (at least 3 knowable sales), else the show's past-week sale level.
Usage: python -m scripts.holdings <run_dir> <company snapshot dir>"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import dataiq, rules  # noqa: E402

DAY = pd.Timedelta(days=1)
FEE, FIN_MONTH = 0.068, 0.01
norm = lambda x: re.sub(r"[^A-Z0-9]", "", str(x).upper())


def main(run_dir: Path, snap: Path) -> None:
    run = json.loads((run_dir / "run.json").read_text())
    t = pd.Timestamp(run["run_date"])
    iv = pd.read_parquet(snap / "indy_inventories.parquet")
    iv = iv[(iv["status"] == "ACTIVE") & iv["deleted_at"].isna()].copy()
    for c in ("quantity", "total_cost", "unit_cost_average", "price", "face_value"):
        iv[c] = pd.to_numeric(iv[c].astype(str), errors="coerce")
    iv["purchase_date"] = pd.to_datetime(iv["purchase_date"], utc=True, errors="coerce").dt.tz_convert("America/Toronto").dt.tz_localize(None)
    iv = iv[iv["purchase_date"].isna() | (iv["purchase_date"] < t)]
    e = dataiq.events()
    b2b = e.dropna(subset=["b2b_id"]).drop_duplicates("b2b_id").set_index(e["b2b_id"].dropna().astype(str).drop_duplicates().values)
    iv["dataiq_event_id"] = iv["pos_event_id"].astype(str).map(b2b["id"])
    S = pd.read_csv(run_dir / "shows.csv")
    S = S[S["horizon"] == "1w"].set_index("dataiq_event_id")
    s = dataiq.sales(cutoff=None)
    s = s[(s["price_per_ticket"] > 0) & s["event_id"].isin(set(iv["dataiq_event_id"].dropna()))].copy()
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    s["ins"] = s["inserted_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None)
    K = s[(s["ins"] < t) & (s["d"] >= t - 7 * DAY) & (s["d"] < t)].assign(sec=lambda x: x["section"].map(norm), lp=lambda x: np.log(x["price_per_ticket"]))
    secm = K.groupby(["event_id", "sec"])["lp"].agg(["mean", "size"])
    out = []
    for r in iv.to_dict("records"):
        ev = r["dataiq_event_id"]
        key = (ev, norm(r["section"]))
        if isinstance(ev, str) and key in secm.index and secm.loc[key, "size"] >= 3:
            mark, basis = float(np.exp(secm.loc[key, "mean"])), "section past-week sale level"
        elif isinstance(ev, str) and ev in S.index and pd.notna(S.at[ev, "ref_sale_price_7d"]):
            mark, basis = float(S.at[ev, "ref_sale_price_7d"]), "show past-week sale level (section too thin)"
        else:
            mark, basis = np.nan, "no mark (no recent sales or not linked)"
        held = (t - r["purchase_date"]).days if pd.notna(r["purchase_date"]) else None
        row = S.loc[ev] if isinstance(ev, str) and ev in S.index else None
        dts = int(row["days_to_show"]) if row is not None else None
        ok = row is not None and row["inputs_missing"] == 0 and pd.notna(row["pred_change_pct"])
        pred = math.log1p(row["pred_change_pct"] / 100) if ok else None
        if held is None or dts is None:
            sug = rules.Exit("no_view", None, "not linked or no purchase date")
        else:
            sug = rules.exit_(held, dts, pred)
        qty, cost = r["quantity"], r["total_cost"]
        fin = cost * FIN_MONTH * (held or 0) / 30 if pd.notna(cost) else np.nan
        val_now = qty * mark * (1 - FEE) if pd.notna(mark) else np.nan
        out.append({"book": "real", "run_date": run["run_date"], "inventory_id": r["id"], "dataiq_event_id": ev,
                    "link_status": "b2b_id" if isinstance(ev, str) else "none",
                    "artist": row["artist"] if row is not None else None, "event_name": row["event_name"] if row is not None else None,
                    "event_date": row["event_date"] if row is not None else None, "section": r["section"], "row": r["row"],
                    "quantity": qty, "unit_cost": r["unit_cost_average"], "total_cost": cost, "list_price": r["price"],
                    "purchase_date": str(r["purchase_date"].date()) if pd.notna(r["purchase_date"]) else None, "days_held": held,
                    "days_to_show": dts, "mark": mark, "mark_basis": basis,
                    "value_sell_now": val_now, "unrealized_after_fee": val_now - cost - fin if pd.notna(val_now) else np.nan,
                    "pred_change_pct": row["pred_change_pct"] if ok else np.nan,
                    "value_hold_1w": val_now * math.exp(pred) - cost * FIN_MONTH * 7 / 30 if ok and pd.notna(val_now) else np.nan,
                    "suggestion": sug.suggestion, "next_check_in_days": sug.next_check_in_days, "reason_text": sug.reason,
                    "rule_version": rules.RULE_VERSION})
    H = pd.DataFrame(out)
    H.to_csv(run_dir / "holdings.csv", index=False)
    print(len(H), "lines;", H["suggestion"].value_counts().to_dict(), "; marked:", int(H["mark"].notna().sum()))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
