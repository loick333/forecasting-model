"""Stage 3 addendum: genre and artist-size segmentation of the signals that passed G3 (D-041 item 2).

Run from the repo root (about 2 minutes):
    .venv\\Scripts\\python -W ignore research\\004-hypothesis-tests\\segmentation.py 2026-11-29
Writes outputs/<date>/segmentation_facts.json and segmentation_table.csv. Robustness only, outside the BH family.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("ht", Path(__file__).parent / "hypothesis_tests.py")
ht = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ht)

TRIAL_START = 811  # after E-482 to E-810
MIN_ARTISTS = 15
GENRE = {"Rock": "Rock", "Metal": "Rock", "Alternative": "Rock", "Folk": "Rock", "Country": "Country", "Rodeo": "Country",
         "Hip-Hop/Rap": "Hip-Hop/R&B", "R&B": "Hip-Hop/R&B", "Pop": "Pop/Dance", "Dance/Electronic": "Pop/Dance"}
# Passing signals at their passing horizons (G3, D-044; horizons from tests_facts.json d038_flags)
TESTS = [("S19", "forecast", 1), ("S19", "forecast", 7), ("S19", "forecast", 14), ("S02", "forecast", 7), ("S02", "forecast", 14),
         ("S18", "forecast", 7), ("S18", "forecast", 14), ("S20", "forecast", 14), ("dS06", "driver", 1), ("dS06", "driver", 7),
         ("dS06", "driver", 14), ("dS03", "driver", 7)]


def cochran_q(est: pd.DataFrame) -> dict:
    e = est.dropna(subset=["effect_points", "se_points"])
    if len(e) < 2:
        return {"q": None, "df": None, "p": None}
    w = 1 / e["se_points"] ** 2
    b = (w * e["effect_points"]).sum() / w.sum()
    q = float((w * (e["effect_points"] - b) ** 2).sum())
    return {"q": round(q, 3), "df": len(e) - 1, "p": round(float(stats.chi2.sf(q, len(e) - 1)), 4)}


def main(date: str) -> None:
    raw = Path("data/raw") / date
    out = ht.OUT / date
    M, ev, keep, P = ht.build(raw)
    perf = pd.read_parquet(raw / "performers.parquet", columns=["id", "category"]).set_index("id")["category"]
    M["genre"] = M["performer_id"].map(perf).map(GENRE).fillna("Other")
    tiers = pd.read_parquet(raw / "performer_tiers.parquet", columns=["performer_id", "listeners"]).set_index("performer_id")["listeners"]
    lis = pd.Series(M["performer_id"].unique()).map(tiers)
    arts = pd.Series(M["performer_id"].unique())
    cuts = lis.quantile([1 / 3, 2 / 3]).values
    size = pd.Series(np.where(lis.isna(), "unknown", np.where(lis <= cuts[0], "small", np.where(lis <= cuts[1], "medium", "large"))), index=arts.values)
    M["size"] = M["performer_id"].map(size)
    F = {"snapshot": date, "genre_groups": {k: int(v) for k, v in M.groupby("genre")["performer_id"].nunique().items()},
         "size_groups": {k: int(v) for k, v in M.groupby("size")["performer_id"].nunique().items()},
         "size_cutoffs_listeners": [round(float(c)) for c in cuts]}

    rows, summary = [], {}
    for sig, track, h in TESTS:
        pooled = ht.one_test(M, sig, h, "X+K", "headline")
        gfe = ht.one_test(M, sig, h, "X+K", "headline", add_controls=("genre",))
        rows.append({"signal": sig, "track": track, "h": h, "split": "pooled", "group": "all", **pooled})
        rows.append({"signal": sig, "track": track, "h": h, "split": "genre_fe", "group": "all", **gfe})
        res = {"pooled": pooled["effect_points"], "pooled_t": round(pooled["t"], 2),
               "genre_fe": gfe["effect_points"], "genre_fe_t": round(gfe["t"], 2)}
        for split in ("genre", "size"):
            est = []
            for grp in sorted(M[split].unique()):
                r = ht.one_test(M[M[split] == grp], sig, h, "X+K", "headline", min_artists=MIN_ARTISTS)
                rows.append({"signal": sig, "track": track, "h": h, "split": split, "group": grp, **r})
                if r["status"] == "ok":
                    est.append({"group": grp, "effect_points": r["effect_points"], "se_points": 100 * r["se"], "n": r["n"], "t": r["t"]})
            E = pd.DataFrame(est)
            agree = E[np.sign(E["effect_points"]) == np.sign(pooled["effect_points"])]["n"].sum() / E["n"].sum() if len(E) else None
            res[split] = {"groups": {e["group"]: {"effect": e["effect_points"], "t": round(e["t"], 2)} for e in est},
                          "heterogeneity": cochran_q(E),
                          "row_share_same_sign_as_pooled": None if agree is None else round(float(agree), 3)}
        res["simpson_flag"] = bool(np.sign(res["genre_fe"]) != np.sign(res["pooled"]) or
                                   any((res[s]["row_share_same_sign_as_pooled"] is not None and res[s]["row_share_same_sign_as_pooled"] < 0.5) for s in ("genre", "size")))
        summary[f"{track}/{sig}/h{h}"] = res

    R = pd.DataFrame(rows)
    R["trial"] = [f"E-{TRIAL_START + i:03d}" for i in range(len(R))]
    cols = ["trial", "signal", "track", "h", "split", "group", "status", "effect_points", "se", "t", "p", "n", "artists", "weeks"]
    R[[c for c in cols if c in R.columns]].round(6).to_csv(out / "segmentation_table.csv", index=False)
    F["results"] = summary
    F["trials"] = {"first": R["trial"].iloc[0], "last": R["trial"].iloc[-1], "count": len(R)}
    (out / "segmentation_facts.json").write_text(json.dumps(F, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: {"pooled": v["pooled"], "genre_fe": v["genre_fe"], "simpson": v["simpson_flag"],
                          "genre_Q_p": v["genre"]["heterogeneity"]["p"], "size_Q_p": v["size"]["heterogeneity"]["p"]} for k, v in summary.items()}, indent=1))
    print(F["genre_groups"], F["size_groups"], F["trials"])


if __name__ == "__main__":
    main(sys.argv[1])
