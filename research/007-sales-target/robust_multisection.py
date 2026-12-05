"""007 robustness, added after Stage 3 (labelled, not part of the pre-registered family): the section tests at 7 days on K2
without section rows that are the only matched section of their show (their y_rel is zero by construction). Trials E-1141 to E-1144."""
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ht", ROOT / "research/004-hypothesis-tests/hypothesis_tests.py")
H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
Z = pd.read_parquet("data/derived/007/section_frame.parquet")
Z = Z[Z.groupby(["event_id_show", "day", "h"])["event_id"].transform("size") >= 2]
out, t = {}, 1141
for sig in ("Z1", "Z2", "Z3", "Z4"):
    r = H.one_test(Z, sig, 7, "K", "headline", ycol="y_rel") or {}
    r.pop("se_all", None)
    out[f"E-{t} {sig}"] = {k: r.get(k) for k in ("status", "n", "artists", "effect_points", "t", "p")}; t += 1
Path("research/007-sales-target/outputs/robust_multisection.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
