"""Stage 1 quality control on a snapshot. Coverage, keys, gaps, units: no price relationships.

Run from the repo root:  .venv\\Scripts\\python research\\002-data-pull\\qc.py 2026-11-29
Writes research/002-data-pull/outputs/<date>/qc_facts.json. Every number quoted in
WP-1 comes from this file. The only price changes computed are for the zero-change
(stickiness) check, a data-quality property.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.panel import LIVE_FROM, vivid_daily  # noqa: E402

OUT = Path("research/002-data-pull/outputs")
# Add-on products listed as separate events (D-028): multi-day passes and tickets, packages, suites.
# Plain "pass" is NOT matched: it hits real shows such as "DJ Cassidy's Pass The Mic Live!".
ADDON = r"package|hotel|\bvip\b|parking|upgrade|suite|reservation|day pass|\d[- ]day ticket|\d[- ]day pass|add-on|addon"
EMAIL_RE = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
DTS_BUCKETS = [-1, 3, 7, 14, 30, 60, 90, 180, 10_000]


def q(s, ps=(0.1, 0.25, 0.5, 0.75, 0.9)) -> dict:
    s = pd.Series(s).dropna()
    return {f"p{int(p * 100)}": round(float(s.quantile(p)), 2) for p in ps} if len(s) else {}


def rng(s) -> list:
    s = pd.Series(s).dropna()
    return [str(s.min())[:10], str(s.max())[:10]] if len(s) else [None, None]


def share(mask) -> float:
    mask = pd.Series(mask).dropna()
    return round(float(mask.mean()), 4) if len(mask) else float("nan")


def tier(cap) -> str:
    if pd.isna(cap):
        return "unknown"
    return "small" if cap < 5000 else ("medium" if cap <= 20000 else "large")


def main(date: str) -> None:
    raw = Path("data/raw") / date
    r = lambda t, cols=None: pd.read_parquet(raw / f"{t}.parquet", columns=cols)
    manifest = Path(f"docs/snapshots/{date}.md").read_text(encoding="utf-8")
    snap_ts = pd.Timestamp(manifest.split("**Server time of the snapshot:** ")[1].split("\n")[0])
    F: dict = {"snapshot": date, "snapshot_server_time_utc": str(snap_ts)}

    # --- Events and venues -------------------------------------------------
    ev = r("events")
    ve = r("venues")
    ev = ev.merge(ve[["id", "country", "capacity", "city"]].rename(columns={"id": "venue_id"}), on="venue_id", how="left")
    ev["local_date"] = [d.tz_convert(z).tz_localize(None).normalize() if pd.notna(d) and z else pd.NaT
                        for d, z in zip(ev["event_date"], ev["timezone"])]
    ev["started"] = ev["event_date"] < snap_ts
    ev["addon_name"] = ev["name"].fillna("").str.lower().str.contains(ADDON, regex=True)
    dup_key = ["performer_id", "venue_id", "event_date"]
    dups = ev.dropna(subset=["performer_id"])
    dups = dups[dups.duplicated(dup_key, keep=False)]

    P = vivid_daily(raw)
    priced = set(P["event_id"].dropna())
    ev["priced"] = ev["id"].isin(priced)
    pev = ev[ev["priced"]]
    pdups = dups[dups["id"].isin(priced)]
    groups_with_priced = dups[dups["id"].isin(priced)].groupby(dup_key, dropna=False).ngroups
    priced_per_group = dups.assign(pr=dups["id"].isin(priced)).groupby(dup_key, dropna=False)["pr"].sum()
    multi_priced_groups = priced_per_group[priced_per_group > 1].index
    in_multi = dups.set_index(dup_key).index.isin(multi_priced_groups)
    multi_rows = dups[in_multi & dups["id"].isin(priced)]
    F["events"] = {
        "rows": len(ev), "event_date_range": rng(ev["event_date"]),
        "share_with_performer": share(ev["performer_id"].notna()),
        "status": ev["status"].value_counts().to_dict(),
        "started_but_status_onsale": int((ev["started"] & (ev["status"] == "onsale")).sum()),
        "share_with_timezone": share(ev["timezone"].notna()),
        "share_with_face_range_all": share(ev["price_min"].notna()),
        "share_with_face_range_priced": share(pev["price_min"].notna()),
        "currency_null_share": share(ev["currency"].isna()),
        "duplicates": {
            "groups": int(dups.groupby(dup_key, dropna=False).ngroups), "rows": len(dups),
            "groups_with_addon_name": int(dups.groupby(dup_key, dropna=False)["addon_name"].any().sum()),
            "groups_containing_a_priced_event": int(groups_with_priced),
            "groups_with_more_than_one_priced_event": int((priced_per_group > 1).sum()),
            "priced_events_flagged_addon": int(pev["addon_name"].sum()),
            "priced_events_flagged_addon_names": sorted(pev.loc[pev["addon_name"], "name"].str[:60].tolist()),
            "multi_priced_group_names": sorted(multi_rows["name"].str[:60].tolist()),
        },
    }
    F["venues"] = {"rows": len(ve), "share_with_capacity": share(ve["capacity"].notna()),
                   "capacity_source": ve["capacity_source"].fillna("none").value_counts().to_dict()}

    # --- The Vivid daily panel ------------------------------------------------
    P = P.merge(ev[["id", "performer_id", "country", "event_date", "local_date", "capacity", "venue_id"]]
                .rename(columns={"id": "event_id"}), on="event_id", how="left")
    P["dts"] = (P["local_date"] - P["day"]).dt.days
    P = P.sort_values(["event_id", "day"])
    P["dlog_median"] = np.log(P["median"]).groupby(P["event_id"]).diff()
    P["gap_days"] = P.groupby("event_id")["day"].diff().dt.days
    per_ev = P.groupby("event_id").agg(first=("day", "min"), last=("day", "max"), n=("day", "size"),
                                       local_date=("local_date", "first"), country=("country", "first"),
                                       capacity=("capacity", "first"), venue_id=("venue_id", "first"))
    per_ev["span_days"] = (per_ev["last"] - per_ev["first"]).dt.days + 1
    per_ev["dts_first"] = (per_ev["local_date"] - per_ev["first"]).dt.days
    per_ev["tier"] = per_ev["capacity"].map(tier)

    s_rows = P[P["origin"] == "series"][["event_id", "day", "median"]]
    snaps = r("ticker_snapshots").dropna(subset=["vs_median"]).copy()
    snaps["day"] = snaps["fetched_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    last_snap = snaps.sort_values("fetched_at").groupby(["event_id", "day"])["vs_median"].last().reset_index()
    ov = last_snap.merge(s_rows, on=["event_id", "day"])
    sept = P["day"] >= "2026-09-01"
    P["prev_origin"] = P.groupby("event_id")["origin"].shift()
    stick = P.dropna(subset=["dlog_median"]).assign(bucket=lambda d: pd.cut(d["dts"], DTS_BUCKETS))
    same = stick[stick["origin"] == stick["prev_origin"]]
    live_same = same[(same["mode"] == "live") & (same["gap_days"] == 1)]  # consecutive days only
    snap_rows = P[P["origin"] == "snapshot"]
    asof_prev = (snap_rows["asof"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize() < snap_rows["day"])
    series_per_day_live = P[(P["origin"] == "series") & (P["day"] >= LIVE_FROM)].groupby("day").size()
    F["panel"] = {
        "rows": len(P), "events": int(P["event_id"].nunique()),
        "performers": int(P["performer_id"].nunique()),
        "rows_by_origin": P["origin"].value_counts().to_dict(),
        "events_only_in_snapshots": int(len(set(P.loc[P["origin"] == "snapshot", "event_id"]) - set(s_rows["event_id"]))),
        "rows_by_mode": P["mode"].value_counts().to_dict(), "live_from": str(LIVE_FROM)[:10],
        "day_range": rng(P["day"]), "share_rows_from_sep_2026": share(sept),
        "events_by_country": per_ev["country"].value_counts().to_dict(),
        "events_started_by_snapshot": int(ev.loc[ev["priced"], "started"].sum()),
        "series_span_days": q(per_ev["span_days"]), "series_span_days_max": int(per_ev["span_days"].max()),
        "series_events_per_day_from_live_from": [int(series_per_day_live.min()), int(series_per_day_live.max())],
        "snapshot_rows_with_asof_on_previous_day": share(asof_prev[snap_rows["asof"].notna()]),
        "days_to_show_at_first_price": q(per_ev["dts_first"]),
        "events_first_price_over_90d_out": int((per_ev["dts_first"] > 90).sum()),
        "share_days_missing_inside_series": share(P["gap_days"].dropna() > 1),
        "duplicate_event_days": int(P.duplicated(["event_id", "day"]).sum()),
        "share_all_in_below_before_fee": share((P["median_aip"] < P["median"])[P["median_aip"].notna()]),
        "overlap_series_vs_snapshot": {"event_days": len(ov), "share_exactly_equal": share(np.isclose(ov["vs_median"], ov["median"])),
                                        "abs_log_diff": q(np.abs(np.log(ov["vs_median"] / ov["median"])), (0.5, 0.9, 0.99))},
        "zero_change_share": {
            "by_mode": {m: share(g["dlog_median"] == 0) for m, g in stick.groupby("mode")},
            "by_mode_d006_definition_nov17": {m: share(g["dlog_median"] == 0) for m, g in stick.assign(
                m=np.where(stick["day"] >= "2026-11-17", "live", "backfill")).groupby("m")},
            "by_mode_within_days_to_show": {f"{b}": {m: [share(g2["dlog_median"] == 0), len(g2)] for m, g2 in g.groupby("mode")}
                                           for b, g in stick.groupby("bucket", observed=True)},
            "by_mode_and_origin": {f"{m}/{o}": [share(g["dlog_median"] == 0), len(g)] for (m, o), g in stick.groupby(["mode", "origin"])},
            "live_same_origin_within_days_to_show": {f"{b}": {o: [share(g2["dlog_median"] == 0), len(g2)] for o, g2 in g.groupby("origin")}
                                                     for b, g in live_same.groupby("bucket", observed=True)},
            "changes_crossing_an_origin_switch": int((stick["origin"] != stick["prev_origin"]).sum()),
            "changes_total": len(stick),
        },
        "share_whole_dollar_median": {o: share(g["median"] % 1 == 0) for o, g in P.groupby("origin")},
        "priced_events_without_event_date": int(per_ev["local_date"].isna().sum()),
        "rows_per_month": P.groupby(P["day"].dt.to_period("M")).size().astype(int).rename(str).to_dict(),
    }

    # --- Pre-show archive: long histories fetched shortly before the show ----
    s_full = r("ticker_series_daily", ["event_id", "source", "day", "fetched_at"])
    s_full = s_full[s_full["source"] == "vs"].assign(day=lambda d: pd.to_datetime(d["day"]))
    s_full["fetch_day"] = s_full["fetched_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    long_hist = s_full.groupby("event_id").apply(lambda g: bool(((g["fetch_day"] - g["day"]).dt.days > 61).any()), include_groups=False)
    played = per_ev[(per_ev["local_date"] >= "2026-11-17") & (per_ev["local_date"] <= "2026-11-29")].copy()
    played["long"] = played.index.map(long_hist).fillna(False).astype(bool)
    played["week"] = np.where(played["local_date"] <= "2026-11-22", "shows Nov 17-22", "shows Nov 23-29")
    early = s_full[s_full["day"] < "2026-09-01"]
    F["pre_show_archive"] = {
        "rows_dated_before_sep_2026": len(early), "events": int(early["event_id"].nunique()),
        "fetched_range": rng(early["fetched_at"]),
        "show_local_date_range": rng(ev.set_index("id").loc[early["event_id"].unique(), "local_date"]),
        "shows_with_long_history_by_week": {w: [int(g["long"].sum()), len(g)] for w, g in played.groupby("week")},
        "archived_events_rows_refetched_from_nov23": [int((s_full[s_full["event_id"].isin(early["event_id"].unique())]["fetch_day"] >= "2026-11-23").sum()),
                                                      int(s_full["event_id"].isin(early["event_id"].unique()).sum())],
    }

    # --- Horizon feasibility (brief 3.3), two readings ------------------------
    # A pair counts only if origin and target come from the same source (D-027: never
    # compute a change across a source switch). Counts only; no price changes computed.
    origin_of = dict(zip(zip(P["event_id"], P["day"]), P["origin"]))
    orig = P.loc[P["day"].dt.dayofweek == 0, ["event_id", "day", "country", "origin"]]
    feas = {}
    for h in (7, 30):
        status = []
        for e, d, o0 in zip(orig["event_id"], orig["day"], orig["origin"]):
            tgts = [origin_of[(e, d + pd.Timedelta(days=h + k))] for k in (0, -1, 1) if (e, d + pd.Timedelta(days=h + k)) in origin_of]
            status.append("none" if not tgts else ("same" if o0 in tgts else "cross"))
        status = np.array(status)
        o = orig[status == "same"]
        feas[f"{h}d/pairs_excluded_crossing_source"] = int((status == "cross").sum())
        for c, g in [("all", o)] + list(o.groupby("country")):
            per_week = g.groupby("day").size()
            dense = per_week[per_week >= 100].index
            # Embargo-testable dense weeks: a dense origin week with at least 4 earlier dense
            # weeks whose targets were realized by that origin (t + h <= T).
            testable = sum(1 for w in dense if sum(1 for d in dense if d + pd.Timedelta(days=h) <= w) >= 4)
            feas[f"{h}d/{c}"] = {
                "events": int(g["event_id"].nunique()), "origin_pairs": len(g),
                "realized_target_span_weeks": int(((g["day"].max() - g["day"].min()).days + h) // 7) if len(g) else 0,
                "origin_weeks": int(per_week.size),
                "weeks_with_50_100_150plus_pairs": [int((per_week >= t).sum()) for t in (50, 100, 150)],
                "weeks_with_100plus_pairs": int(len(dense)),
                "share_pairs_in_dense_weeks": share(g["day"].isin(dense)),
                "dense_weeks_testable_under_embargo": int(testable),
            }
    F["horizon_feasibility"] = feas

    # --- Event snapshots (AQ event-level, dollars) ------------------------------
    sn = r("ticker_snapshots")
    F["ticker_snapshots"] = {"rows": len(sn), "fetched_range": rng(sn["fetched_at"]), "events": int(sn["event_id"].nunique()),
                             "events_with_vs_median_per_day": snaps.groupby("day")["event_id"].nunique().rename(lambda d: str(d)[:10]).to_dict(),
                             "events_with_vs_median_per_day_from_live_from": [int(v) for v in snaps[snaps["day"] >= LIVE_FROM].groupby("day")["event_id"].nunique().agg(["min", "max"])],
                             "share_with_aq_get_in": share(sn["aq_get_in"].notna()),
                             "aq_get_in_median_dollars": float(sn["aq_get_in"].median())}

    # --- Completed sales ---------------------------------------------------------
    sa = r("ticker_sales")
    sa_dts = (sa["event_id"].map(ev.set_index("id")["event_date"]) - sa["sold_at"]).dt.days
    F["ticker_sales"] = {
        "rows": len(sa), "events": int(sa["event_id"].nunique()),
        "by_marketplace": {m: {"rows": len(g), "first": rng(g["sold_at"])[0]} for m, g in sa.groupby("marketplace")},
        "duplicate_sale_id": int(sa["sale_id"].duplicated().sum()),
        "share_with_section": share(sa["section"].notna()), "share_with_row": share(sa["row"].notna()),
        "share_with_listed_at": share(sa["listed_at"].notna()),
        "days_to_show_at_sale": q(sa_dts),
        "hours_listed_to_sold": q((sa["sold_at"] - sa["listed_at"]).dt.total_seconds() / 3600),
    }

    # --- Section level -------------------------------------------------------------
    ss = r("section_snapshots")
    F["section_snapshots"] = {
        "rows": len(ss), "slot_range_toronto": rng(ss["slot"].dt.tz_convert("America/Toronto")),
        "events": int(ss["event_id"].nunique()), "distinct_slots": int(ss["slot"].nunique()),
        "rows_by_source": ss["source"].value_counts().to_dict(),
        "price_median_by_source_dollars": ss.groupby("source")["price_median"].median().round(2).to_dict(),
        "sections_per_event_read": q(ss.groupby(["event_ref", "slot"])["section_key"].nunique()),
        "share_row_nonnull": share(ss["row"].notna()),
    }
    sd = r("section_sales_daily")
    F["section_sales_daily"] = {"rows": len(sd), "day_range": rng(sd["day"]), "events": int(sd["event_id"].nunique())}
    F["section_map"] = {"rows": len(r("section_map"))}

    # --- AQ wholesale (listing tables in cents) ---------------------------------------
    ad = r("aq_listing_daily")
    al = r("aq_listings", ["listing_id", "event_id", "first_seen", "notes", "my_listing", "section", "row", "price"])
    ac = r("aq_listing_changes")
    unit = ad.groupby(["event_id", "snapshot_date"])["price"].min().rename("aq_min").reset_index()
    unit["snapshot_date"] = pd.to_datetime(unit["snapshot_date"]).dt.date
    sn_d = sn.dropna(subset=["aq_get_in"]).assign(snapshot_date=lambda d: d["fetched_at"].dt.tz_convert("America/Toronto").dt.date)
    m = unit.merge(sn_d.groupby(["event_id", "snapshot_date"])["aq_get_in"].median().reset_index(), on=["event_id", "snapshot_date"])
    chg = ac[ac["kind"] == "changed"]
    F["aq"] = {
        "aq_listings_rows": len(al), "aq_listing_daily_rows": len(ad), "aq_listing_daily_distinct_listings": int(ad["listing_id"].nunique()),
        "listing_daily_range": rng(ad["snapshot_date"]), "events": int(ad["event_id"].nunique()),
        "share_notes_nonempty": share(al["notes"].fillna("").str.strip() != ""),
        "notes_redacted_on_server": int(al["notes"].fillna("").str.contains(r"\[email removed\]|\[phone removed\]", regex=True).sum()),
        "cent_magnitude_columns_median_raw": {c: float(v) for c, v in r("aq_listings", ["price", "retail_price", "face_value"]).median().items()},
        "aq_listing_changes_retail_price_median_raw": float(ac["retail_price"].median()),
        "share_my_listing": share(al["my_listing"].fillna(False).astype(bool)),
        "share_with_section": share(al["section"].notna()), "share_with_row": share(al["row"].notna()),
        "changes_rows": len(ac), "changes_range": rng(ac["observed_at"]), "change_kinds": ac["kind"].value_counts().to_dict(),
        "changed_rows_price_moved": int((chg["price"] != chg["prev_price"]).sum()),
        "changed_rows_quantity_moved": int((chg["quantity"] != chg["prev_quantity"]).sum()),
        "units": {
            "aq_listing_daily_min_over_ticker_aq_get_in": q(m["aq_min"] / m["aq_get_in"], (0.1, 0.5, 0.9)), "pairs": len(m),
            "aq_listings_price_median_raw": float(al["price"].median()),
            "aq_listing_changes_price_median_raw": float(ac["price"].median()),
            "ticker_snapshots_aq_get_in_median": float(sn["aq_get_in"].median()),
            "section_snapshots_aq_b2b_price_median": float(ss.loc[ss["source"] == "aq_b2b", "price_median"].median()),
        },
    }

    # --- Signals -------------------------------------------------------------------
    split = pd.read_csv("research/002-data-pull/sample_split.csv")
    priced_perf = set(split.query("unit == 'performer'")["unit_id"])
    sg = r("signals", ["source", "entity_type", "entity_id", "metric", "ts", "dimension"])
    sg_p = sg[sg["entity_type"] == "performer"]
    year_ago = pd.Timestamp(date, tz="UTC") - pd.Timedelta(days=365)
    rows = {}
    for (s, mt), g in sg_p.groupby(["source", "metric"]):
        gp = g[g["entity_id"].isin(priced_perf)]
        rows[f"{s}/{mt}"] = {"performers": int(g["entity_id"].nunique()), "first": rng(g["ts"])[0], "last": rng(g["ts"])[1],
                             "priced_performers_covered": int(gp["entity_id"].nunique()),
                             "priced_performers_with_1y_history": int(gp.loc[gp["ts"] < year_ago, "entity_id"].nunique())}
    sg_e = sg[sg["entity_type"] == "event"]
    F["signals"] = {"rows": len(sg), "priced_performers": len(priced_perf), "by_metric": rows,
                    "spotify_city_listeners_cities": int(sg_p.loc[sg_p["metric"] == "spotify_city_listeners", "dimension"].nunique()),
                    "spotify_city_listeners_distinct_dates": int(sg_p.loc[sg_p["metric"] == "spotify_city_listeners", "ts"].dt.date.nunique()),
                    "event_level": {f"{s}/{mt}": {"rows": len(g), "events": int(g["entity_id"].nunique()), "first": rng(g["ts"])[0],
                                                   "priced_events": int(g["entity_id"].isin(priced).sum() and g.loc[g["entity_id"].isin(priced), "entity_id"].nunique())}
                                    for (s, mt), g in sg_e.groupby(["source", "metric"])}}
    F["venue_calendar"] = {"spotted_rows": len(r("venue_cal_spotted")), "cal_events": len(r("venue_cal_events"))}

    # --- Personal data: email-like strings in ANY text column of ANY table (constitution 8.3)
    hits = {}
    for f in sorted(raw.glob("*.parquet")):
        df = pd.read_parquet(f)
        for c in df.columns:
            if df[c].dtype == object:
                s = df[c].dropna().astype(str)
                n = int(s.str.contains(EMAIL_RE, regex=True).sum())
                if n:
                    hits[f"{f.stem}.{c}"] = n
    F["personal_data_scan"] = {"email_like_strings_by_column": hits, "total": int(sum(hits.values()))}

    # --- Venue tiers on priced events ----------------------------------------------------
    nocap = per_ev[per_ev["tier"] == "unknown"]
    F["tiers_priced"] = {
        "events_by_tier": per_ev["tier"].value_counts().to_dict(),
        "share_unknown": share(per_ev["tier"] == "unknown"),
        "venues_with_priced_events": int(per_ev["venue_id"].nunique()),
        "venues_with_priced_events_without_capacity": int(nocap["venue_id"].nunique()),
        "unknown_events_at_top50_capacityless_venues": int(nocap["venue_id"].value_counts().head(50).sum()),
    }
    perf_of_event = P.groupby("event_id")["performer_id"].first()
    sample_of_perf = split.set_index("unit_id")["sample"]
    F["split"] = {"performers": {f"draw{d}/{s}": int(n) for (d, s), n in split.groupby(["draw", "sample"]).size().items()},
                  "events_by_sample": perf_of_event.map(sample_of_perf).value_counts().to_dict()}

    out = OUT / date
    out.mkdir(parents=True, exist_ok=True)
    (out / "qc_facts.json").write_text(json.dumps(F, indent=2, default=str), encoding="utf-8")
    print(json.dumps(F, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1])
