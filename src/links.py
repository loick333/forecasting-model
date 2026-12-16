"""Link DataIQ events to company events (measured 2026-12-05; see the reply to the UI session).
Path 1: DataIQ tm_id -> id_mapping (event, ticketmaster) -> company events.id.
Path 2: DataIQ b2b_id -> aq_tracked.aq_event_id -> aq_tracked.event_id.
link_status: agree | tm_only | aq_only | conflict | none. company_event_id is set unless conflict or none."""
from pathlib import Path

import pandas as pd


def link(dq_events: pd.DataFrame, snap: Path) -> pd.DataFrame:
    im = pd.read_parquet(snap / "id_mapping.parquet")
    tm = im[(im["entity_type"] == "event") & (im["source"] == "ticketmaster")][["source_id", "internal_id"]].astype(str)
    tm = tm.drop_duplicates("source_id").set_index("source_id")["internal_id"]
    aq = pd.read_parquet(snap / "aq_tracked.parquet", columns=["event_id", "aq_event_id"]).dropna().astype(str)
    aq = aq.drop_duplicates("aq_event_id").set_index("aq_event_id")["event_id"]
    d = dq_events[["id", "tm_id", "b2b_id"]].copy()
    p1 = d["tm_id"].astype(str).map(tm)
    p2 = d["b2b_id"].astype(str).map(aq)
    status = pd.Series("none", index=d.index)
    status[p1.notna() & p2.isna()] = "tm_only"
    status[p1.isna() & p2.notna()] = "aq_only"
    both = p1.notna() & p2.notna()
    status[both & (p1 == p2)] = "agree"
    status[both & (p1 != p2)] = "conflict"
    cid = p1.fillna(p2).where(~status.isin(["conflict", "none"]))
    return pd.DataFrame({"dataiq_event_id": d["id"], "company_event_id": cid, "link_status": status})
