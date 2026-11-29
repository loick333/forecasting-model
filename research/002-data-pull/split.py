"""Draw the exploration (X) / confirmation (K) split (RESEARCH_PROGRAMME.md section 3).

Run once, from the repo root:  .venv\\Scripts\\python research\\002-data-pull\\split.py 2026-11-29

Unit: the performer (headliner, events.performer_id), among performers with at
least one priced event (a Vivid series in ticker_series_daily). Strata: the
performer's modal venue tier x country over its priced events. Within each
stratum, performers are shuffled with a fixed seed and alternately assigned X, K.
Priced events with no performer are split the same way, by event.
Uses only ids, venue capacity and country: no prices are read.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261129
OUT = Path("research/002-data-pull")


def tier(cap) -> str:
    if pd.isna(cap):
        return "unknown"
    return "small" if cap < 5000 else ("medium" if cap <= 20000 else "large")


def assign(units: pd.DataFrame, key: str, rng: np.random.Generator) -> pd.DataFrame:
    if units.empty:
        return units.assign(sample=pd.Series(dtype="object"))
    parts = []
    for stratum, g in units.groupby("stratum", sort=True):
        g = g.sort_values(key).iloc[rng.permutation(len(g))]
        g = g.assign(sample=np.where(np.arange(len(g)) % 2 == 0, "X", "K"))
        parts.append(g)
    return pd.concat(parts, ignore_index=True)


def main(date: str) -> None:
    raw = Path("data/raw") / date
    events = pd.read_parquet(raw / "events.parquet", columns=["id", "performer_id", "venue_id"])
    venues = pd.read_parquet(raw / "venues.parquet", columns=["id", "country", "capacity"])
    priced_ids = pd.read_parquet(raw / "ticker_series_daily.parquet", columns=["event_id", "source"])
    priced_ids = priced_ids.loc[priced_ids["source"] == "vs", "event_id"].dropna().unique()

    ev = events[events["id"].isin(priced_ids)].merge(
        venues.rename(columns={"id": "venue_id"}), on="venue_id", how="left")
    ev["tier"] = ev["capacity"].map(tier)
    ev["country"] = ev["country"].fillna("unknown")
    ev["stratum"] = ev["tier"] + " / " + ev["country"]

    rng = np.random.default_rng(SEED)

    with_perf = ev.dropna(subset=["performer_id"]).copy()
    with_perf["performer_id"] = with_perf["performer_id"].astype("int64")
    modal = (with_perf.groupby(["performer_id", "stratum"]).size().rename("n").reset_index()
             .sort_values(["performer_id", "n", "stratum"], ascending=[True, False, True])
             .drop_duplicates("performer_id"))
    perf_split = assign(modal[["performer_id", "stratum"]], "performer_id", rng)

    no_perf = ev[ev["performer_id"].isna()][["id", "stratum"]].rename(columns={"id": "event_id"})
    ev_split = assign(no_perf, "event_id", rng)

    perf_split.assign(unit="performer").rename(columns={"performer_id": "unit_id"})[
        ["unit", "unit_id", "stratum", "sample"]].pipe(
        lambda d: pd.concat([d, ev_split.assign(unit="event_without_performer").rename(
            columns={"event_id": "unit_id"})[["unit", "unit_id", "stratum", "sample"]]]))\
        .to_csv(OUT / "sample_split.csv", index=False)

    # Event-level view, to report balance.
    ev_s = with_perf.merge(perf_split[["performer_id", "sample"]], on="performer_id")
    ev_s = pd.concat([ev_s, ev[ev["performer_id"].isna()].merge(
        ev_split[["event_id", "sample"]], left_on="id", right_on="event_id")])
    tab = pd.crosstab(ev_s["stratum"], ev_s["sample"], margins=True)
    ptab = pd.crosstab(perf_split["stratum"], perf_split["sample"], margins=True)

    md = [
        "# Sample split (written once; never redraw)", "",
        f"- **Drawn:** {date}, by `research/002-data-pull/split.py`, seed `{SEED}`.",
        f"- **Snapshot:** `docs/snapshots/{date}.md`. **Cutoff C:** {date}. Everything after it in time is holdout HO-001.",
        "- **Unit:** the headliner (`events.performer_id`) among performers with at least one priced event (Vivid series). Priced events with no performer are split by event.",
        "- **Strata:** the performer's modal venue tier x country over its priced events. Tiers: small < 5,000; medium 5,000 to 20,000; large > 20,000; unknown = no capacity.",
        "- **Use:** X for Stage 2 exploration. K to confirm data-found signals. X + K for pre-specified hypotheses. Full list: `research/002-data-pull/sample_split.csv`.",
        "- **New performers** that appear after C belong to the holdout period only. If a split is ever needed for them, it is drawn with a new seed and logged.",
        "", "## Performers per stratum", "", ptab.to_markdown(), "",
        "## Priced events per stratum (by the sample of their unit)", "", tab.to_markdown(), "",
        f"Events without a performer: {len(no_perf):,} (split by event).", "",
    ]
    Path("research/SAMPLE_SPLIT.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1])
