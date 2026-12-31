"""011 PLAN, data step 2: priority list for the 2026-12-26 DataIQ daily pull. First every linked DataIQ show with an AQ
section ask since 2026-11-26 (busiest first, shows already played included), then the usual daily_ids list.
Usage: python research/011-section-filter/aq_ids.py <snapshot dir> <daily_ids json> -> data/derived/011/ids_2026-12-26.json"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src import dataiq, links, live  # noqa: E402

EXCLUDE = {"Eagles", "Pink", "P!NK", "Ella Langley"}


def main(snap: Path, daily: Path) -> None:
    e = dataiq.events()
    L = links.link(e, snap)
    L = L[L["link_status"].isin(["agree", "tm_only", "aq_only"])].drop_duplicates("company_event_id").set_index("company_event_id")["dataiq_event_id"]
    ss = pd.read_parquet(snap / "section_snapshots.parquet", columns=["source", "event_id", "currency"])
    ss = ss[(ss["source"] == "aq_b2b") & ss["event_id"].notna() & (ss["currency"] == "USD")]
    ids = set(ss["event_id"].astype(int).astype(str).map(L).dropna())
    perf = e.set_index("id")["primary_performer"]
    ids = {i for i in ids if perf.get(i) not in EXCLUDE and pd.Timestamp(e.set_index("id")["local_date"].get(i)) >= pd.Timestamp("2026-12-04")}
    busy = live.sales().groupby("event_id").size()
    aq = sorted(ids, key=lambda i: -busy.get(i, 0))
    rest = [i for i in json.loads(daily.read_text()) if i not in ids]
    out = ROOT / "data/derived/011/ids_2026-12-26.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(aq + rest))
    print({"aq_shows_first": len(aq), "then_daily_list": len(rest), "total": len(aq) + len(rest)})


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
