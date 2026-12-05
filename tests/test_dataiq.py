"""The DataIQ loader must drop every row after the cutoff before any caller sees it (D-054, HO-001)."""
import gzip
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import dataiq  # noqa: E402


def _page(d: Path, name: str, items: list) -> None:
    (d / "pages").mkdir(parents=True, exist_ok=True)
    with gzip.open(d / "pages" / name, "wb") as f:
        f.write(json.dumps({"items": items, "count": len(items)}).encode())


def test_history_and_sales_stop_at_the_cutoff(tmp_path):
    _page(tmp_path, "00001_core_hist_abc_off0.json.gz", [
        {"event_id": "e1", "date": "2026-11-29", "sg_qty": 1, "sg_get_in": 10.0, "td_qty": None, "td_get_in": None, "tn_qty": None, "tn_get_in": None},
        {"event_id": "e1", "date": "2026-11-30", "sg_qty": 1, "sg_get_in": 99.0, "td_qty": None, "td_get_in": None, "tn_qty": None, "tn_get_in": None}])
    _page(tmp_path, "00002_core_sales_abc_off0.json.gz", [
        # sold before the cutoff but inserted after midnight Toronto on 2026-11-30: not yet knowable, dropped
        {"id": "s1", "inserted_at": "2026-11-30T05:30:00+00:00", "event_id": "e1", "total_qty": 2, "total_sales": 200.0,
         "invoice_date": "2026-11-29", "invoice_datetime_utc": "2026-11-29T23:00:00+00:00", "exchange": "x", "zone": "z", "section": "1"},
        {"id": "s2", "inserted_at": "2026-11-30T04:30:00+00:00", "event_id": "e1", "total_qty": 1, "total_sales": 50.0,
         "invoice_date": "2026-11-29", "invoice_datetime_utc": "2026-11-29T22:00:00+00:00", "exchange": "x", "zone": "z", "section": "1"}])
    h = dataiq.history(tmp_path)
    assert h["date"].max() == pd.Timestamp("2026-11-29") and len(h) == 1
    s = dataiq.sales(tmp_path)
    assert list(s["id"]) == ["s2"]  # 04:30 UTC is 23:30 Toronto on 2026-11-29
    assert len(dataiq.history(tmp_path, cutoff=None)) == 2
