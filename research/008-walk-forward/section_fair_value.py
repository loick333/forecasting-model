"""008 amendment 3 (commit 64218c2): fair value, section by section. Outcomes use sales after the 2026-11-29 cutoff
(HO-001 watched, D-064); model inputs at entry use only sales inserted before the entry day.
Usage: python research/008-walk-forward/section_fair_value.py <company snapshot dir>
Output: research/008-walk-forward/outputs/section_fair_value_facts.json; data/derived/008/section_test_rows.parquet"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq, links  # noqa: E402

DAY = pd.Timedelta(days=1)
FEE, FIN_WEEK = 0.068, 0.01 * 7 / 30
PULLS = [dataiq.PULL, Path("data/raw/dataiq-2026-12-05-sections")]
D8, OUT = Path("data/derived/008"), Path("research/008-walk-forward/outputs")
EXCLUDE = {"Eagles", "Pink", "P!NK", "Ella Langley"}
norm = lambda x: re.sub(r"[^A-Z0-9]", "", str(x).upper())


def boot_by_show(df, a, b, B=2000, seed=20261205):
    """Share of show-resamples in which the mean net of rule a's trades beats rule b's."""
    shows = df["dataiq_event_id"].unique()
    g = {k: v for k, v in df.groupby("dataiq_event_id")}
    rng = np.random.default_rng(seed)
    wins = []
    for _ in range(B):
        r = pd.concat([g[k] for k in rng.choice(shows, len(shows))])
        ma, mb = r.loc[r[a], "net"].mean(), r.loc[r[b], "net"].mean()
        if np.isfinite(ma) and np.isfinite(mb):
            wins.append(ma > mb)
    return float(np.mean(wins)) if wins else np.nan


def complete_events(pull: Path) -> set:
    """Events whose sales batch finished paging (last page shorter than the page limit). The pull hit its 300-call
    cap mid-batch, so events of an unfinished batch are left out (deviation forced by the cap, reported)."""
    calls = [json.loads(l) for l in (pull / "calls.jsonl").open(encoding="utf-8")]
    by = {}
    for c in calls:
        if c["path"] == "/v1/sales" and c["status"] == 200:
            by.setdefault(c["tag"].rsplit("_off", 1)[0], []).append(c)
    done = set()
    for cs in by.values():
        last = cs[-1]
        lim = (last.get("params") or {}).get("limit", 1000)
        if last.get("rows") is not None and last["rows"] < lim:
            done.update(last["body"]["event_id"])
    return done


def main(snap: Path) -> None:
    s = pd.concat([dataiq.sales(pull=p, cutoff=None) for p in PULLS if p.exists()]).drop_duplicates("id")
    s = s[s["price_per_ticket"] > 0].copy()
    s["lp"] = np.log(s["price_per_ticket"])
    s["d"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    s["ins"] = s["inserted_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None)
    s["sec"] = s["section"].map(norm)
    sec_pull = dataiq.sales(pull=PULLS[1], cutoff=None)
    data_end = sec_pull["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None).max().normalize()  # last full day is data_end - 1
    days = [t for t in pd.date_range("2026-11-27", "2026-11-29") if t + 7 * DAY <= data_end]
    e = dataiq.events()
    L = links.link(e, snap)
    L = L[L["link_status"].isin(["agree", "tm_only", "aq_only"])].set_index("company_event_id")["dataiq_event_id"]
    L = L[~L.index.duplicated()]
    ss = pd.read_parquet(snap / "section_snapshots.parquet", columns=["source", "as_of", "event_id", "section", "price_min", "aip_min", "currency"])
    ss = ss[ss["event_id"].notna()].copy()
    ss["event_id"] = ss["event_id"].astype(int).astype(str)
    ss["day"] = ss["as_of"].dt.tz_convert("America/Toronto").dt.tz_localize(None).dt.normalize()
    done = complete_events(PULLS[1])
    facts = {"events_with_complete_new_sales": len(done), "entry_days": [str(t.date()) for t in days], "data_end_exclusive": str(data_end.date()),
             "cad_share_dropped": round(float((ss["currency"] != "USD").mean()), 3)}
    ss = ss[ss["currency"] == "USD"]
    ss["dataiq_event_id"] = ss["event_id"].map(L)
    ss = ss[ss["dataiq_event_id"].notna() & ss["dataiq_event_id"].isin(done)]
    ss = ss[~ss["dataiq_event_id"].map(e.set_index("id")["primary_performer"]).isin(EXCLUDE)]
    ss["sec"] = ss["section"].map(norm)
    rows = []
    for t in days:
        sd = D8 / "sectiontest" / str(t.date())
        if not (sd / "shows.csv").exists():
            subprocess.run([sys.executable, "-m", "scripts.score_daily", str(t.date()), str(sd), "--dry-run"], check=True, cwd=ROOT,
                           stdout=subprocess.DEVNULL)
        S = pd.read_csv(sd / "shows.csv")
        S = S[(S["horizon"] == "1w") & (S["inputs_missing"] == 0) & S["pred_change_pct"].notna()].set_index("dataiq_event_id")
        a = ss[ss["day"] == t - DAY].sort_values("as_of").groupby(["source", "dataiq_event_id", "sec"]).last().reset_index()
        K = s[(s["ins"] < t) & (s["d"] >= t - 7 * DAY) & (s["d"] < t)]
        Mk = K.groupby(["event_id", "sec"])["lp"].agg(["mean", "size"])
        E = s[(s["d"] >= t) & (s["d"] < t + 7 * DAY)].groupby(["event_id", "sec"])["lp"].agg(["mean", "size"])
        a["has_sales_sec"] = pd.MultiIndex.from_frame(a[["dataiq_event_id", "sec"]]).isin(Mk.index)
        facts.setdefault("section_label_match_rate", {})[str(t.date())] = round(float(a["has_sales_sec"].mean()), 3)
        a = a.join(Mk.rename(columns={"mean": "m_lp", "size": "n_before"}), on=["dataiq_event_id", "sec"])
        a = a.join(E.rename(columns={"mean": "e_lp", "size": "n_after"}), on=["dataiq_event_id", "sec"])
        a = a[(a["n_before"] >= 3) & a["dataiq_event_id"].isin(S.index)].copy()
        a["pred"] = np.log1p(a["dataiq_event_id"].map(S["pred_change_pct"]) / 100)
        a["outside_training_range"] = a["dataiq_event_id"].map(S["outside_training_range"])
        a["M"] = np.exp(a["m_lp"]); a["FV"] = a["M"] * np.exp(a["pred"])
        a["sell"] = np.where(a["n_after"] >= 3, np.exp(a["e_lp"]), np.nan)
        a["t"] = t
        rows.append(a)
    R = pd.concat(rows, ignore_index=True)
    R.to_parquet(D8 / "section_test_rows.parquet")
    out = {}
    for name, src, col in (("primary_aq_b2b", "aq_b2b", "price_min"), ("vivid_price_min", "ticker:vs", "price_min"), ("vivid_all_in", "ticker:vs", "aip_min")):
        X = R[(R["source"] == src) & (R[col] > 0)].copy()
        X["ask"] = X[col]
        X["G1"] = X["ask"] < X["FV"] * (1 - FEE) / (1 + FIN_WEEK)
        X["G0"] = X["ask"] < X["M"] * (1 - FEE) / (1 + FIN_WEEK)
        X["ALL"] = True
        X["net"] = (X["sell"] * (1 - FEE) - X["ask"] * (1 + FIN_WEEK)) / X["ask"]
        Xm = X[X["net"].notna()]
        r = {"rows_with_ask": int(len(X)), "measurable_outcome": int(len(Xm)), "shows": int(Xm["dataiq_event_id"].nunique()),
             "ask_vs_section_market_median_pct": round(100 * float(np.expm1(np.log(X["ask"] / X["M"]).median())), 1)}
        for rule in ("G1", "G0", "ALL"):
            z = Xm.loc[Xm[rule], "net"]
            r[rule] = {"trades": int(len(z)), "shows": int(Xm.loc[Xm[rule], "dataiq_event_id"].nunique()),
                       "median_net_pct": round(100 * float(z.median()), 2) if len(z) else None,
                       "mean_net_pct": round(100 * float(z.mean()), 2) if len(z) else None,
                       "share_positive": round(float((z > 0).mean()), 3) if len(z) else None,
                       "unmeasurable": int(X[rule].sum() - len(z))}
        r["G1_only_not_G0"] = int((Xm["G1"] & ~Xm["G0"]).sum()); r["G0_only_not_G1"] = int((Xm["G0"] & ~Xm["G1"]).sum())
        r["boot_G1_beats_G0"] = boot_by_show(Xm, "G1", "G0")
        r["boot_G0_beats_ALL"] = boot_by_show(Xm, "G0", "ALL")
        if name == "primary_aq_b2b":
            r["E-1205_G1_pays"] = bool(r["G1"]["median_net_pct"] is not None and r["G1"]["median_net_pct"] > 0)
            r["E-1206_model_adds"] = bool(r["G1"]["mean_net_pct"] is not None and r["G0"]["mean_net_pct"] is not None
                                          and r["G1"]["mean_net_pct"] > r["G0"]["mean_net_pct"] and r["boot_G1_beats_G0"] >= 0.90)
            r["E-1207_filter_beats_all"] = bool(r["G0"]["mean_net_pct"] is not None and r["G0"]["mean_net_pct"] > r["ALL"]["mean_net_pct"]
                                                and r["boot_G0_beats_ALL"] >= 0.90)
        out[name] = r
    facts["results"] = out
    facts["outcome_status"] = "provisional: about 10% of sales reach DataIQ more than 18 days late"
    (OUT / "section_fair_value_facts.json").write_text(json.dumps(facts, indent=1, default=str))
    print(json.dumps(facts, indent=1, default=str))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
