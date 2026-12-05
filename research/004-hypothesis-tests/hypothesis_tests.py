"""Stage 3 hypothesis tests (research/004-hypothesis-tests/PLAN.md).

Run from the repo root:
    .venv\\Scripts\\python research\\004-hypothesis-tests\\hypothesis_tests.py 2026-11-29
Writes outputs/<date>/: tests_facts.json (every reported number) and test_table.csv (every trial).
Sample: X+K for pre-specified signals, K only for data-found S26. Add-ons excluded. HO-001 untouched.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.inference import bh, fit, winsorize  # noqa: E402
from src.panel import vivid_daily  # noqa: E402
from src.seats import load_sales, seat_frame  # noqa: E402
from src.signals import driver_changes, signal_frame, skip_variants  # noqa: E402
from src.targets import DTS_BUCKETS, DTS_LABELS, event_frame, targets  # noqa: E402

OUT = Path(__file__).parent / "outputs"
SPLIT = Path("research/002-data-pull/sample_split.csv")
CUTOFF = pd.Timestamp("2026-11-29")
HORIZONS = (1, 7, 14)
DK_LAGS = {1: 1, 7: 1, 14: 2}
BREAK_EVEN = np.log(1.075)
MATERIAL_POINTS, MATERIAL_PROB, MATERIAL_SEAT = 0.25, 1.0, 1.0
Q = 0.10

FORECAST = ["S02", "S03", "S04_1w", "S04_4w", "S05", "S06", "S07", "S09", "S10", "S13_us", "S18", "S19", "S20", "S23"]
DRIVER = ["dS02", "dS03", "dS04", "dS06"]
DATA_FOUND = ["S26"]
EXP = {"S02": "+", "S03": "+", "S04_1w": "+", "S04_4w": "+", "S05": "+", "S06": "-", "S07": "-", "S09": "+", "S10": "+",
       "S13_us": "?", "S18": "-", "S19": "?", "S20": "+", "S23": "-", "S26": "-", "S20_prev": "+", "S18_skip": "-", "S19_skip": "?",
       "dS02": "+", "dS03": "+", "dS04": "+", "dS06": "-", "S14": "+", "S14_nonfloor": "+", "S14_floor": "+", "S15": "+"}
ARTIST_LEVEL = {"S02", "S03", "S04_1w", "S04_4w", "S05", "dS02", "dS03", "dS04"}
DUMMY = {"S10", "S13_us"}
# D-038 item 4: register source prior-run, plus the driver versions of those signals
PRIOR_RUN = {"S02", "S03", "S04_1w", "S04_4w", "S06", "S10", "S13_us", "S18", "dS02", "dS03", "dS04", "dS06"}
# D-038 item 2: signals that passed the headline rule in v0.1 get the extra robustness checks
PASSERS = {"forecast": ["S19", "S18", "S02", "S20"], "driver": ["dS06", "dS03", "dS02"]}
TRIAL_START = 482  # D-038 item 5: the first run keeps E-247 to E-481
NOT_ESTIMABLE = {"S11": "status history from 2026-11-12 only", "S12": "face value on 2.1% of priced events",
                 "S21": "AQ prices from 2026-11-17 only", "S24": "about 3 months of dense data",
                 "S25": "needs a city mapping", "S27": "4 days of AQ listing changes"}


def sign_ok(beta: float, exp: str) -> bool:
    return exp == "?" or (beta > 0 if exp == "+" else beta < 0)


def weeks90(weeks: pd.Series) -> int:
    """Number of origin weeks holding 90% of the rows (D-038 item 2, df sensitivity)."""
    c = weeks.value_counts().sort_values(ascending=False).cumsum() / len(weeks)
    return int((c < 0.9).sum() + 1)


def one_test(M: pd.DataFrame, sig: str, h: int, sample: str, variant: str, ycol: str = "y",
             add_controls: tuple = (), min_artists: int = 30) -> dict | None:
    d = M[(M["h"] == h) & M["sample"].isin(["X", "K"] if sample == "X+K" else [sample])]
    if variant == "live":
        d = d[d["mode"] == "live"]
    if variant in ("common", "common_cheapest"):
        d = d.dropna(subset=["S19", "S19_skip"])
    extra = ["S18"] if variant == "s18ctrl" else []
    controls = ["bucket", "tier", "month", *add_controls]
    if sig == "S09":
        d = d.assign(small=(d["tier"] == "small").astype(float), medium=(d["tier"] == "medium").astype(float),
                     unknown=(d["tier"] == "unknown").astype(float))
        x, controls = ["small", "medium", "unknown"], ["bucket", "month"]
    else:
        x = [sig]
    d = d.dropna(subset=[ycol, *x, *extra]).copy()
    short = d["performer_id"].nunique() < min_artists or d["week"].nunique() < 4
    if short and (variant != "live" or len(d) < 100 or d["performer_id"].nunique() < 10):
        return {"status": "cant_tell", "n": len(d), "artists": int(d["performer_id"].nunique()), "weeks": int(d["week"].nunique())}
    raw = variant == "raw"
    d["yy"] = d[ycol] if raw else winsorize(d[ycol])
    d["be"] = (d[ycol] > BREAK_EVEN).astype(float)
    for c in ([sig] if sig not in DUMMY and sig != "S09" else []) + extra:
        s = d[c] if raw else winsorize(d[c])
        d[c] = (s - s.mean()) / s.std(ddof=0)
    x = x + extra
    kw = dict(controls=controls, artist="performer_id", week="week", date="day", dk_lags=5 if variant == "dk5" else DK_LAGS[h])
    if variant == "date_fe":
        kw["absorb"] = "day"
    if variant == "within":
        if sig in ARTIST_LEVEL:  # each artist counts once per origin
            d["w_artist"] = 1.0 / d.groupby("artist_day")["event_id"].transform("size")
            kw["weights"] = "w_artist"
        else:
            kw["absorb"] = "artist_day"
    r = fit(d, "yy", x, **kw)
    lpm = fit(d, "be", x, **kw)
    w90 = weeks90(d["week"])
    r.update(effect_points=round(100 * r["beta"], 3), lpm_points=round(100 * lpm["beta"], 3), lpm_p=lpm["p"],
             break_even_share=round(float(d["be"].mean()), 4), status="thin" if short else "ok",
             weeks90=w90, p_w90=float(2 * stats.t.sf(abs(r["t"]), max(min(w90, r["artists"]) - 1, 1))))
    return r


def seat_tests(raw: Path, ev: pd.DataFrame, keep: set, sample: str) -> dict:
    lab = ev.set_index("event_id")
    sa = load_sales(raw, keep)
    s3 = seat_frame(sa)
    s3["performer_id"] = s3["event_id"].map(lab["performer_id"])
    s3["sample"] = s3["event_id"].map(lab["sample"])
    if sample != "X+K":
        s3 = s3[s3["sample"] == sample]
    out = {}
    front = s3.dropna(subset=["rel_section", "row_bucket"])
    front = front[front["row_bucket"] == "1-5"].assign(one=1.0)
    r = fit(front, "rel_section", ["one"], [], artist="performer_id", week=None, date=None, extra_cluster="event_id")
    r.update(effect_points=round(100 * r["beta"], 3), events=int(front["event_id"].nunique()), status="ok")
    if r["artists"] < 30:  # coverage rule of the plan
        r["status"] = "cant_tell"
    out["S15"] = r
    s3["ed"] = s3["event_id"].astype(str) + "|" + s3["day"].astype(str)
    both = s3.groupby("ed")["ga"].transform(lambda g: g.any() and not g.all())
    g = s3[both].assign(gaf=lambda q: q["ga"].astype(float))
    if g["performer_id"].nunique() >= 2 and g["ed"].nunique() >= 5:
        r = fit(g, "rel_day", ["gaf"], [], artist="performer_id", week=None, date=None, absorb="ed", extra_cluster="event_id")
        r.update(effect_points=round(100 * r["beta"], 3), events=int(g["event_id"].nunique()), event_days=int(g["ed"].nunique()), status="ok")
        if r["artists"] < 30:
            r["status"] = "cant_tell"
    else:
        r = {"status": "cant_tell", "n": len(g), "event_days": int(g["ed"].nunique())}
    out["S14"] = r
    # Robustness added after the first run (D-037): GA that is not floor or pit standing, against reserved seats
    fp = s3["ga"] & s3["section"].fillna("").str.upper().str.contains("FLOOR|PIT", regex=True)
    s4 = s3[~fp].copy()
    both4 = s4.groupby("ed")["ga"].transform(lambda q: q.any() and not q.all())
    g4 = s4[both4].assign(gaf=lambda q: q["ga"].astype(float))
    out["_ga_floor_pit_share"] = round(float(fp[s3["ga"] & both].mean()), 3)
    if g4["performer_id"].nunique() >= 2 and g4["ed"].nunique() >= 5:
        r = fit(g4, "rel_day", ["gaf"], [], artist="performer_id", week=None, date=None, absorb="ed", extra_cluster="event_id")
        r.update(effect_points=round(100 * r["beta"], 3), events=int(g4["event_id"].nunique()), event_days=int(g4["ed"].nunique()),
                 status="ok" if r["artists"] >= 30 else "cant_tell")
    else:
        r = {"status": "cant_tell", "n": len(g4), "event_days": int(g4["ed"].nunique())}
    out["S14_nonfloor"] = r
    # D-038 item 2: floor GA vs reserved floor seats, within the event-day (same location band)
    s5 = s3[s3["section"].fillna("").str.upper().str.contains("FLOOR|PIT", regex=True)].copy()
    both5 = s5.groupby("ed")["ga"].transform(lambda q: q.any() and not q.all())
    g5 = s5[both5].assign(gaf=lambda q: q["ga"].astype(float))
    if g5["performer_id"].nunique() >= 2 and g5["ed"].nunique() >= 5:
        r = fit(g5, "rel_day", ["gaf"], [], artist="performer_id", week=None, date=None, absorb="ed", extra_cluster="event_id")
        r.update(effect_points=round(100 * r["beta"], 3), events=int(g5["event_id"].nunique()), event_days=int(g5["ed"].nunique()),
                 status="ok" if r["artists"] >= 30 else "cant_tell")
    else:
        r = {"status": "cant_tell", "n": len(g5), "event_days": int(g5["ed"].nunique())}
    out["S14_floor"] = r
    return out


def build(raw: Path):
    """The X+K analysis frame: targets, signals and driver changes, one row per event, origin and horizon."""

    ev = event_frame(raw)
    keep = set(ev.loc[ev["sample"].isin(["X", "K"]) & ~ev["addon"], "event_id"])
    P = vivid_daily(raw)
    P = P[P["event_id"].isin(keep)].copy()
    assert P["day"].max() <= CUTOFF, "data after the cutoff: HO-001 would be touched"

    T = targets(P, HORIZONS)
    T = T[(T["h"] == 1) | (T["day"].dt.dayofweek == 0)]
    T = T[T["day_t"] <= CUTOFF]
    T = T.merge(ev[["event_id", "local_date", "tier", "performer_id"]], on="event_id", how="left")
    T["dts"] = (T["local_date"] - T["day"]).dt.days
    T = T[T["dts"] >= T["h"]].copy()
    split = pd.read_csv(SPLIT).set_index("unit_id")["sample"]
    T["sample"] = T["performer_id"].map(split)
    assert T["sample"].isin(["X", "K"]).all(), "a performer outside the split reached the targets"
    T["bucket"] = pd.cut(T["dts"], DTS_BUCKETS, labels=DTS_LABELS).astype(str)
    T["month"] = T["day"].dt.month.astype(str)
    T["week"] = T["day"].dt.to_period("W-SUN").astype(str)

    # D-038 item 2: target measured from t + 1 (same source), for h >= 7
    nx = P[["event_id", "day", "median", "floor", "origin"]].assign(day=lambda q: q["day"] - pd.Timedelta(days=1)).rename(
        columns={"median": "m_next", "floor": "f_next", "origin": "o_next"})
    T = T.merge(nx, on=["event_id", "day"], how="left")
    nxt = (T["o_next"] == T["origin"]) & (T["h"] > 1)
    T["y_next"] = np.where(nxt, np.log(T["median_t"] / T["m_next"]), np.nan)
    T["y_floor_next"] = np.where(nxt, np.log(T["floor_t"] / T["f_next"]), np.nan)  # D-040
    Sg = skip_variants(P, signal_frame(raw, P, ev, T[["event_id", "day"]]))
    # D-038 item 2: S20 with sales in (t - 8, t - 1], i.e. its value at origin t - 1, for the 2-week rows
    o14 = T.loc[T["h"] == 14, ["event_id", "day"]].drop_duplicates()
    prev = signal_frame(raw, P, ev, o14.assign(day=o14["day"] - pd.Timedelta(days=1)))[["event_id", "day", "S20"]]
    Sg = Sg.merge(prev.assign(day=prev["day"] + pd.Timedelta(days=1)).rename(columns={"S20": "S20_prev"}), on=["event_id", "day"], how="left")
    M = T.merge(Sg.drop(columns=["performer_id", "dts", "tier", "origin"]), on=["event_id", "day"], how="left")
    M = M.merge(driver_changes(raw, T, ev).drop(columns=["dS06"]), on=["event_id", "day", "h"], how="left")
    M["dS06"] = M["dlistings"]
    M = M.replace([np.inf, -np.inf], np.nan)
    M["artist_day"] = M["performer_id"].astype(str) + "|" + M["day"].astype(str)
    return M, ev, keep, P


def main(date: str) -> None:
    t0 = time.time()
    raw = Path("data/raw") / date
    out = OUT / date
    out.mkdir(parents=True, exist_ok=True)
    F: dict = {"snapshot": date, "cutoff": str(CUTOFF.date())}
    M, ev, keep, P = build(raw)
    F["sample"] = {s: {"artists": int(g["performer_id"].nunique()), "events": int(g["event_id"].nunique()),
                       "pairs_by_h": g["h"].value_counts().sort_index().to_dict()} for s, g in M.groupby("sample")}
    F["origins"] = {f"h{h}": {"first": str(g["day"].min().date()), "last": str(g["day"].max().date()), "weeks": int(g["week"].nunique())}
                    for h, g in M.groupby("h")}

    F["time_profile"] = {f"h{h}": {"rows_by_month": {str(k): int(v) for k, v in g.groupby(g["day"].dt.to_period("M")).size().items()},
                                    "share_from_2026_09_01": round(float((g["day"] >= "2026-09-01").mean()), 3),
                                    "collection_mode": g["mode"].value_counts().to_dict()} for h, g in M.groupby("h")}
    print(f"panel and signals built in {time.time() - t0:.0f}s", file=sys.stderr)
    rows = []

    def add(sig, h, track, sample, variant, family, ycol="y"):
        r = one_test(M, sig, h, sample, variant, ycol)
        rows.append({"signal": sig, "h": h, "track": track, "sample": sample, "variant": variant, "family": family, **(r or {})})

    for h in HORIZONS:
        for sig in FORECAST:
            add(sig, h, "forecast", "X+K", "headline", "prespecified")
            for v in ("raw", "within"):
                add(sig, h, "forecast", "X+K", v, "robustness")
            add(sig, h, "forecast", "K", "headline", "robustness")
        for sig in DRIVER:
            add(sig, h, "driver", "X+K", "headline", "prespecified")
            for v in ("raw", "within"):
                add(sig, h, "driver", "X+K", v, "robustness")
            add(sig, h, "driver", "K", "headline", "robustness")
        for sig in ("S18_skip", "S19_skip"):
            add(sig, h, "forecast", "X+K", "headline", "robustness")
        add("dS06", h, "driver", "X+K", "cheapest_ask", "robustness", ycol="y_floor")
        for sig in DATA_FOUND:
            add(sig, h, "forecast", "K", "headline", "data_found")
            add(sig, h, "forecast", "K", "raw", "robustness")
        # D-038 item 2: extra robustness for the signals that passed in v0.1
        for track, sigs in PASSERS.items():
            for sig in sigs:
                add(sig, h, track, "X", "headline", "robustness")
                add(sig, h, track, "X+K", "date_fe", "robustness")
                if h == 1:
                    add(sig, h, track, "X+K", "live", "robustness")
                    add(sig, h, track, "X+K", "dk5", "robustness")
                if track == "forecast":
                    add(sig, h, track, "X+K", "cheapest_target", "robustness", ycol="y_floor")
        for sig in ("S19", "S19_skip"):
            add(sig, h, "forecast", "X+K", "common", "robustness")
        add("S19", h, "forecast", "X+K", "s18ctrl", "robustness")
        if h > 1:
            for sig in ("S19", "S18"):
                add(sig, h, "forecast", "X+K", "from_t1", "robustness", ycol="y_next")
    add("S20_prev", 14, "forecast", "X+K", "headline", "robustness")
    for sample, fam in (("X+K", "prespecified"), ("K", "robustness")):
        seats = seat_tests(raw, ev, keep, sample)
        F.setdefault("ga_floor_pit_share", {})[sample] = seats.pop("_ga_floor_pit_share")
        for sig, r in seats.items():
            rows.append({"signal": sig, "h": None, "track": "level", "sample": sample, "variant": "headline",
                         "family": "robustness" if sig.startswith("S14_") else fam, **r})
    # D-040 (appended last so earlier trial IDs stay stable): shared-price checks for the cheapest-ask reading of S19
    for h in HORIZONS:
        for sig in ("S19", "S19_skip"):
            add(sig, h, "forecast", "X+K", "common_cheapest", "robustness", ycol="y_floor")
        if h > 1:
            add("S19", h, "forecast", "X+K", "from_t1_cheapest", "robustness", ycol="y_floor_next")

    R = pd.DataFrame(rows)
    R["expected"] = R["signal"].map(EXP)
    fam = (R["family"] == "prespecified") & (R["status"] == "ok")
    R.loc[fam, "p_bh"] = bh(R.loc[fam, "p"])
    R.loc[R["track"] == "level", "p_w90"] = R.loc[R["track"] == "level", "p"]  # seat tests have no time dimension
    R.loc[fam, "p_bh_w90"] = bh(R.loc[fam, "p_w90"])  # D-038 item 2: df sensitivity
    R["sign_ok"] = [sign_ok(b, e) if pd.notna(b) else None for b, e in zip(R["beta"], R["expected"])]
    seat = R["track"] == "level"
    R["material"] = np.where(seat, R["effect_points"].abs() >= MATERIAL_SEAT,
                             (R["effect_points"].abs() >= MATERIAL_POINTS)
                             | ((R["lpm_points"].abs() >= MATERIAL_PROB) & (np.sign(R["lpm_points"]) == np.sign(R["effect_points"]))))
    R["material"] = R["material"].astype(object).where(R["status"] == "ok", None)
    # Raw-vs-winsorized sign agreement for each headline test
    key = ["signal", "h", "track", "sample"]
    rawb = R[R["variant"] == "raw"].set_index(key)["beta"]
    R["raw_sign_agrees"] = [np.sign(b) == np.sign(rawb.get(tuple(k), np.nan)) if v == "headline" and tuple(k) in rawb.index else None
                            for b, v, k in zip(R["beta"], R["variant"], R[key].values.tolist())]
    R["trial"] = [f"E-{TRIAL_START + i:03d}" for i in range(len(R))]
    R = R.drop(columns=["se_all"]).join(pd.json_normalize(rows)[[c for c in pd.json_normalize(rows).columns if c.startswith("se_all.")]])
    cols = ["trial", "signal", "track", "h", "sample", "variant", "family", "status", "expected", "beta", "effect_points", "se", "se_used",
            "t", "p", "p_bh", "df", "weeks90", "p_w90", "p_bh_w90", "lpm_points", "lpm_p", "sign_ok", "material", "raw_sign_agrees", "n", "artists", "weeks", "dates",
            "events", "event_days", "break_even_share"] + [c for c in R.columns if c.startswith("se_all.")]
    R = R[[c for c in cols if c in R.columns]]
    R.round(6).to_csv(out / "test_table.csv", index=False)

    # ---------- Verdicts per signal and track ----------
    H = R[R["family"].isin(["prespecified", "data_found"]) & (R["variant"] == "headline")]
    verdicts = {}
    for (sig, track), g in H.groupby(["signal", "track"], sort=True):
        ok = g[g["status"] == "ok"]
        if ok.empty:
            verdicts[f"{track}/{sig}"] = "can't tell (coverage)"
            continue
        if sig in DATA_FOUND:
            sigp = ok["t"].abs() >= 3.0
        else:
            sigp = ok["p_bh"] <= Q
        passing = ok[sigp & ok["sign_ok"].astype(bool) & ok["material"].astype(bool)]
        hs = set(passing["h"].dropna().astype(int)) if track != "level" else ({0} if len(passing) else set())
        if hs & {0, 1, 7}:
            v = "passes"
        elif 14 in hs:
            v = "passes at 2 weeks only (secondary horizon)"
        elif (sigp & ~ok["sign_ok"].astype(bool)).any():
            v = "rejected: sign flipped"
        else:
            v = "rejected"
        if v.startswith("passes") and sig in PRIOR_RUN:
            v += "; in development only, confirmation only in time"
        verdicts[f"{track}/{sig}"] = v
    F["verdicts"] = verdicts

    # ---------- D-038: knife-edge flags (df sensitivity) and the pre-committed drop rule ----------
    flags = {}
    for (sig, track), g in H[H["family"] == "prespecified"].groupby(["signal", "track"]):
        v = verdicts[f"{track}/{sig}"]
        if not v.startswith("passes") or track == "level":
            continue
        ok = g[(g["status"] == "ok") & (g["p_bh"] <= Q) & g["sign_ok"].astype(bool) & g["material"].astype(bool)]
        per_h = {}
        for r in ok.itertuples():
            checks = {}
            for name, (smp, var) in {"K only": ("K", "headline"), "fair check": ("X+K", "within"), "untrimmed": ("X+K", "raw")}.items():
                q = R[(R["signal"] == sig) & (R["track"] == track) & (R["h"] == r.h) & (R["sample"] == smp) & (R["variant"] == var)]
                e = float(q["effect_points"].iloc[0]) if len(q) and pd.notna(q["effect_points"].iloc[0]) else np.nan
                checks[name] = {"effect": e, "fails": bool(np.isnan(e) or np.sign(e) != np.sign(r.effect_points) or abs(e) < abs(r.effect_points) / 3)}
            per_h[f"h{int(r.h)}"] = {"headline": r.effect_points, "knife_edge_df": bool(r.p_bh_w90 > Q), "p_bh_w90": round(float(r.p_bh_w90), 4),
                                     "checks": checks, "drop_rule_triggered": any(c["fails"] for c in checks.values())}
        flags[f"{track}/{sig}"] = per_h
    F["d038_flags"] = flags
    F["break_even_share_all_rows"] = {f"h{h}": round(float((g["y"] > BREAK_EVEN).mean()), 4) for h, g in M.groupby("h")}
    st = pd.read_parquet(raw / "signals.parquet", columns=["entity_type", "entity_id", "metric", "value_text"])
    st = st[(st["entity_type"] == "event") & (st["metric"] == "status")]
    moved = set(st.loc[st["value_text"].isin(["rescheduled", "postponed"]), "entity_id"])
    F["rescheduled_or_postponed_events_in_sample"] = int(len(moved & set(M["event_id"])))
    F["not_estimable"] = NOT_ESTIMABLE
    F["family"] = {"size": int(fam.sum()), "q": Q, "significant_bh": int((R.loc[fam, "p_bh"] <= Q).sum()),
                   "cant_tell": [f"{a}/{b}/{c}" for a, b, c in R.loc[(R["family"] == "prespecified") & (R["status"] != "ok"), ["signal", "track", "h"]].values]}
    F["trials"] = {"first": R["trial"].iloc[0], "last": R["trial"].iloc[-1], "count": len(R)}
    F["tests"] = {f"{r.track}/{r.signal}/h{'' if pd.isna(r.h) else int(r.h)}/{r.sample}/{r.variant}": {
        k: (None if pd.isna(v) else (round(v, 4) if isinstance(v, float) else v)) for k, v in r._asdict().items()
        if k in ("effect_points", "se", "se_used", "t", "p", "p_bh", "p_w90", "p_bh_w90", "lpm_points", "sign_ok", "material", "raw_sign_agrees", "n", "artists", "weeks", "status")}
        for r in R.itertuples(index=False)}
    (out / "tests_facts.json").write_text(json.dumps(F, indent=2, default=str), encoding="utf-8")
    print(json.dumps(verdicts, indent=1))
    print("family", F["family"]["size"], "significant", F["family"]["significant_bh"], "trials", F["trials"])


if __name__ == "__main__":
    main(sys.argv[1])
