"""Registered signals (research/SIGNAL_REGISTER.md, locked at G0, D-032), point-in-time.

    S = signal_frame(raw, panel, ev, origins, lag=7)   # one row per origin (event_id, day)

Point-in-time rule: an audience/attention value used at origin t is the latest value
dated <= t - lag (default 7 days, prior-run D-007), and no older than STALE days.
Panel-based signals (S06, S18, S19) use only rows of the same source up to t.
Driver-track versions (signal change over [t, t + h]) come from `driver_changes`.
"""
from pathlib import Path

import numpy as np
import pandas as pd

STALE = 10  # days: an as-of value older than this is treated as missing
FOLLOWERS = ["spotify_followers", "instagram_followers", "youtube_subscribers", "tiktok_followers"]


def _daily(raw: Path, metrics, dimension=None) -> pd.DataFrame:
    s = pd.read_parquet(raw / "signals.parquet", columns=["entity_type", "entity_id", "metric", "ts", "value", "dimension"])
    s = s[(s["entity_type"] == "performer") & s["metric"].isin(metrics)].dropna(subset=["value"])
    if dimension is not None:
        s = s[s["dimension"].fillna("").isin(dimension)]
    s["date"] = s["ts"].dt.tz_convert("UTC").dt.tz_localize(None).dt.normalize()
    keys = ["entity_id", "metric", "date"] + (["dimension"] if dimension is not None else [])
    return s.groupby(keys, as_index=False)["value"].last()


def _asof(daily: pd.DataFrame, left: pd.DataFrame, offset_days: int, by=("performer_id", "metric")) -> pd.Series:
    """Value of each left row's (performer, metric) series as of left['day'] - offset_days."""
    L = left.assign(q=left["day"] - pd.Timedelta(days=offset_days)).reset_index().sort_values("q")
    R = daily.rename(columns={"entity_id": "performer_id"}).sort_values("date")
    L["performer_id"] = L["performer_id"].astype("float64")
    R["performer_id"] = R["performer_id"].astype("float64")
    m = pd.merge_asof(L, R[[*by, "date", "value"]], left_on="q", right_on="date", by=list(by),
                      direction="backward", tolerance=pd.Timedelta(days=STALE))
    return m.set_index("index")["value"].reindex(left.index)


def _growth(daily, left, metric, lag, span):
    l2 = left.assign(metric=metric)
    return np.log(_asof(daily, l2, lag) / _asof(daily, l2, lag + span))


def _mean2(parts) -> pd.Series:
    """Row mean of the follower growths, only where at least two are present."""
    df = pd.concat(parts, axis=1).replace([np.inf, -np.inf], np.nan)
    return df.mean(axis=1).where(df.notna().sum(axis=1) >= 2)


def _wiki_sums(raw: Path) -> pd.DataFrame:
    w = _daily(raw, ["wikipedia_pageviews"])
    w = w.set_index("date").groupby("entity_id")["value"].apply(
        lambda s: s.asfreq("D").rolling(7, min_periods=6).sum()).reset_index()
    return w.assign(metric="wiki7").rename(columns={"level_1": "date"})


