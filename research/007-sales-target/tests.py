"""007 Stages 2 and 3, as PLAN.md specifies. Stage 2: mean weekly IC on X2 only. Stage 3: one_test on K2 only, once.
Outputs: outputs/stage2_ic.json, outputs/stage3_tests.csv, outputs/stage3_facts.json, outputs/levels.json (deterministic)."""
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
DER = Path("data/derived/007")
OUT = Path("research/007-sales-target/outputs")
HS = (7, 14, 28)
H.DK_LAGS.setdefault(28, 4)  # not in 004 (no 28-day horizon); same rule as 14 days (one lag per overlapping week)
SHOW = {"R1": "+", "R2": "+", "R3": "-", "R4": "+", "R5": "-", "R6": "+", "P18": "-", "P19": "?"}
SECTION = {"Z1": "+", "Z2": "+", "Z3": "-", "Z4": "+"}
TRIAL0 = 1069

M = pd.read_parquet(DER / "show_frame.parquet")
Z = pd.read_parquet(DER / "section_frame.parquet")

# Stage 2: X2 only
ic = {}
for sig in [*SHOW, "P02"]:
    for h in HS:
        ic[f"{sig}/h{h}"] = E.ic_stats(M[(M["h"] == h) & (M["sample"] == "X")], sig, "y_adj", h)
for sig in SECTION:
    for h in HS:
        ic[f"{sig}/h{h}"] = E.ic_stats(Z[(Z["h"] == h) & (Z["sample"] == "X")], sig, "y_adj", h)
(OUT / "stage2_ic.json").write_text(json.dumps(ic, indent=1, default=str))

# Z5: seat levels, described (no test): mean y_rel by level, both halves
lv = {}
for (smp, h, l), g in Z.groupby(["sample", "h", "Z5"]):
    lv.setdefault(f"{smp}/h{h}", {})[l] = {"rows": int(len(g)), "artists": int(g["unit"].nunique()),
                                           "mean_pct": round(100 * float(np.expm1(g["y_rel"].mean())), 2),
                                           "median_pct": round(100 * float(np.expm1(g["y_rel"].median())), 2),
                                           "share_beating_show": round(float((g["y_rel"] > 0).mean()), 3)}
(OUT / "levels.json").write_text(json.dumps(lv, indent=1))

# Stage 3: K2 only
rows, trial = [], TRIAL0
for frame, sigs, ycol in ((M, SHOW, "y"), (Z, SECTION, "y_rel")):
    for sig, exp in sigs.items():
        for h in HS:
            for v in ("headline", "raw"):
                r = H.one_test(frame, sig, h, "K", v, ycol=ycol) or {}
                r.pop("se_all", None)
                rows.append({"trial": f"E-{trial}", "signal": sig, "level": "show" if ycol == "y" else "section",
                             "h": h, "variant": v, "expected": exp, **r}); trial += 1
T = pd.DataFrame(rows)
fam = (T["variant"] == "headline") & (T["h"] == 7) & (T["status"] == "ok")
T["p_bh"] = np.nan
T.loc[fam, "p_bh"] = bh(T.loc[fam, "p"].values)
T["sign_ok"] = [H.sign_ok(b, e) if pd.notna(b) else False for b, e in zip(T["beta"], T["expected"])]
T["material"] = (T["effect_points"].abs() >= H.MATERIAL_POINTS) | ((T["lpm_points"].abs() >= H.MATERIAL_PROB) & (np.sign(T["lpm_points"]) == np.sign(T["effect_points"])))
raw = T[T["variant"] == "raw"].set_index(["signal", "h"])["beta"]
T["raw_sign_agrees"] = [np.sign(b) == np.sign(raw.get((s, h), np.nan)) if v == "headline" else None for b, s, h, v in zip(T["beta"], T["signal"], T["h"], T["variant"])]
T["passes"] = fam & (T["p_bh"] < H.Q) & T["sign_ok"] & T["material"] & (T["raw_sign_agrees"] == True)  # noqa: E712
T["t_ge_3"] = T["t"].abs() >= 3
T.to_csv(OUT / "stage3_tests.csv", index=False)
F = {"trials": f"E-{TRIAL0} to E-{trial - 1}", "family_7d": int(fam.sum()), "passes": T.loc[T["passes"], "signal"].tolist()}
(OUT / "stage3_facts.json").write_text(json.dumps(F, indent=1))

cols = ["trial", "signal", "level", "h", "variant", "status", "n", "artists", "weeks", "effect_points", "t", "p", "p_bh", "sign_ok", "material", "raw_sign_agrees", "passes"]
pd.set_option("display.width", 250)
print(T.loc[T["variant"] == "headline", [c for c in cols if c in T]].to_string())
print({k: (v.get("mean_ic"), v.get("t_ratio"), v.get("weeks")) for k, v in ic.items()})
print(json.dumps(lv, indent=1))
print(F)
