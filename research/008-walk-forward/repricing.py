"""008 amendment 4 (commit 67f3880): mix or repricing, followed listing by listing on AQ.
Usage: python research/008-walk-forward/repricing.py <company snapshot dir>
Output: research/008-walk-forward/outputs/repricing_facts.json; data/derived/008/repricing_rows.parquet"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq, links  # noqa: E402

DAY = pd.Timedelta(days=1)
D8, OUT = Path("data/derived/008"), Path("research/008-walk-forward/outputs")
EXCLUDE = {"Eagles", "Pink", "P!NK", "Ella Langley"}
ORIGINS = pd.to_datetime(["2026-11-26", "2026-11-27", "2026-11-28"])


def mean_corr(R, col, pred="pred"):
    cs = [spearmanr(g[pred], g[col]).statistic for _, g in R.groupby("d") if len(g) >= 10 and g[col].nunique() > 1]
    return float(np.mean(cs)) if cs else np.nan


def boot(R, col, pred="pred", B=2000, seed=20261206):
    shows = R["dataiq_event_id"].unique()
    g = {k: v for k, v in R.groupby("dataiq_event_id")}
    rng = np.random.default_rng(seed)
    w = []
    for _ in range(B):
        r = pd.concat([g[k] for k in rng.choice(shows, len(shows))])
        c = mean_corr(r, col, pred)
        if np.isfinite(c):
            w.append(c > 0)
    return float(np.mean(w))


def main(snap: Path) -> None:
    e = dataiq.events()
    pp = e.set_index("id")["primary_performer"]
    L = links.link(e, snap)
    L = L[L["link_status"].isin(["agree", "tm_only", "aq_only"])]
    L = L.drop_duplicates("company_event_id").set_index("company_event_id")["dataiq_event_id"]
    ad = pd.read_parquet(snap / "aq_listing_daily.parquet", columns=["snapshot_date", "listing_id", "event_id", "price"])
    ad["snapshot_date"] = pd.to_datetime(ad["snapshot_date"])
    ad = ad[ad["price"] > 0].copy()
    ad["event_id"] = ad["event_id"].astype("Int64").astype(str)
    ad["lp"] = np.log(ad["price"] / 100.0)
    ad = ad.sort_values("snapshot_date").drop_duplicates(["snapshot_date", "listing_id"], keep="last")
    rows = []
    for d in ORIGINS:
        sd = D8 / "sectiontest" / str(d.date())
        if not (sd / "shows.csv").exists():
            subprocess.run([sys.executable, "-m", "scripts.score_daily", str(d.date()), str(sd), "--dry-run"], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
        S = pd.read_csv(sd / "shows.csv")
        S = S[(S["horizon"] == "1w") & (S["inputs_missing"] == 0) & S["pred_change_pct"].notna()].set_index("dataiq_event_id")
        a, b = ad[ad["snapshot_date"] == d], ad[ad["snapshot_date"] == d + 7 * DAY]
        surv = a.merge(b[["listing_id", "lp"]], on="listing_id", suffixes=("", "_7"))
        surv["r"] = surv["lp_7"] - surv["lp"]
        g = surv.groupby("event_id")["r"].agg(repricing="median", rep_mean="mean", survivors="size")
        tot = (b.groupby("event_id")["lp"].mean() - a.groupby("event_id")["lp"].mean()).rename("total")
        n0 = a.groupby("event_id").size().rename("listings_d")
        G = g.join(tot).join(n0)
        G = G[G["survivors"] >= 5].copy()
        G["composition"] = G["total"] - G["rep_mean"]
        G["survival_share"] = G["survivors"] / G["listings_d"]
        G["dataiq_event_id"] = G.index.map(L)
        G = G[G["dataiq_event_id"].isin(S.index)]
        G = G[~G["dataiq_event_id"].map(pp).isin(EXCLUDE)]
        G["pred"] = np.log1p(G["dataiq_event_id"].map(S["pred_change_pct"]) / 100)
        G["neg_P19_R"] = -G["dataiq_event_id"].map(S["P19_R"])
        G["d"] = d
        rows.append(G.reset_index())
    R = pd.concat(rows, ignore_index=True)
    R.to_parquet(D8 / "repricing_rows.parquet")
    q = R.groupby("d")["pred"].transform(lambda x: pd.qcut(x.rank(method="first"), 5, labels=False))
    desc = {}
    for name, sel in (("top_fifth", q == 4), ("bottom_fifth", q == 0), ("all", q.notna())):
        x = R[sel]
        desc[name] = {"show_origins": int(len(x)), "repricing_median_pct": round(100 * float(np.expm1(x["repricing"].median())), 2),
                      "repricing_mean_pct": round(100 * float(np.expm1(x["rep_mean"].mean())), 2),
                      "composition_mean_pct": round(100 * float(np.expm1(x["composition"].mean())), 2),
                      "total_mean_pct": round(100 * float(np.expm1(x["total"].mean())), 2),
                      "survival_share_mean": round(float(x["survival_share"].mean()), 3),
                      "share_shows_repricing_up": round(float((x["repricing"] > 0).mean()), 3)}
    F = {"origins": [str(d.date()) for d in ORIGINS], "show_origins": int(len(R)), "shows": int(R["dataiq_event_id"].nunique()),
         "E-1208_repricing": {"mean_spearman": round(mean_corr(R, "repricing"), 4), "boot_win_share": boot(R, "repricing")},
         "E-1209_composition": {"mean_spearman": round(mean_corr(R, "composition"), 4), "boot_win_share": boot(R, "composition")},
         "described": desc,
         "P19_alone": {"repricing_spearman": round(mean_corr(R, "repricing", "neg_P19_R"), 4),
                       "composition_spearman": round(mean_corr(R, "composition", "neg_P19_R"), 4)}}
    for k in ("E-1208_repricing", "E-1209_composition"):
        F[k]["verdict"] = bool(F[k]["mean_spearman"] > 0 and F[k]["boot_win_share"] >= 0.90)
    (OUT / "repricing_facts.json").write_text(json.dumps(F, indent=1, default=str))
    print(json.dumps(F, indent=1, default=str))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
