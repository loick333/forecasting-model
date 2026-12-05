"""Paper book: the theoretical trades rule-v1 would make, booked like a real inventory (UI ARCHITECTURE v0.4 sec. 9, 11).
Opening: every 1w buy_candidate opens one line on its run date, notional 1,000 per line, at most one open line per show.
Exits: rules.exit_ at each run. A held show with no prediction at a weekly check is sold (closest to the test, where a
missing input gave a strongly negative prediction). Entry is recorded on two bases: the past week's sale price (the basis
of E-1195 to E-1202) and the show's cheapest SeatGeek ask (the basis of E-1203; the one a buyer actually pays).
After 2026-11-29, marks and P&L are holdout outcomes and stay hidden until G6."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from src import rules

PAPER_VERSION = "paper-v1"
NOTIONAL = 1000.0
LEDGER_COLS = ["run_date", "action", "inventory_id", "dataiq_event_id", "company_event_id", "artist", "event_name", "event_date",
               "section", "quantity", "unit_cost", "entry_basis", "unit_cost_ask", "pred_change_pct", "p_beat_hurdle",
               "outside_training_range", "reason", "model_version", "rule_version", "paper_version"]


def step(book: pd.DataFrame, shows: pd.DataFrame, run_date: str, model_version: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """book: open lines (ledger 'open' rows still open). shows: today's shows.csv. Returns (new book, today's ledger rows)."""
    t = pd.Timestamp(run_date)
    w = shows[shows["horizon"] == "1w"].set_index("dataiq_event_id")
    rows, keep = [], []
    for ln in book.to_dict("records"):
        held = (t - pd.Timestamp(ln["opened_on"])).days
        dts = (pd.Timestamp(ln["event_date"]).normalize() - t).days
        pred = w["pred_change_pct"].get(ln["dataiq_event_id"], np.nan)
        ok = ln["dataiq_event_id"] in w.index and w.at[ln["dataiq_event_id"], "inputs_missing"] == 0 and pd.notna(pred)
        ex = rules.exit_(held, dts, math.log1p(pred / 100) if ok else None)
        if ex.suggestion == "no_view":  # at a check with no prediction: sell (see docstring)
            ex = rules.Exit("sell_now", None, "no prediction at this check")
        if ex.suggestion == "sell_now":
            rows.append({**{k: ln.get(k) for k in LEDGER_COLS}, "run_date": run_date, "action": "close",
                         "pred_change_pct": pred if ok else np.nan, "reason": ex.reason})
        else:
            keep.append({**ln, "next_check_in_days": ex.next_check_in_days, "last_pred_change_pct": pred if ok else np.nan, "exit_reason": ex.reason})
    held_ids = {k["dataiq_event_id"] for k in keep}
    buys = shows[(shows["horizon"] == "1w") & (shows["suggestion"] == "buy_candidate") & ~shows["dataiq_event_id"].isin(held_ids)]
    for r in buys.to_dict("records"):
        cost = r["ref_sale_price_7d"]
        ln = {"run_date": run_date, "action": "open", "inventory_id": f"P-{run_date}-{r['dataiq_event_id']}",
              "dataiq_event_id": r["dataiq_event_id"], "company_event_id": r["company_event_id"], "artist": r["artist"],
              "event_name": r["event_name"], "event_date": r["event_date"], "section": "ALL (show level)",
              "quantity": round(NOTIONAL / cost, 4) if cost and cost > 0 else np.nan, "unit_cost": cost,
              "entry_basis": "ref_sale_price_7d", "unit_cost_ask": r["ask_get_in_sg"], "pred_change_pct": r["pred_change_pct"],
              "p_beat_hurdle": r["p_beat_hurdle"], "outside_training_range": r["outside_training_range"],
              "reason": r["reason_text"], "model_version": model_version, "rule_version": rules.RULE_VERSION, "paper_version": PAPER_VERSION}
        rows.append(ln)
        keep.append({**ln, "opened_on": run_date, "next_check_in_days": rules.CHECK_EVERY, "last_pred_change_pct": r["pred_change_pct"],
                     "exit_reason": "first week: the rule holds at least 7 days"})
    return pd.DataFrame(keep), pd.DataFrame(rows, columns=LEDGER_COLS)


def holdings_view(book: pd.DataFrame, run_date: str, hidden: bool) -> pd.DataFrame:
    """Open lines in the holdings.csv columns. Marks and P&L blank while hidden (holdout)."""
    if book.empty:
        return pd.DataFrame()
    t = pd.Timestamp(run_date)
    return pd.DataFrame({"book": "paper", "inventory_id": book["inventory_id"], "dataiq_event_id": book["dataiq_event_id"],
                         "company_event_id": book["company_event_id"], "artist": book["artist"], "event_name": book["event_name"],
                         "event_date": book["event_date"], "section": book["section"], "quantity": book["quantity"],
                         "unit_cost": book["unit_cost"], "unit_cost_ask": book["unit_cost_ask"], "opened_on": book["opened_on"],
                         "days_held": [(t - pd.Timestamp(d)).days for d in book["opened_on"]],
                         "mark": np.nan, "unrealized_after_fee": np.nan,
                         "mark_status": "hidden until G6 (holdout)" if hidden else "not computed",
                         "pred_change_pct": book["last_pred_change_pct"], "suggestion": "hold",
                         "next_check_in_days": book["next_check_in_days"], "reason_text": book["exit_reason"]})