def signal_frame(raw: Path, panel: pd.DataFrame, ev: pd.DataFrame, origins: pd.DataFrame, lag: int = 7) -> pd.DataFrame:
    """origins: DataFrame with event_id, day (and the panel's origin). Returns one row per origin."""
    O = origins[["event_id", "day"]].drop_duplicates().reset_index(drop=True)
    O = O.merge(ev[["event_id", "performer_id", "local_date", "tier", "weekend", "country", "city", "capacity"]], on="event_id", how="left")
    O["dts"] = (O["local_date"] - O["day"]).dt.days

    # Audience and attention (lagged)
    aud = _daily(raw, ["spotify_monthly_listeners", *FOLLOWERS])
    O["S02"] = _growth(aud, O, "spotify_monthly_listeners", lag, 28)
    O["S03"] = _mean2([_growth(aud, O, m, lag, 28) for m in FOLLOWERS])
    wiki = _wiki_sums(raw)
    O["S04_1w"] = _growth(wiki, O, "wiki7", lag, 7)
    O["S04_4w"] = _growth(wiki, O, "wiki7", lag, 28)
    tr = _daily(raw, ["trends_artist_index"], dimension=["US", "CA"]).rename(columns={"dimension": "country"})
    Ot = O.assign(metric="trends_artist_index")
    O["S05"] = _asof(tr, Ot, lag, by=("performer_id", "metric", "country")) / \
        _asof(tr, Ot, lag + 28, by=("performer_id", "metric", "country")) - 1

    # Panel-based (same source only)
    P = panel[["event_id", "day", "median", "floor", "listings", "origin"]]
    past = P.assign(day=P["day"] + pd.Timedelta(days=7)).rename(columns={"median": "median_m7", "listings": "listings_m7", "origin": "origin_m7"})
    O = O.merge(P, on=["event_id", "day"], how="left").merge(
        past[["event_id", "day", "median_m7", "listings_m7", "origin_m7"]], on=["event_id", "day"], how="left")
    same = O["origin"] == O["origin_m7"]
    O["S06"] = np.where(same, np.log(O["listings"] / O["listings_m7"]), np.nan)
    O["S18"] = np.where(same, np.log(O["median"] / O["median_m7"]), np.nan)
    O["S19"] = np.log(O["median"] / O["floor"])
    O["S07"] = O["listings"] / O["capacity"]

    # Static event facts
    O["S01"] = O["dts"]
    O["S09"] = O["tier"]
    O["S10"] = O["weekend"].astype(float)
    O["S13_us"] = (O["country"] == "US").astype(float)
    month = ev.assign(m=ev["local_date"].dt.to_period("M"))
    month = month[~month["addon"]].groupby(["city", "country", "m"]).size().rename("n").reset_index()
    O["m"] = O["local_date"].dt.to_period("M")
    O = O.merge(month, on=["city", "country", "m"], how="left")
    O["S23"] = O["n"].fillna(1) - 1
    O["S24_month"] = O["local_date"].dt.month

    # Completed sales known by t (Toronto sale date <= t): S20 volume, S26 time to sell
    sa = pd.read_parquet(raw / "ticker_sales.parquet", columns=["event_id", "sold_at", "listed_at", "quantity"])
    sa["d"] = sa["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    sa["hrs"] = (sa["sold_at"] - sa["listed_at"]).dt.total_seconds() / 3600
    O = sales_window_features(O, sa)

    # AQ discount vs Vivid median (event level, dollars; Toronto fetch date)
    sn = pd.read_parquet(raw / "ticker_snapshots.parquet", columns=["event_id", "fetched_at", "aq_get_in"]).dropna()
    sn["day"] = sn["fetched_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    sn = sn.sort_values("fetched_at").drop_duplicates(["event_id", "day"], keep="last")
    O = O.merge(sn[["event_id", "day", "aq_get_in"]], on=["event_id", "day"], how="left")
    O["S21"] = np.log(O["aq_get_in"] / O["median"])

    # Status change in (t - 7, t] (Ticketmaster status history from 2026-11-12)
    st = pd.read_parquet(raw / "signals.parquet", columns=["entity_type", "entity_id", "metric", "ts", "value_text"])
    st = st[(st["entity_type"] == "event") & (st["metric"] == "status")].sort_values(["entity_id", "ts"])
    st["chg"] = st.groupby("entity_id")["value_text"].shift().ne(st["value_text"]) & st.groupby("entity_id").cumcount().gt(0)
    st["d"] = st["ts"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    ch = O[["event_id", "day"]].merge(st[st["chg"]][["entity_id", "d"]].rename(columns={"entity_id": "event_id"}), on="event_id")
    ch = ch[(ch["d"] <= ch["day"]) & (ch["d"] > ch["day"] - pd.Timedelta(days=7))].groupby(["event_id", "day"]).size().rename("n_chg")
    O = O.merge(ch.reset_index(), on=["event_id", "day"], how="left")
    covered = O["day"] >= pd.Timestamp("2026-11-19")  # history starts 2026-11-12, so a full 7-day window from Nov 19
    O["S11"] = np.where(covered, (O["n_chg"].fillna(0) > 0).astype(float), np.nan)

    keep = ["event_id", "day", "performer_id", "dts", "tier", "country", "origin",
            "S01", "S02", "S03", "S04_1w", "S04_4w", "S05", "S06", "S07", "S09", "S10", "S11", "S13_us",
            "S18", "S19", "S20", "S21", "S23", "S24_month", "S26"]
    return O[keep].replace([np.inf, -np.inf], np.nan)


def driver_changes(raw: Path, T: pd.DataFrame, ev: pd.DataFrame) -> pd.DataFrame:
    """Driver track: each time-varying signal's change over the SAME window [t, t+h] as the
    price change, with no lag. These results are labelled "driver (not tradable)"."""
    D = T[["event_id", "day", "h", "dlistings"]].rename(columns={"dlistings": "dS06"}).reset_index(drop=True)
    D = D.merge(ev[["event_id", "performer_id"]], on="event_id", how="left")
    aud = _daily(raw, ["spotify_monthly_listeners", *FOLLOWERS])
    wiki = _wiki_sums(raw)
    out = []
    for h, g in D.groupby("h"):
        g = g.copy()
        chg = lambda daily, m: np.log(_asof(daily, g.assign(metric=m), -h) / _asof(daily, g.assign(metric=m), 0))
        g["dS02"] = chg(aud, "spotify_monthly_listeners")
        g["dS03"] = _mean2([chg(aud, m) for m in FOLLOWERS])
        g["dS04"] = chg(wiki, "wiki7")
        out.append(g)
    return pd.concat(out, ignore_index=True).drop(columns="performer_id").replace([np.inf, -np.inf], np.nan)


def skip_variants(panel: pd.DataFrame, Sg: pd.DataFrame) -> pd.DataFrame:
    """One-day-earlier variants of S18 and S19 (D-034 item 3), so the signal and the target
    don't share the day-t price. Same source only. Adds S18_skip and S19_skip to Sg."""
    prev = panel[["event_id", "day", "median", "floor", "origin"]]
    p1 = prev.assign(day=prev["day"] + pd.Timedelta(days=1)).rename(columns={"median": "m1", "floor": "f1", "origin": "o1"})
    p8 = prev.assign(day=prev["day"] + pd.Timedelta(days=8)).rename(columns={"median": "m8", "origin": "o8"})[["event_id", "day", "m8", "o8"]]
    S = Sg.merge(p1, on=["event_id", "day"], how="left").merge(p8, on=["event_id", "day"], how="left")
    ok = (S["o1"] == S["origin"]) & (S["o8"] == S["origin"])
    S["S18_skip"] = np.where(ok, np.log(S["m1"] / S["m8"]), np.nan)
    S["S19_skip"] = np.where(S["o1"] == S["origin"], np.log(S["m1"] / S["f1"]), np.nan)
    return S.drop(columns=["m1", "f1", "o1", "m8", "o8"])


def sales_window_features(O: pd.DataFrame, sa: pd.DataFrame) -> pd.DataFrame:
    """S20 (7-day completed sales / listings) and S26 (median hours to sell) at each origin, from sales with
    Toronto date d in (t - 7, t]. S20 exists from the event's first recorded sale on or before t (D-049): an event
    with no sale yet is missing, not zero. Only sales dated on or before t are used."""
    keys = O[["event_id", "day"]].drop_duplicates()
    win = pd.concat([keys.assign(d=keys["day"] - pd.Timedelta(days=k)).merge(sa, on=["event_id", "d"]) for k in range(7)],
                    ignore_index=True)  # sales dated in (t - 7, t], joined day by day instead of all sales then filtered
    agg = win.groupby(["event_id", "day"]).agg(n_sales=("d", "size"), hrs=("hrs", "median")).reset_index()
    O = O.merge(agg, on=["event_id", "day"], how="left")
    first_sale = sa.groupby("event_id")["d"].min()
    covered = O["day"] >= O["event_id"].map(first_sale)
    O["S20"] = np.where(covered, O["n_sales"].fillna(0) / O["listings"], np.nan)
    O["S26"] = O["hrs"]
    return O
