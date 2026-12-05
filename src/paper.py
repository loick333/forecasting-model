"""Paper book: the theoretical trades rule-v1 would make, booked like a real inventory (UI ARCHITECTURE v0.4 sec. 9, 11).
Opening: every 1w buy_candidate opens one line on its run date, notional 1,000 per line, at most one open line per show.
Exits: rules.exit_ at each run. A held show with no prediction at a weekly check is sold (closest to the test, where a
missing input gave a strongly negative prediction). Entry is recorded on two bases: the past week's sale price (the basis
of E-1195 to E-1202) and the show's cheapest SeatGeek ask (the basis of E-1203; the one a buyer actually pays).
Marks and P&L (shown, D-064): sale basis = show's past-week sale level vs unit_cost; ask basis = past-week 10th-percentile
sale (the cheap-seat level, as in E-1203) vs unit_cost_ask. Both after the 6.8% seller fee and 1% a month financing.
A show with fewer than 5 sales last week has no mark that day."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from src import rules

PAPER_VERSION = "paper-v2"
SELLER_FEE = 0.068
FIN_PER_MONTH = 0.01
NOTIONAL = 1000.0
LEDGER_COLS = ["run_date", "action", "inventory_id", "dataiq_event_id", "company_event_id", "artist", "event_name", "event_date",
               "section", "quantity", "unit_cost", "entry_basis", "unit_cost_ask", "pred_change_pct", "p_beat_hurdle",
               "outside_training_range", "reason", "days_held", "exit_price_sale", "exit_price_q10", "realized_pnl_sale_basis",
               "realized_pnl_ask_basis", "model_version", "rule_version", "paper_version"]


def pnl(qty, cost, mark, days):
    """Value after the seller fee, minus cost and financing on cost (pro rata, 30-day months)."""
    if not (pd.notna(qty) and pd.notna(cost) and pd.notna(mark)):
        return np.nan
    return qty * mark * (1 - SELLER_FEE) - qty * cost - qty * cost * FIN_PER_MONTH * days / 30


def marks(shows: pd.DataFrame) -> pd.DataFrame:
    w = shows[shows["horizon"] == "1w"].drop_duplicates("dataiq_event_id").set_index("dataiq_event_id")
    return w[["ref_sale_price_7d", "ref_sale_q10_7d"]] if "ref_sale_q10_7d" in w else w[["ref_sale_price_7d"]].assign(ref_sale_q10_7d=np.nan)


def step(book: pd.DataFrame, shows: pd.DataFrame, run_date: str, model_version: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """book: open lines (ledger 'open' rows still open). shows: today's shows.csv. Returns (new book, today's ledger rows)."""
    t = pd.Timestamp(run_date)
    w = shows[shows["horizon"] == "1w"].set_index("dataiq_event_id")
    rows, keep = [], []
    M = marks(shows)
    for ln in book.to_dict("records"):
        held = (t - pd.Timestamp(ln["opened_on"])).days
        dts = (pd.Timestamp(ln["event_date"]).normalize() - t).days
        pred = w["pred_change_pct"].get(ln["dataiq_event_id"], np.nan)
        ok = ln["dataiq_event_id"] in w.index and w.at[ln["dataiq_event_id"], "inputs_missing"] == 0 and pd.notna(pred)
        ex = rules.exit_(held, dts, math.log1p(pred / 100) if ok else None)
        if ex.suggestion == "no_view":  # at a check with no prediction: sell (see docstring)
            ex = rules.Exit("sell_now", None, "no prediction at this check")
        if ex.suggestion == "sell_now":
            ms = M["ref_sale_price_7d"].get(ln["dataiq_event_id"], np.nan)
            mq = M["ref_sale_q10_7d"].get(ln["dataiq_event_id"], np.nan)
            qa = NOTIONAL / ln["unit_cost_ask"] if pd.notna(ln.get("unit_cost_ask")) and ln["unit_cost_ask"] > 0 else np.nan
            rows.append({**{k: ln.get(k) for k in LEDGER_COLS}, "run_date": run_date, "action": "close",
                         "pred_change_pct": pred if ok else np.nan, "reason": ex.reason, "days_held": held,
                         "exit_price_sale": ms, "exit_price_q10": mq,
                         "realized_pnl_sale_basis": pnl(ln["quantity"], ln["unit_cost"], ms, held),
                         "realized_pnl_ask_basis": pnl(qa, ln["unit_cost_ask"], mq, held)})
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


def holdings_view(book: pd.DataFrame, shows: pd.DataFrame, run_date: str) -> pd.DataFrame:
    """Open lines in the holdings.csv columns, with marks and unrealized P&L on both bases."""
    if book.empty:
        return pd.DataFrame()
    t = pd.Timestamp(run_date)
    M = marks(shows)
    days = np.array([(t - pd.Timestamp(d)).days for d in book["opened_on"]])
    ms = book["dataiq_event_id"].map(M["ref_sale_price_7d"]).values
    mq = book["dataiq_event_id"].map(M["ref_sale_q10_7d"]).values
    qa = np.where(book["unit_cost_ask"] > 0, NOTIONAL / book["unit_cost_ask"], np.nan)
    return pd.DataFrame({"book": "paper", "inventory_id": book["inventory_id"], "dataiq_event_id": book["dataiq_event_id"],
                         "company_event_id": book["company_event_id"], "artist": book["artist"], "event_name": book["event_name"],
                         "event_date": book["event_date"], "section": book["section"], "quantity": book["quantity"],
                         "unit_cost": book["unit_cost"], "unit_cost_ask": book["unit_cost_ask"], "opened_on": book["opened_on"],
                         "days_held": days, "mark": ms,
                         "unrealized_after_fee": [pnl(a, b, c, d) for a, b, c, d in zip(book["quantity"], book["unit_cost"], ms, days)],
                         "mark_ask_basis": mq,
                         "unrealized_after_fee_ask_basis": [pnl(a, b, c, d) for a, b, c, d in zip(qa, book["unit_cost_ask"], mq, days)],
                         "mark_status": np.where(np.isnan(ms), "no mark today (fewer than 5 sales last week)", "past-week sale level"),
                         "pred_change_pct": book["last_pred_change_pct"], "suggestion": "hold",
                         "next_check_in_days": book["next_check_in_days"], "reason_text": book["exit_reason"]})
