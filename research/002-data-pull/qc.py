"""Stage 1 quality control on a snapshot. Coverage, keys, gaps, units: no price relationships.

Run from the repo root:  .venv\\Scripts\\python research\\002-data-pull\\qc.py 2026-11-29
Writes research/002-data-pull/outputs/<date>/qc_facts.json and prints a readable summary.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path("research/002-data-pull/outputs")


def q(s: pd.Series, ps=(0.1, 0.25, 0.5, 0.75, 0.9)) -> dict:
    s = s.dropna()
    return {f"p{int(p * 100)}": round(float(s.quantile(p)), 1) for p in ps} if len(s) else {}


def rng(s: pd.Series) -> list:
    s = s.dropna()
    return [str(s.min())[:10], str(s.max())[:10]] if len(s) else [None, None]


def share(mask: pd.Series) -> float:
    return round(float(mask.mean()), 3) if len(mask) else float("nan")


def main(date: str) -> None:
    raw = Path("data/raw") / date
    r = lambda t, cols=None: pd.read_parquet(raw / f"{t}.parquet", columns=cols)
    F: dict = {"snapshot": date}

    # --- Events and venues -------------------------------------------------
    ev = r("events")
    ve = r("venues")
    snap_ts = pd.Timestamp(date, tz="UTC") + pd.Timedelta(hours=18)
    ev = ev.merge(ve[["id", "country", "capacity"]].rename(columns={"id": "venue_id"}), on="venue_id", how="left")
    F["events"] = {
        "rows": len(ev), "event_date_range": rng(ev["event_date"]),
        "share_with_performer": share(ev["performer_id"].notna()),
        "status": ev["status"].value_counts().to_dict(),
        "currency": ev["currency"].fillna("none").value_counts().to_dict(),
        "country": ev["country"].fillna("none").value_counts().to_dict(),
        "past_but_status_onsale": int(((ev["event_date"] < snap_ts) & (ev["status"] == "onsale")).sum()),
        "duplicate_performer_venue_date": int(ev.dropna(subset=["performer_id"]).duplicated(["performer_id", "venue_id", "event_date"]).sum()),
        "share_with_timezone": share(ev["timezone"].notna()),
        "share_with_face_range": share(ev["price_min"].notna()),
    }
    F["venues"] = {"rows": len(ve), "share_with_capacity": share(ve["capacity"].notna()),
                   "capacity_source": ve["capacity_source"].fillna("none").value_counts().to_dict()}

    # --- Ticker daily series (the price target) ----------------------------
    ts = r("ticker_series_daily")
    F["ticker_series_daily"] = {"rows": len(ts), "by_source": ts["source"].value_counts().to_dict(),
                                "share_event_id_null": share(ts["event_id"].isna()),
                                "duplicate_keys": int(ts.duplicated(["ticker_event_id", "source", "day"]).sum())}
    vs = ts[ts["source"] == "vs"].copy()
    vs["day"] = pd.to_datetime(vs["day"])
    vs["fetched_day"] = vs["fetched_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    vs["mode"] = np.where(vs["day"] < vs["fetched_day"] - pd.Timedelta(days=1), "backfill", "live")
    vs = vs.sort_values(["ticker_event_id", "day"])
    vs["dlog_median"] = np.log(vs["median"]).groupby(vs["ticker_event_id"]).diff()
    vs["gap_days"] = vs.groupby("ticker_event_id")["day"].diff().dt.days
    per_ev = vs.groupby("ticker_event_id").agg(first=("day", "min"), last=("day", "max"), n=("day", "size"), event_id=("event_id", "first"))
    per_ev["span_days"] = (per_ev["last"] - per_ev["first"]).dt.days + 1
    ev_dates = ev.set_index("id")["event_date"].dt.tz_convert("UTC").dt.tz_localize(None).dt.normalize()
    per_ev["dts_first"] = (per_ev["event_id"].map(ev_dates) - per_ev["first"]).dt.days
    first_live = vs.loc[vs["mode"] == "live", "day"].min()
    F["vs_series"] = {
        "events": int(vs["ticker_event_id"].nunique()), "day_range": rng(vs["day"]),
        "rows_by_mode": vs["mode"].value_counts().to_dict(),
        "first_live_day": str(first_live)[:10],
        "zero_change_share_by_mode": {m: share(g["dlog_median"].dropna() == 0) for m, g in vs.groupby("mode")},
        "share_days_missing_inside_series": share(vs["gap_days"].dropna() > 1),
        "series_span_days": q(per_ev["span_days"]),
        "days_to_show_at_first_price": q(per_ev["dts_first"]),
        "events_first_price_over_90d_out": int((per_ev["dts_first"] > 90).sum()),
        "events_finished_by_snapshot": int((per_ev["event_id"].map(ev_dates) < pd.Timestamp(date)).sum()),
        "currency": vs["currency"].value_counts().to_dict(),
        "share_all_in_below_before_fee": share((vs["median_aip"] < vs["median"]).dropna()),
        "rows_per_month": vs.groupby(vs["day"].dt.to_period("M")).size().astype(int).rename(str).to_dict(),
    }

    # --- Horizon feasibility (brief 3.3): weekly origins with a realized target ---
    # Origins: each Monday an event has a price. Target: a price within 1 day of origin + h.
    # Counts only; no price changes are computed.
    have = set(zip(vs["ticker_event_id"], vs["day"]))
    country = vs["event_id"].map(ev.set_index("id")["country"])
    orig = vs.loc[vs["day"].dt.dayofweek == 0, ["ticker_event_id", "day"]].assign(country=country)
    feas = {}
    for h in (7, 30):
        ok = [any((e, d + pd.Timedelta(days=h + k)) in have for k in (-1, 0, 1))
              for e, d in zip(orig["ticker_event_id"], orig["day"])]
        o = orig[np.array(ok, dtype=bool)]
        for c, g in [("all", o)] + list(o.groupby("country")):
            feas[f"{h}d/{c}"] = {"events": int(g["ticker_event_id"].nunique()), "origin_pairs": len(g),
                                 "origin_weeks": int(g["day"].nunique()), "origin_range": rng(g["day"]),
                                 "weeks_with_100plus_pairs": int((g.groupby("day").size() >= 100).sum())}
    F["horizon_feasibility"] = feas

    # --- Snapshots (AQ event-level prices live here) ------------------------
    sn = r("ticker_snapshots")
    F["ticker_snapshots"] = {"rows": len(sn), "fetched_range": rng(sn["fetched_at"]),
                             "events": int(sn["event_id"].nunique()),
                             "aq_get_in_from": rng(sn.loc[sn["aq_get_in"].notna(), "fetched_at"])[0],
                             "share_with_aq_get_in": share(sn["aq_get_in"].notna())}

    # --- Completed sales -----------------------------------------------------
    sa = r("ticker_sales")
    sa_dts = (sa["event_id"].map(ev.set_index("id")["event_date"]) - sa["sold_at"]).dt.days
    F["ticker_sales"] = {
        "rows": len(sa), "sold_range": rng(sa["sold_at"]), "events": int(sa["event_id"].nunique()),
        "marketplace": sa["marketplace"].value_counts().to_dict(),
        "duplicate_sale_id": int(sa["sale_id"].duplicated().sum()),
        "share_with_section": share(sa["section"].notna()), "share_with_row": share(sa["row"].notna()),
        "share_with_listed_at": share(sa["listed_at"].notna()),
        "days_to_show_at_sale": q(sa_dts),
        "hours_listed_to_sold": q((sa["sold_at"] - sa["listed_at"]).dt.total_seconds() / 3600),
    }

    # --- Section level -------------------------------------------------------
    ss = r("section_snapshots")
    secs = ss.groupby(["event_ref", "slot"])["section_key"].nunique()
    F["section_snapshots"] = {
        "rows": len(ss), "slot_range": rng(ss["slot"]), "events": int(ss["event_id"].nunique()),
        "sources": ss["source"].value_counts().to_dict(), "distinct_slots": int(ss["slot"].nunique()),
        "sections_per_event_read": q(secs), "share_with_row": share(ss["row"].notna()),
        "rows_per_day": ss.groupby(ss["slot"].dt.tz_convert("America/Toronto").dt.date).size().astype(int).rename(str).to_dict(),
    }
    sd = r("section_sales_daily")
    F["section_sales_daily"] = {"rows": len(sd), "day_range": rng(sd["day"]), "events": int(sd["event_id"].nunique())}
    F["section_map"] = {"rows": len(r("section_map"))}

    # --- AQ wholesale ----------------------------------------------------------
    ad = r("aq_listing_daily")
    al = r("aq_listings", ["listing_id", "event_id", "first_seen", "notes", "my_listing", "section", "row", "price", "currency"])
    ac = r("aq_listing_changes")
    unit = (ad.groupby(["event_id", "snapshot_date"])["price"].min().rename("aq_min").reset_index())
    sn_d = sn.dropna(subset=["aq_get_in"]).assign(snapshot_date=lambda d: d["fetched_at"].dt.tz_convert("America/Toronto").dt.date)
    sn_d = sn_d.groupby(["event_id", "snapshot_date"])["aq_get_in"].median().reset_index()
    unit["snapshot_date"] = pd.to_datetime(unit["snapshot_date"]).dt.date
    m = unit.merge(sn_d, on=["event_id", "snapshot_date"])
    F["aq"] = {
        "listing_daily_rows": len(ad), "listing_daily_range": rng(ad["snapshot_date"]),
        "events": int(ad["event_id"].nunique()), "listings": int(ad["listing_id"].nunique()),
        "listings_first_seen_range": rng(al["first_seen"]),
        "share_notes_nonempty": share(al["notes"].fillna("").str.strip() != ""),
        "share_my_listing": share(al["my_listing"].fillna(False).astype(bool)),
        "share_with_section": share(al["section"].notna()), "share_with_row": share(al["row"].notna()),
        "changes_rows": len(ac), "changes_range": rng(ac["observed_at"]), "change_kinds": ac["kind"].value_counts().to_dict(),
        "price_unit_check_ratio_min_listing_to_ticker_aq_get_in": q(m["aq_min"] / m["aq_get_in"]),
        "price_unit_check_pairs": len(m),
    }

    # --- Signals --------------------------------------------------------------
    sg = r("signals", ["source", "entity_type", "entity_id", "metric", "ts"])
    priced_perf = set(pd.read_csv("research/002-data-pull/sample_split.csv").query("unit == 'performer'")["unit_id"])
    sg_p = sg[(sg["entity_type"] == "performer")]
    by_metric = sg_p.groupby(["source", "metric"]).agg(rows=("ts", "size"), performers=("entity_id", "nunique"),
                                                       first=("ts", "min"), last=("ts", "max"))
    cov = sg_p[sg_p["entity_id"].isin(priced_perf)].groupby(["source", "metric"])["entity_id"].nunique()
    one_year = sg_p[sg_p["entity_id"].isin(priced_perf) & (sg_p["ts"] < pd.Timestamp(date, tz="UTC") - pd.Timedelta(days=365))]
    hist = one_year.groupby(["source", "metric"])["entity_id"].nunique()
    by_metric["priced_performers_covered"] = cov
    by_metric["priced_performers_with_1y_history"] = hist
    by_metric = by_metric.fillna(0)
    by_metric["first"] = by_metric["first"].astype(str).str[:10]
    by_metric["last"] = by_metric["last"].astype(str).str[:10]
    F["signals"] = {"rows": len(sg), "entity_types": sg["entity_type"].value_counts().to_dict(),
                    "priced_performers": len(priced_perf),
                    "by_metric": {f"{s}/{mt}": {k: (int(v) if isinstance(v, (int, float, np.integer, np.floating)) else v) for k, v in row.items()}
                                  for (s, mt), row in by_metric.iterrows()}}
    pt = r("performer_tiers")
    F["monitoring"] = {"performer_tiers_rows": len(pt), "tiers": pt["tier"].value_counts().to_dict(),
                       "favorites": len(r("favorite_artists")), "monitor_overrides": len(r("monitor_overrides")),
                       "priced_performers_in_performer_tiers": int(pd.Series(list(priced_perf)).isin(pt["performer_id"]).sum())}
    F["venue_calendar"] = {"spotted_rows": len(r("venue_cal_spotted")), "cal_events": len(r("venue_cal_events")),
                           "cal_venues": len(r("venue_cal_venues"))}

    out = OUT / date
    out.mkdir(parents=True, exist_ok=True)
    (out / "qc_facts.json").write_text(json.dumps(F, indent=2, default=str), encoding="utf-8")
    print(json.dumps(F, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1])
