"""Render a picture of each data table (a few real rows, key columns) for the research report's appendix.

Run from the repo root:  .venv\\Scripts\\python -W ignore scripts\\table_pictures.py 2026-11-29
Writes papers/report/figures/tables/<table>.png and tables_index.json (rows, columns, the columns shown).
Free-text notes, listing and seller identifiers, URLs and the owner's own-listing flag are never shown.
"""
import json
import sys
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.panel import vivid_daily  # noqa: E402

OUT = Path("papers/report/figures/tables")
EVENT = 9877  # a well-traded show in the sample, used across tables so the rows connect


def fmt(v):
    if pd.isna(v):
        return ""
    if isinstance(v, pd.Timestamp):
        return v.strftime("%Y-%m-%d %H:%M") if (v.hour or v.minute) else v.strftime("%Y-%m-%d")
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return f"{v:.0f}" if v.is_integer() and abs(v) < 1e5 else (f"{v:,.2f}" if abs(v) < 1e6 else f"{v:,.0f}")
    s = str(v)
    return s if len(s) <= 34 else s[:31] + "..."


def picture(df: pd.DataFrame, name: str, title: str) -> None:
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[c]) and getattr(df[c].dt, "tz", None) is not None:
            df[c] = df[c].dt.tz_convert("UTC").dt.tz_localize(None)
    cells = [[fmt(v) for v in row] for row in df.itertuples(index=False)]
    w = max(6.0, 1.45 * len(df.columns))
    fig, ax = plt.subplots(figsize=(w, 0.26 * (len(df) + 1) + 0.35))
    ax.axis("off")
    t = ax.table(cellText=cells, colLabels=list(df.columns), cellLoc="left", colLoc="left", bbox=[0, 0, 1, 1])
    t.auto_set_font_size(False)
    t.set_fontsize(8)
    t.auto_set_column_width(list(range(len(df.columns))))
    for (r, _), cell in t.get_celld().items():
        cell.set_edgecolor("#d0d0d0")
        if r == 0:
            cell.set_facecolor("#eef1f5")
            cell.set_text_props(weight="bold")
    ax.set_title(title, fontsize=9, loc="left")
    fig.savefig(OUT / f"{name}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main(date: str) -> None:
    raw = Path("data/raw") / date
    OUT.mkdir(parents=True, exist_ok=True)
    r = lambda t, cols=None: pd.read_parquet(raw / f"{t}.parquet", columns=cols)
    ev = r("events")
    perf_id = int(ev.loc[ev["id"] == EVENT, "performer_id"].iloc[0])
    venue_id = int(ev.loc[ev["id"] == EVENT, "venue_id"].iloc[0])
    specs = {}
    evs = ev[ev["performer_id"] == perf_id]
    specs["events"] = (pd.concat([evs[evs["id"] == EVENT], evs[evs["id"] != EVENT].head(4)])[["id", "name", "event_date", "venue_id", "performer_id", "status", "timezone"]],
                       "events: one row per show (Ticketmaster-sourced)")
    vn = r("venues")
    specs["venues"] = (pd.concat([vn[vn["id"] == venue_id], vn[vn["capacity"].notna()].head(4)])[["id", "name", "city", "region", "country", "capacity", "metro_area"]],
                       "venues: one row per venue")
    pf = r("performers")
    specs["performers"] = (pd.concat([pf[pf["id"] == perf_id], pf.dropna(subset=["category"]).head(4)])[["id", "name", "category", "spotify_id"]],
                           "performers: one row per artist (category = genre)")
    pt = r("performer_tiers")
    specs["performer_tiers"] = (pt[["performer_id", "tier", "rank", "listeners", "venue_capacity", "next_event"]].head(5),
                                "performer_tiers: the platform's tracked artists, with Spotify listeners (snapshot)")
    sd = r("ticker_series_daily")
    specs["ticker_series_daily"] = (sd[(sd["event_id"] == EVENT) & (sd["source"] == "vs")].sort_values("day")
                                    [["event_id", "source", "day", "floor", "median", "p25", "p75", "listings", "tickets", "currency", "fetched_at"]].tail(5),
                                    "ticker_series_daily: one row per show, marketplace and day (Ticker daily series; vs = Vivid Seats)")
    sn = r("ticker_snapshots")
    specs["ticker_snapshots"] = (sn[sn["event_id"] == EVENT].sort_values("fetched_at")
                                 [["event_id", "fetched_at", "vs_floor", "vs_median", "vs_listings", "sh_median", "sg_median", "aq_get_in"]].tail(5),
                                 "ticker_snapshots: one row per show per read (Ticker intraday; vs, sh, sg, aq = Vivid, StubHub, SeatGeek, AQ)")
    sa = r("ticker_sales")
    specs["ticker_sales"] = (sa[sa["event_id"] == EVENT].sort_values("sold_at")
                             [["event_id", "marketplace", "sold_at", "section", "row", "quantity", "price", "price_all_in", "listed_at"]].tail(5),
                             "ticker_sales: one row per completed sale (Vivid Seats from 2026-10-08, StubHub from 2026-11-06)")
    ss = r("section_snapshots")
    s1 = ss[ss["event_id"] == EVENT] if (ss["event_id"] == EVENT).any() else ss
    specs["section_snapshots"] = (s1.sort_values("read_at")[["read_at", "source", "event_id", "section", "quantity", "price_min", "price_median", "price_max", "listings"]].tail(5),
                                  "section_snapshots: asks by section per read (from 2026-11-26; row empty)")
    sg = r("signals", ["source", "entity_type", "entity_id", "metric", "ts", "value", "dimension"])
    one = sg[(sg["entity_type"] == "performer") & (sg["entity_id"] == perf_id)].sort_values("ts")
    keep = ["spotify_monthly_listeners", "spotify_followers", "instagram_followers", "youtube_subscribers", "tiktok_followers",
            "wikipedia_pageviews", "trends_artist_index", "spotify_city_listeners"]
    specs["signals"] = (one[one["metric"].isin(keep)].groupby("metric").tail(1).set_index("metric").loc[[m for m in keep if m in set(one["metric"])]].reset_index()
                        [["source", "entity_type", "entity_id", "metric", "ts", "value", "dimension"]],
                        "signals: one row per measurement (artist audience and attention; event status rows not shown)")
    al = r("aq_listings", ["event_id", "section", "row", "split_type", "quantity", "price", "retail_price", "first_seen", "removed_at"])
    a1 = al[al["event_id"] == EVENT] if (al["event_id"] == EVENT).any() else al
    specs["aq_listings"] = (a1.head(5), "aq_listings: one row per AQ wholesale listing, prices in cents (from 2026-11-26; notes and identifiers not shown)")
    ac = r("aq_listing_changes", ["observed_at", "event_id", "kind", "price", "prev_price", "quantity", "prev_quantity"])
    specs["aq_listing_changes"] = (ac.sort_values("observed_at").head(5), "aq_listing_changes: one row per observed change to an AQ listing (cents)")
    im = r("id_mapping")
    specs["id_mapping"] = (im.groupby(["entity_type", "source"]).head(1)[["entity_type", "source", "source_id", "internal_id", "match_method", "confidence"]].head(6),
                           "id_mapping: links platform ids to Ticketmaster, Ticker, Wikipedia and Soundcharts ids")
    P = vivid_daily(raw)
    specs["price_panel"] = (P[P["event_id"] == EVENT].sort_values("day")[["event_id", "day", "origin", "mode", "floor", "median", "listings"]].iloc[[0, 1, -3, -2, -1]],
                            "The price panel built from the two Ticker products (src/panel.py): origin = series or snapshot")
    # The remaining non-empty tables (owner flags, URLs, seller fields and notes are not shown)
    more = {
        "event_performers": (["event_id", "performer_id", "position"], "event_performers: every artist on a show's bill, with billing position"),
        "section_sales_daily": (["day", "event_id", "marketplace", "section", "sales", "tickets", "price_min", "price_median", "price_max", "currency"], "section_sales_daily: completed sales summarized by show, marketplace, section and day"),
        "aq_listing_daily": (["snapshot_date", "observed_at", "event_id", "price", "retail_price", "quantity"], "aq_listing_daily: the daily state of each AQ listing, prices in cents (listing id not shown)"),
        "aq_tracked": (["event_id", "active", "added_at", "deactivated_at", "match_status", "confidence", "listings"], "aq_tracked: which shows are matched to AQ and tracked"),
        "ticker_tracked": (["event_id", "active", "added_at", "deactivated_at", "match_status", "match_method", "confidence", "last_sales_at"], "ticker_tracked: which shows are matched to Ticker and tracked (from 2026-11-17)"),
        "section_universe": (["event_id", "name", "starts_at", "country", "active", "added_at"], "section_universe: the shows whose section-level asks are collected (owner flags not shown)"),
        "signal_momentum": (["source", "entity_id", "metric", "as_of", "value", "chg_1d_pct", "chg_7d_pct", "chg_28d_pct"], "signal_momentum: 1-, 7- and 28-day changes of each audience signal (platform-computed)"),
        "favorite_artists": (["performer_id", "created_at"], "favorite_artists: the owner's watched artists"),
        "monitor_overrides": (["performer_id", "action", "updated_at"], "monitor_overrides: manual additions or removals from the watch list"),
        "venue_cal_venues": (["group_id", "name", "city", "region", "country", "timezone", "capacity", "in_scope"], "venue_cal_venues: buildings watched by the venue calendar"),
        "venue_cal_events": (["group_id", "source", "local_date", "local_time", "name", "category", "status", "kind"], "venue_cal_events: every listing at a watched building (URLs and seller fields not shown)"),
        "venue_cal_spotted": (["group_id", "artist", "local_date", "first_seen", "strength", "listings"], "venue_cal_spotted: added dates spotted before they are announced (links not shown)"),
    }
    for name, (cols, title) in more.items():
        d = r(name, cols)
        if "event_id" in cols and (d["event_id"] == EVENT).any():
            d = pd.concat([d[d["event_id"] == EVENT], d[d["event_id"] != EVENT]])
        specs[name] = (d.head(5), title)
    index = {}
    for name, (df, title) in specs.items():
        picture(df, name, title)
        full = pd.read_parquet(raw / f"{name}.parquet") if (raw / f"{name}.parquet").exists() else None
        index[name] = {"title": title, "rows_in_table": None if full is None else len(full),
                       "columns_in_table": None if full is None else full.shape[1], "columns_shown": list(df.columns)}
    (OUT / "tables_index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    print(json.dumps({k: (v["rows_in_table"], v["columns_in_table"]) for k, v in index.items()}))


if __name__ == "__main__":
    main(sys.argv[1])
