"""Viewing only (D-059): export the three artists' DataIQ sales by show, level, section and day for the page,
including sales after the 2026-11-29 cutoff from the refresh pull. Nothing here is estimated or scored; these rows
never enter a model (HO-001 and D-054 unaffected).
Usage: python research/007-sales-target/view_export.py <out_dir>"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src import dataiq  # noqa: E402

REFRESH = Path("data/raw/dataiq-refresh-2026-12-05")


def level(zone) -> str:
    z = str(zone).upper().replace(" ", "")
    if z in ("100S", "200S", "300S", "400S", "500S"):
        return z[:3] + "s"
    if z in ("FLOOR", "GA", "UDGA", "PCGA", "UNDERDOGS", "UNDERDOG", "PARTYCRASHERS", "PIT", "GENERALADMISSION", "FLR"):
        return "Floor/GA"
    return "Other"


def main(out: Path) -> None:
    core = json.loads((REFRESH / "core_events.json").read_text())
    s = pd.concat([dataiq.sales(pull=REFRESH, cutoff=None), dataiq.sales(pull=dataiq.PULL, cutoff=None)]).drop_duplicates("id")
    s = s[s["event_id"].isin(core) & (s["price_per_ticket"] > 0)].copy()
    s["artist"] = s["event_id"].map(lambda k: core[k]["primary_performer"]).replace({"Pink": "P!NK"})
    s["show"] = s["event_id"].map(lambda k: core[k]["date"][:10])
    s["city"] = s["event_id"].map(lambda k: f"{core[k]['venue']}, {core[k]['city']}")
    s["level"] = s["zone"].map(level)
    s["section"] = s["section"].astype(str).str.strip().str.upper()
    s["day"] = s["sold_at"].dt.tz_convert("America/Toronto").dt.strftime("%Y-%m-%d")
    s["rev"] = s["price_per_ticket"] * s["total_qty"]
    g = s.groupby(["artist", "show", "city", "level", "section", "day"]).agg(tickets=("total_qty", "sum"), sales=("id", "size"), revenue=("rev", "sum")).reset_index()
    g["revenue"] = g["revenue"].round(2)
    g["after_cutoff"] = (g["day"] > "2026-11-29").astype(int)
    out.mkdir(parents=True, exist_ok=True)
    g.to_csv(out / "three_artists_sales_daily.csv", index=False)
    ev = pd.DataFrame([{"artist": v["primary_performer"].replace("Pink", "P!NK"), "show": v["date"][:10], "venue": v["venue"], "city": v["city"], "country": v["country"]} for v in core.values()])
    print(ev.groupby("artist").agg(shows=("show", "size"), first=("show", "min"), last=("show", "max"), venues=("venue", "nunique")).to_string())
    print(g.groupby(["artist", "after_cutoff"]).agg(tickets=("tickets", "sum"), days=("day", "nunique"), first=("day", "min"), last=("day", "max")).to_string())
    print("rows", len(g), "bytes", (out / "three_artists_sales_daily.csv").stat().st_size)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
