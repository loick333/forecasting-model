"""Link DataIQ events to our own shows (by venue-local date, city and name) and write the pull priority order (D-053).

Reads: data/raw/2026-11-29 (our snapshot), data/raw/dataiq-2026-12-05/pages (catalogue + artist pages).
Writes: data/derived/dataiq-2026-12-05/{dataiq_events.parquet, link.parquet, priority.json, link_summary.json}.
Priority: (1) the three artists; (2) shows in our price panel; (3) other shows of artists we track (performer_tiers);
(4) other shows of artists in our performer table; (5) every other concert, nearest date first. "Parking" events dropped.
"""
import gzip
import json
import re
from pathlib import Path

import pandas as pd

RAW = Path("data/raw/2026-11-29")
DQ = Path("data/raw/dataiq-2026-12-05")
OUT = Path("data/derived/dataiq-2026-12-05")
OUT.mkdir(parents=True, exist_ok=True)


def norm(s) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(s).lower().replace("&", " and ")).split())


def toks(s) -> set:
    stop = {"the", "a", "an", "and", "tour", "live", "with", "in", "of", "presents", "concert", "2026", "2027", "2028", "world", "at"}
    return {w for w in norm(s).split() if w not in stop and len(w) > 1}


items = []
for f in sorted(DQ.glob("pages/*.json.gz")):
    if "_cat_" in f.name or "_artist_" in f.name:
        items += json.load(gzip.open(f)).get("items", [])
dq = pd.DataFrame(items).drop_duplicates("id")
dq = dq[~dq["name"].str.contains("parking", case=False, na=False) & ~dq["primary_performer"].str.contains("parking", case=False, na=False)]
dq["local_date"] = dq["date"].str[:10]
dq["city_n"] = dq["city"].map(norm)
dq.to_parquet(OUT / "dataiq_events.parquet")

ev = pd.read_parquet(RAW / "events.parquet")
ve = pd.read_parquet(RAW / "venues.parquet").set_index("id")
pf = pd.read_parquet(RAW / "performers.parquet").set_index("id")
ev = ev[ev["event_date"].notna()].copy()
ev["local_date"] = [d.tz_convert(tz if isinstance(tz, str) and tz else "UTC").strftime("%Y-%m-%d") for d, tz in zip(ev["event_date"], ev["timezone"])]
ev["city_n"] = ev["venue_id"].map(ve["city"]).map(norm)
ev["performer"] = ev["performer_id"].map(pf["name"])

# match: same local date and city; best token overlap between (our event name + performer) and (DataIQ name + performer)
cand = ev.merge(dq[["id", "name", "primary_performer", "local_date", "city_n"]].rename(columns={"id": "dq_id", "name": "dq_name"}),
                on=["local_date", "city_n"], how="inner")
cand["score"] = [len((toks(a) | toks(b)) & (toks(c) | toks(d))) / max(1, len(toks(b) or toks(a)))
                 for a, b, c, d in zip(cand["name"], cand["performer"], cand["dq_name"], cand["primary_performer"])]
best = cand[cand["score"] >= 0.5].sort_values("score", ascending=False).drop_duplicates("id").drop_duplicates("dq_id")
link = best[["id", "dq_id", "score", "name", "dq_name", "performer", "primary_performer", "local_date"]].rename(columns={"id": "event_id"})
link.to_parquet(OUT / "link.parquet")

ser = pd.read_parquet(RAW / "ticker_series_daily.parquet", columns=["event_id"])
snap = pd.read_parquet(RAW / "ticker_snapshots.parquet", columns=["event_id"])
in_panel = set(ser["event_id"]) | set(snap["event_id"])
tiers = set(pd.read_parquet(RAW / "performer_tiers.parquet")["performer_id"])
tracked_names = {norm(pf.loc[p, "name"]) for p in tiers if p in pf.index}
all_names = {norm(n) for n in pf["name"]}

core = json.loads((DQ / "core_events.json").read_text()) if (DQ / "core_events.json").exists() else {}
pr = {}
for i in core:
    pr[i] = 1
lk = link.set_index("dq_id")["event_id"]
for d, e in lk.items():
    pr.setdefault(d, 2 if e in in_panel else 3)
pp = dq.set_index("id")["primary_performer"].map(norm)
for d, n in pp.items():
    if d not in pr:
        pr[d] = 3 if n in tracked_names else (4 if n in all_names else 5)
dates = dq.set_index("id")["local_date"]
order = sorted(pr, key=lambda d: (pr[d], dates.get(d, "9999")))
(OUT / "priority.json").write_text(json.dumps(order))
summ = {"dataiq_concerts_after_2026_11_30": int(len(dq)),
        "our_events_with_date_on_or_after_2026_11_30": int((ev["local_date"] >= "2026-11-30").sum()),
        "linked": int(len(link)), "linked_in_price_panel": int(sum(e in in_panel for e in link["event_id"])),
        "priority_counts": pd.Series(pr).value_counts().sort_index().astype(int).rename(str).to_dict()}
(OUT / "link_summary.json").write_text(json.dumps(summ, indent=1))
print(json.dumps(summ, indent=1))
print(link.sample(min(8, len(link)), random_state=1)[["name", "dq_name", "local_date", "score"]].to_string())
