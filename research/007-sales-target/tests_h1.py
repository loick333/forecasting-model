"""007 amendment 2: Stage 2 (X2) and Stage 3 (K2) for the 1-day target. Trials from E-1145, own BH family of 12.
Outputs: outputs/stage2_ic_h1.json, outputs/stage3_tests_h1.csv, outputs/stage3_facts_h1.json (deterministic)."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.inference import bh  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


H = load("hypothesis_tests", "research/004-hypothesis-tests/hypothesis_tests.py")
E = load("explore", "research/003-signal-identification/explore.py")
DER, OUT = Path("data/derived/007"), Path("research/007-sales-target/outputs")
SHOW = {"R1": "+", "R2": "+", "R3": "-", "R4": "+", "R5": "-", "R6": "+", "P18": "-", "P19": "?"}
SECTION = {"Z1": "+", "Z2": "+", "Z3": "-", "Z4": "+"}
TRIAL0 = 1145
M = pd.read_parquet(DER / "show_frame.parquet"); M = M[M["h"] == 1]
Z = pd.read_parquet(DER / "section_frame.parquet"); Z = Z[Z["h"] == 1]

ic = {s: E.ic_stats(M[M["sample"] == "X"], s, "y_adj", 1) for s in [*SHOW, "P02"]}
ic |= {s: E.ic_stats(Z[Z["sample"] == "X"], s, "y_adj", 1) for s in SECTION}
(OUT / "stage2_ic_h1.json").write_text(json.dumps(ic, indent=1, default=str))

rows, trial = [], TRIAL0
for frame, sigs, ycol in ((M, SHOW, "y"), (Z, SECTION, "y_rel")):
    for sig, exp in sigs.items():
        for v in ("headline", "raw"):
            r = H.one_test(frame, sig, 1, "K", v, ycol=ycol) or {}
            r.pop("se_all", None)
            rows.append({"trial": f"E-{trial}", "signal": sig, "level": "show" if ycol == "y" else "section", "h": 1,
                         "variant": v, "expected": exp, **r}); trial += 1
T = pd.DataFrame(rows)
fam = (T["variant"] == "headline") & (T["status"] == "ok")
T["p_bh"] = np.nan
T.loc[fam, "p_bh"] = bh(T.loc[fam, "p"].values)
T["sign_ok"] = [H.sign_ok(b, e) if pd.notna(b) else False for b, e in zip(T.get("beta", pd.Series(np.nan, index=T.index)), T["expected"])]
T["material"] = (T["effect_points"].abs() >= H.MATERIAL_POINTS) | ((T["lpm_points"].abs() >= H.MATERIAL_PROB) & (np.sign(T["lpm_points"]) == np.sign(T["effect_points"])))
raw = T[T["variant"] == "raw"].set_index("signal")["beta"]
T["raw_sign_agrees"] = [np.sign(b) == np.sign(raw.get(s, np.nan)) if v == "headline" else None for b, s, v in zip(T["beta"], T["signal"], T["variant"])]
T["passes"] = fam & (T["p_bh"] < H.Q) & T["sign_ok"] & T["material"] & (T["raw_sign_agrees"] == True)  # noqa: E712
T["t_ge_3"] = T["t"].abs() >= 3
T.to_csv(OUT / "stage3_tests_h1.csv", index=False)
F = {"trials": f"E-{TRIAL0} to E-{trial - 1}", "family": int(fam.sum()), "passes": T.loc[T["passes"], "signal"].tolist(),
     "rows_K": int((M["sample"] == "K").sum()), "artists_K": int(M.loc[M["sample"] == "K", "unit"].nunique())}
(OUT / "stage3_facts_h1.json").write_text(json.dumps(F, indent=1))
cols = ["trial", "signal", "level", "status", "n", "artists", "weeks", "effect_points", "t", "p", "p_bh", "sign_ok", "material", "passes"]
pd.set_option("display.width", 250)
print(T.loc[T["variant"] == "headline", [c for c in cols if c in T]].to_string())
print({k: (v.get("mean_ic"), v.get("t_ratio"), v.get("weeks")) for k, v in ic.items()})
print(F)
