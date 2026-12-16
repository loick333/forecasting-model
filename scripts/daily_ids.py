"""Priority list of DataIQ events for the daily pull (D-067: at most 1,200 calls a day, so the order matters).
1. shows held in the paper book; 2. shows in the owner's book (holdings.csv); 3. today's buy candidates and watch list;
4. every other scoreable show, busiest first; 5. other live shows with sales in the last 21 days, busiest first.
The three forward-test artists are left out (not scored, D-059).
Usage: python -m scripts.daily_ids <date> -> data/derived/live/daily_ids_<date>.json"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import dataiq, live  # noqa: E402

LIVE = Path("data/derived/live")
EXCLUDE = {"Eagles", "Pink", "P!NK", "Ella Langley"}


def main(day: str) -> None:
    t = pd.Timestamp(day)
    runs = sorted(p for p in LIVE.glob("2*") if (p / "run.json").exists() and p.name < day)
    last = runs[-1] if runs else None
    e = dataiq.events().set_index("id")
    s = live.sales()
    s = s[s["sold_at"].dt.tz_convert("America/Toronto").dt.tz_localize(None) >= t - pd.Timedelta(days=21)]
    busy = s.groupby("event_id").size()
    future = pd.to_datetime(e["local_date"]) >= t
    ok = lambda ids: [i for i in ids if i in e.index and future.get(i, False) and e.at[i, "primary_performer"] not in EXCLUDE]
    order, tiers = [], {}
    def add(name, ids):
        seen = set(order)
        new = [i for i in dict.fromkeys(ok(ids)) if i not in seen]
        order.extend(new); tiers[name] = len(new)
    if last is not None:
        ps = last / "paper_state.csv"
        add("paper_book", pd.read_csv(ps)["dataiq_event_id"].tolist() if ps.exists() and ps.stat().st_size > 5 else [])
        hd = last / "holdings.csv"
        add("owner_book", pd.read_csv(hd)["dataiq_event_id"].dropna().tolist() if hd.exists() else [])
        S = pd.read_csv(last / "shows.csv")
        S = S[S["horizon"] == "1w"]
        add("candidates_and_watch", S.loc[S["suggestion"].isin(["buy_candidate", "watch"]), "dataiq_event_id"].tolist())
        sc = S.loc[S["inputs_missing"] == 0, "dataiq_event_id"]
        add("scoreable", sorted(sc, key=lambda i: -busy.get(i, 0)))
    add("other_recent", busy.sort_values(ascending=False).index.tolist())
    out = LIVE / f"daily_ids_{day}.json"
    out.write_text(json.dumps(order))
    est = -(-len(order) // 20) * 2
    print(json.dumps({"from_run": str(last), "tiers": tiers, "events": len(order), "minimum_calls_if_one_page_each": est}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
