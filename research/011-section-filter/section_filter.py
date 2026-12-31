"""011 section price filter, longer (PLAN.md, commit 78f4839). Extends 008 amendment 3 to every entry day from 2026-11-27
and holds of 1 to 4 weeks. Steps: score (score_daily per entry day, unchanged) and test.
Usage: python research/011-section-filter/section_filter.py [score|test|all]"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq, links, live  # noqa: E402

SNAP = Path("data/raw/2026-12-26")
D11, OUT = ROOT / "data/derived/011", ROOT / "research/011-section-filter/outputs"
DAY = pd.Timedelta(days=1)
FEE, FIN_M = 0.068, 0.01
HOLDS = (1, 2, 3, 4)
FIRST_T = pd.Timestamp("2026-11-27")
EXCLUDE = {"Eagles", "Pink", "P!NK", "Ella Langley"}
RULES = ("G1", "G0", "ALL")
norm = lambda x: re.sub(r"[^A-Z0-9]", "", str(x).upper())


def pull_coverage() -> pd.DataFrame:
    """Per event: the latest pull whose /v1/sales covered it, the day that pull ran (Toronto) and whether the paging finished."""
    rows = []
    for k, p in enumerate(live.pulls()):
        calls = [json.loads(l) for l in (p / "calls.jsonl").open(encoding="utf-8")]
        by = {}
        for c in calls:
            if c["path"] == "/v1/sales" and c["status"] == 200:
                by.setdefault(c["tag"].rsplit("_off", 1)[0], []).append(c)
        for cs in by.values():
            last = cs[-1]
            lim = (last.get("params") or {}).get("limit", 1000)
            ok = last.get("rows") is not None and last["rows"] < lim
            day = pd.Timestamp(cs[0]["ts"]).tz_convert("America/Toronto").tz_localize(None).normalize()
            for ev in cs[0]["body"]["event_id"]:
                rows.append((ev, k, day, ok))
    C = pd.DataFrame(rows, columns=["event_id", "k", "pull_day", "complete"]).sort_values(["k", "pull_day"])
    return C.groupby("event_id").last()


def entry_days(end: pd.Timestamp) -> list:
    return list(pd.date_range(FIRST_T, end - 7 * DAY))


def score():
    end = pull_coverage()["pull_day"].max()
    for t in entry_days(end):
        d = D11 / "score" / str(t.date())
        if not (d / "run.json").exists():
            subprocess.run([sys.executable, "-m", "scripts.score_daily", str(t.date()), str(d), "--live", "--snap", str(SNAP)],
                           check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
        print("scored", t.date(), flush=True)


def boot(A: pd.DataFrame, B: pd.DataFrame, n=2000, seed=20261226) -> float:
    """Share of show-resamples in which A's mean net beats B's (shows drawn from the union)."""
    shows = np.union1d(A["dataiq_event_id"].unique(), B["dataiq_event_id"].unique())
    ga, gb = A.groupby("dataiq_event_id")["net"].agg(["sum", "size"]), B.groupby("dataiq_event_id")["net"].agg(["sum", "size"])
    ga, gb = ga.reindex(shows, fill_value=0), gb.reindex(shows, fill_value=0)
    rng = np.random.default_rng(seed)
    wins = []
    for _ in range(n):
        i = rng.integers(len(shows), size=len(shows))
        na, nb = ga["size"].values[i].sum(), gb["size"].values[i].sum()
        if na and nb:
            wins.append(ga["sum"].values[i].sum() / na > gb["sum"].values[i].sum() / nb)
    return round(float(np.mean(wins)), 3) if wins else None


def stats(z: pd.Series, flagged: int | None = None) -> dict:
    z = z.dropna()
    r = {"trades": int(len(z)), "median_net_pct": round(100 * float(z.median()), 2) if len(z) else None,
         "mean_net_pct": round(100 * float(z.mean()), 2) if len(z) else None,
         "share_positive": round(float((z > 0).mean()), 3) if len(z) else None}
    if flagged is not None:
        r["unmeasurable"] = int(flagged - len(z))
    return r


def test():
    cov = pull_coverage()
    end = cov["pull_day"].max()
    s = live.sales()
    s = s[s["price_per_ticket"] > 0].copy()
    s["lp"] = np.log(s["price_per_ticket"])
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    s["ins"] = s["inserted_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None)
    s["sec"] = s["section"].map(norm)
    e = dataiq.events().set_index("id")
    L = links.link(e.reset_index(), SNAP)
    L = L[L["link_status"].isin(["agree", "tm_only", "aq_only"])].drop_duplicates("company_event_id").set_index("company_event_id")["dataiq_event_id"]
    ss = pd.read_parquet(SNAP / "section_snapshots.parquet", columns=["source", "as_of", "event_id", "section", "price_min", "currency"])
    ss = ss[(ss["source"] == "aq_b2b") & ss["event_id"].notna()].copy()
    F = {"entry_days": [str(t.date()) for t in entry_days(end)], "sales_data_end_exclusive": str(end.date()),
         "cad_share_dropped": round(float((ss["currency"] != "USD").mean()), 3)}
    ss = ss[(ss["currency"] == "USD") & (ss["price_min"] > 0)]
    ss["dataiq_event_id"] = ss["event_id"].astype(int).astype(str).map(L)
    ss = ss[ss["dataiq_event_id"].notna()]
    ss = ss[~ss["dataiq_event_id"].map(e["primary_performer"]).isin(EXCLUDE)]
    ok = cov.index[cov["complete"]]
    F["aq_shows_linked"] = int(ss["dataiq_event_id"].nunique())
    F["aq_shows_with_complete_sales"] = int(ss["dataiq_event_id"].isin(ok).groupby(ss["dataiq_event_id"]).first().sum())
    ss = ss[ss["dataiq_event_id"].isin(ok)]
    ss["day"] = ss["as_of"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    ss["sec"] = ss["section"].map(norm)
    show_day = pd.to_datetime(e["local_date"]).dt.normalize()
    data_end = cov["pull_day"]
    W = s.groupby(["event_id", "sec", "d"])["lp"].agg(["sum", "size"])  # daily section sums, for the exit windows
    rows, match = [], {}
    for t in entry_days(end):
        S = pd.read_csv(D11 / "score" / str(t.date()) / "shows.csv")
        S = S[(S["horizon"] == "1w") & (S["inputs_missing"] == 0) & S["pred_change_pct"].notna()].drop_duplicates("dataiq_event_id").set_index("dataiq_event_id")
        a = ss[ss["day"] == t - DAY].sort_values("as_of").groupby(["dataiq_event_id", "sec"]).last().reset_index()
        K = s[(s["ins"] < t) & (s["d"] >= t - 7 * DAY) & (s["d"] < t)].groupby(["event_id", "sec"])["lp"].agg(["mean", "size"])
        hit = pd.MultiIndex.from_frame(a[["dataiq_event_id", "sec"]]).isin(K.index)
        match[str(t.date())] = round(float(hit.mean()), 3) if len(a) else None
        a = a.join(K.rename(columns={"mean": "m_lp", "size": "n_before"}), on=["dataiq_event_id", "sec"])
        a = a[(a["n_before"] >= 3) & a["dataiq_event_id"].isin(S.index)].copy()
        a["pred"] = np.log1p(a["dataiq_event_id"].map(S["pred_change_pct"]) / 100)
        a["outside_training_range"] = a["dataiq_event_id"].map(S["outside_training_range"])
        a["M"] = np.exp(a["m_lp"])
        a["t"] = t
        for h in HOLDS:
            lo, hi = t + 7 * (h - 1) * DAY, t + 7 * h * DAY
            a[f"ok_{h}"] = (a["dataiq_event_id"].map(show_day) >= hi) & (a["dataiq_event_id"].map(data_end) >= hi)
            win = W[(W.index.get_level_values("d") >= lo) & (W.index.get_level_values("d") < hi)].groupby(level=[0, 1]).sum()
            x = a.join(win, on=["dataiq_event_id", "sec"])
            a[f"exit_{h}"] = np.where((x["size"] >= 3) & a[f"ok_{h}"], np.exp(x["sum"] / x["size"]), np.nan)
        rows.append(a)
    R = pd.concat(rows, ignore_index=True)
    R.to_parquet(D11 / "section_filter_rows.parquet")
    F["section_label_match_rate"] = match
    F["section_days_with_ask_and_market_price"] = int(len(R))
    F["shows"] = int(R["dataiq_event_id"].nunique())
    F["ask_vs_section_market_median_pct"] = round(100 * float(np.expm1(np.log(R["price_min"] / R["M"]).median())), 1)
    res = {}
    for h in HOLDS:
        X = R[R[f"ok_{h}"]].copy()
        fin = FIN_M * 7 * h / 30
        X["ask"] = X["price_min"]
        X["G1"] = X["ask"] < X["M"] * np.exp(X["pred"]) * (1 - FEE) / (1 + fin)
        X["G0"] = X["ask"] < X["M"] * (1 - FEE) / (1 + fin)
        X["ALL"] = True
        X["net"] = (X[f"exit_{h}"] * (1 - FEE) - X["ask"] * (1 + fin)) / X["ask"]
        r = {"entry_days": int(X["t"].nunique()), "section_days_eligible": int(len(X))}
        for count in ("first_entry", "section_days"):
            T = {}
            for rule in RULES:
                Z = X[X[rule]]
                if count == "first_entry":
                    Z = Z.sort_values("t").drop_duplicates(["dataiq_event_id", "sec"])
                T[rule] = Z
            c = {rule: {**stats(T[rule]["net"], len(T[rule])), "shows": int(T[rule].dropna(subset=["net"])["dataiq_event_id"].nunique()),
                        "share_unusual_inputs": round(float(T[rule]["outside_training_range"].mean()), 2) if len(T[rule]) else None}
                 for rule in RULES}
            m = {k: v.dropna(subset=["net"]) for k, v in T.items()}
            c["boot_G1_beats_G0"] = boot(m["G1"], m["G0"])
            c["boot_G0_beats_ALL"] = boot(m["G0"], m["ALL"])
            c["G1_only_not_G0"] = int(len(m["G1"].merge(m["G0"][["dataiq_event_id", "sec", "t"]], how="left", indicator=True).query("_merge == 'left_only'")))
            if count == "first_entry":
                for rule in ("G1", "G0"):
                    z = m[rule]
                    c[f"{rule}_by_entry_week"] = {str(w): stats(g["net"]) for w, g in z.groupby(z["t"].dt.to_period("W-SUN"))}
                    old = z["t"] <= "2026-11-28"
                    c[f"{rule}_008_days_vs_new"] = {"27_28_nov": stats(z.loc[old, "net"]), "29_nov_on": stats(z.loc[~old, "net"])}
            r[count] = c
        if h == 1:
            p = r["first_entry"]
            r["E-1219_G1_pays"] = bool((p["G1"]["median_net_pct"] or -1) > 0)
            r["E-1220_model_adds"] = bool(p["G1"]["mean_net_pct"] is not None and p["G0"]["mean_net_pct"] is not None
                                          and p["G1"]["mean_net_pct"] > p["G0"]["mean_net_pct"] and (p["boot_G1_beats_G0"] or 0) >= 0.90)
            r["E-1221_filter_beats_all"] = bool(p["G0"]["mean_net_pct"] is not None and p["G0"]["mean_net_pct"] > p["ALL"]["mean_net_pct"]
                                                and (p["boot_G0_beats_ALL"] or 0) >= 0.90)
        res[f"hold_{h}w"] = r
    F["results"] = res
    F["outcome_status"] = "provisional: about 10% of sales reach DataIQ more than 18 days late"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "section_filter_facts.json").write_text(json.dumps(F, indent=1, default=str))
    print(json.dumps(F, indent=1, default=str))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("score", "all"):
        score()
    if step in ("test", "all"):
        test()
