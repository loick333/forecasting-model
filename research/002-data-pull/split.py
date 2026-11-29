"""Exploration (X) / confirmation (K) split (RESEARCH_PROGRAMME.md section 3).

Run from the repo root:  .venv\\Scripts\\python research\\002-data-pull\\split.py 2026-11-29

Unit: the headliner (events.performer_id), among performers with at least one
priced event in the Vivid panel (src/panel.py). Strata: modal venue tier x country
over the performer's priced events. Within a stratum, units are shuffled with a
fixed seed and alternately assigned X, K. Uses ids, capacity and country only.

Draws are append-only:
  draw 1 (seed 20261129): the 205 performers priced in ticker_series_daily, committed 02bddfc;
  draw 2 (seed 20261130): performers priced only in ticker_snapshots, missed by draw 1 (D-027).
Existing rows are never changed; only performers not yet assigned get a new draw.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.panel import vivid_daily  # noqa: E402

SEEDS = {1: 20261129, 2: 20261130}
OUT = Path("research/002-data-pull")
CSV = OUT / "sample_split.csv"


def tier(cap) -> str:
    if pd.isna(cap):
        return "unknown"
    return "small" if cap < 5000 else ("medium" if cap <= 20000 else "large")


def assign(units: pd.DataFrame, key: str, rng: np.random.Generator) -> pd.DataFrame:
    if units.empty:
        return units.assign(sample=pd.Series(dtype="object"))
    parts = []
    for _, g in units.groupby("stratum", sort=True):
        g = g.sort_values(key).iloc[rng.permutation(len(g))]
        parts.append(g.assign(sample=np.where(np.arange(len(g)) % 2 == 0, "X", "K")))
    return pd.concat(parts, ignore_index=True)


def main(date: str, check: bool = False) -> None:
    raw = Path("data/raw") / date
    events = pd.read_parquet(raw / "events.parquet", columns=["id", "performer_id", "venue_id"])
    venues = pd.read_parquet(raw / "venues.parquet", columns=["id", "country", "capacity"])
    priced_ids = vivid_daily(raw)["event_id"].dropna().unique()

    ev = events[events["id"].isin(priced_ids)].merge(venues.rename(columns={"id": "venue_id"}), on="venue_id", how="left")
    ev["stratum"] = ev["capacity"].map(tier) + " / " + ev["country"].fillna("unknown")
    if ev["performer_id"].isna().any():
        raise SystemExit("priced events without a performer: add an event-level draw before continuing")
    ev["performer_id"] = ev["performer_id"].astype("int64")
    modal = (ev.groupby(["performer_id", "stratum"]).size().rename("n").reset_index()
             .sort_values(["performer_id", "n", "stratum"], ascending=[True, False, True])
             .drop_duplicates("performer_id")[["performer_id", "stratum"]])

    old = pd.read_csv(CSV) if CSV.exists() else pd.DataFrame(columns=["unit", "unit_id", "stratum", "sample", "draw"])
    if "draw" not in old.columns:
        old["draw"] = 1
    new_units = modal[~modal["performer_id"].isin(old["unit_id"])]
    if check:
        # Verify without writing: redraw every draw in memory and compare with the file.
        ok = True
        for d, seed in SEEDS.items():
            prev = old[old["draw"] < d]["unit_id"]
            units = old[old["draw"] == d][["unit_id", "stratum"]].rename(columns={"unit_id": "performer_id"})
            redraw = assign(units, "performer_id", np.random.default_rng(seed)).set_index("performer_id")["sample"]
            same = old[old["draw"] == d].set_index("unit_id")["sample"].sort_index().equals(redraw.sort_index())
            ok &= same and not units["performer_id"].isin(prev).any()
            print(f"draw {d} (seed {seed}): {len(units)} performers, reproduced: {same}")
        print(f"unassigned priced performers: {len(new_units)}")
        raise SystemExit(0 if ok and new_units.empty else 1)
    if not new_units.empty:
        draw = int(old["draw"].max()) + 1 if len(old) else 1
        rng = np.random.default_rng(SEEDS[draw])
        add = assign(new_units, "performer_id", rng).rename(columns={"performer_id": "unit_id"})
        add = add.assign(unit="performer", draw=draw)[["unit", "unit_id", "stratum", "sample", "draw"]]
        old = pd.concat([old, add], ignore_index=True)
        old.to_csv(CSV, index=False)
        print(f"draw {draw} (seed {SEEDS[draw]}): {len(add)} new performers")
    split = old

    ev_s = ev.merge(split[["unit_id", "sample", "draw"]], left_on="performer_id", right_on="unit_id")
    ptab = pd.crosstab([split["draw"], split["stratum"]], split["sample"], margins=True)
    etab = pd.crosstab(ev_s["stratum"], ev_s["sample"], margins=True)
    md = [
        "# Sample split (append-only; existing assignments never change)", "",
        "- **Script:** `research/002-data-pull/split.py`. **Snapshot:** `docs/snapshots/2026-11-29.md`. **Cutoff C:** 2026-11-29. Everything after it in time is holdout HO-001.",
        "- **Draw 1** (2026-11-29, seed `20261129`, commit `02bddfc`): the 205 performers priced in `ticker_series_daily`.",
        "- **Draw 2** (2026-11-29, seed `20261130`, D-027): performers priced only in `ticker_snapshots`, missed by draw 1. Drawn before any Stage 2 code existed.",
        "- **Unit:** the headliner among performers with a priced event in the Vivid panel (`src/panel.py`). **Strata:** modal venue tier x country. Tiers: small < 5,000; medium 5,000 to 20,000; large > 20,000; unknown = no capacity.",
        "- **Use:** X for Stage 2 exploration. K to confirm data-found signals. X + K for pre-specified hypotheses. Full list: `research/002-data-pull/sample_split.csv`.",
        "- **Performers first priced after C** belong to the holdout period. Any later draw uses a new seed and is logged.",
        "", "## Performers per draw and stratum", "", ptab.to_markdown(), "",
        "## Priced events per stratum", "", etab.to_markdown(), "",
    ]
    Path("research/SAMPLE_SPLIT.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md[-8:]))


if __name__ == "__main__":
    main(sys.argv[1], check="--check" in sys.argv)
