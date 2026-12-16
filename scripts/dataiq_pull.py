"""DataIQ (Automatiq analytics API) capped, read-only pull. Decision D-053.

Rules: read calls only (GET, and POST search endpoints, which only filter); never the PUT dump endpoints;
at least MIN_GAP seconds between calls (the terms ban refreshing more than once per 3 s); an honest client name;
hard cap of CAP calls across all runs (counted from the call log); stop on 401/402/403/429 or repeated 5xx;
raw pages saved unchanged and gzipped; the API key is read from .env and never printed or logged.

Usage:  python scripts/dataiq_pull.py probe | artists | catalogue | history | refresh | sales_ids | daily (with DATAIQ_OUT, DATAIQ_CAP; sales_ids and daily also DATAIQ_IDS)   (each phase is resumable)
Output: data/raw/dataiq-2026-12-05/  (git-ignored; never edited after writing)
"""
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.request
import os
from pathlib import Path

BASE = "https://api.dataiq.automatiq.com"
OUT = Path(os.environ.get("DATAIQ_OUT", "data/raw/dataiq-2026-12-05"))  # refresh pulls use their own folder (D-059)
PAGES = OUT / "pages"
LOG = OUT / "calls.jsonl"
CAP = int(os.environ.get("DATAIQ_CAP", "3000"))  # per folder; the refresh of D-059 runs with 150
MIN_GAP = 3.1
UA = "ForecastingResearchClient/1.0 (internal research; read-only)"
HEADERS_KEPT = ("retry-after", "x-ratelimit-limit", "x-ratelimit-remaining", "x-ratelimit-reset", "ratelimit-limit",
                "ratelimit-remaining", "ratelimit-reset", "x-request-id", "date", "content-length")


class StopPull(Exception):
    pass


def key() -> str:
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*DATAIQ_API_KEY\s*=\s*(.+?)\s*$", line)
        if m:
            return m.group(1).strip("'\"")
    raise StopPull("DATAIQ_API_KEY not found in .env")


_KEY = None
_last = 0.0


def calls_made() -> int:
    return sum(1 for _ in LOG.open(encoding="utf-8")) if LOG.exists() else 0


def call(method: str, path: str, tag: str, params: dict | None = None, body: dict | None = None):
    """One throttled call. Returns parsed JSON. Saves the raw body. Raises StopPull on a stop condition."""
    global _KEY, _last
    OUT.mkdir(parents=True, exist_ok=True); PAGES.mkdir(exist_ok=True)
    n = calls_made()
    if n >= CAP:
        raise StopPull(f"cap of {CAP} calls reached")
    if method == "PUT":
        raise StopPull("PUT dump endpoints are not used (D-053)")
    _KEY = _KEY or key()
    url = BASE + path
    if params:
        from urllib.parse import urlencode
        url += "?" + urlencode(params, doseq=True)
    data = json.dumps(body).encode() if body is not None else None
    wait = MIN_GAP - (time.time() - _last)
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, data=data, method=method, headers={
        "X-API-Key": _KEY, "User-Agent": UA, "Accept": "application/json", **({"Content-Type": "application/json"} if data else {})})
    t0 = time.time(); status = None; raw = b""; hdrs = {}
    for attempt in range(3):
        _last = time.time()
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                status, raw, hdrs = r.status, r.read(), {k.lower(): v for k, v in r.headers.items()}
        except urllib.error.HTTPError as e:
            status, raw, hdrs = e.code, e.read(), {k.lower(): v for k, v in e.headers.items()}
        except Exception as e:  # network error
            status, raw = -1, str(e).encode()
        secs = round(time.time() - t0, 2)
        rows = None
        parsed = None
        if status == 200:
            try:
                parsed = json.loads(raw)
                rows = len(parsed.get("items", [])) if isinstance(parsed, dict) and "items" in parsed else (len(parsed) if isinstance(parsed, (list, dict)) else None)
            except Exception:
                pass
        rec = {"n": n + attempt, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tag": tag, "method": method, "path": path,
               "params": params, "body": body, "status": status, "secs": secs, "bytes": len(raw), "rows": rows,
               "headers": {k: v for k, v in hdrs.items() if k in HEADERS_KEPT}}
        if status != 200:
            rec["error_head"] = raw[:200].decode("utf-8", "replace")
        with LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        if status == 200:
            with gzip.open(PAGES / f"{rec['n']:05d}_{tag}.json.gz", "wb") as f:
                f.write(raw)
            return parsed
        if status in (401, 402, 403, 429):
            raise StopPull(f"HTTP {status} on {path}: stopping (see calls.jsonl)")
        if attempt < 2 and (status is None or status >= 500 or status == -1):
            time.sleep(10 * (attempt + 1) ** 2)
            n = calls_made()
            if n >= CAP:
                raise StopPull("cap reached during retry")
            continue
        raise StopPull(f"HTTP {status} on {path}: not retried")
    raise StopPull("unreachable")


def paged(method, path, tag, body=None, params=None, limit=1000, max_pages=10_000):
    """All pages of a paged endpoint (offset paging). Yields items."""
    off = 0
    for p in range(max_pages):
        q = {**(params or {}), "limit": limit, "offset": off}
        r = call(method, path, f"{tag}_off{off}", params=q, body=body)
        items = r.get("items", [])
        yield from items
        total = r.get("count")
        off += limit
        if len(items) < limit or (total is not None and off >= total):
            return


def load_items(prefix: str):
    """Items already saved by earlier runs for a tag prefix (for resuming)."""
    out = []
    for f in sorted(PAGES.glob(f"*_{prefix}_off*.json.gz")):
        out += json.load(gzip.open(f)).get("items", [])
    return out


# ---------------------------------------------------------------------------------------------------------------
CORE = {"the eagles", "eagles", "p!nk", "pink", "ella langley"}


def probe():
    r = call("POST", "/v1/events", "probe_events", params={"limit": 1000, "offset": 0}, body={"date_after": "2026-11-30T00:00:00", "country": "US"})
    items = r["items"]
    print("count (US, after 2026-11-30):", r.get("count"), "| page rows:", len(items))
    from collections import Counter
    print("primary_category:", Counter(i["primary_category"] for i in items).most_common(12))
    print("secondary_category sample:", Counter(i["secondary_category"] for i in items).most_common(8))
    print("country-only count check done; calls so far:", calls_made())


def artists(live: bool = True):
    for name in ("Eagles", "P!nk", "Pink", "Ella Langley"):
        if any(f.name.endswith(".json.gz") for f in PAGES.glob(f"*_artist_{re.sub('[^a-z]', '', name.lower())}_off*")):
            continue
        for _ in paged("POST", "/v1/events", f"artist_{re.sub('[^a-z]', '', name.lower())}", body={"primary_performer": name}):
            pass
    ev = {}
    for key_ in ("eagles", "pnk", "pink", "ellalangley"):
        for i in load_items(f"artist_{key_}"):
            ev[i["id"]] = i
    core = {k: v for k, v in ev.items() if v["primary_performer"].strip().lower() in CORE}
    (OUT / "core_events.json").write_text(json.dumps(core, indent=1), encoding="utf-8")
    from collections import Counter
    print("core events:", len(core), Counter(v["primary_performer"] for v in core.values()), "| all returned:", len(ev))
    ids = list(core)
    hist_sales(ids, "core")
    for i in (ids if live else []):  # live listings: one call per event, time-stamped by the call log
        if not list(PAGES.glob(f"*_core_live_{i}.json.gz")):
            call("GET", "/v1/listings", f"core_live_{i}", params={"id": i})
    print("artists phase done; calls:", calls_made())


def covered(path: str) -> set:
    """Event ids already requested successfully on a path (from the call log)."""
    out = set()
    if LOG.exists():
        for line in LOG.open(encoding="utf-8"):
            r = json.loads(line)
            if r["path"] == path and r["status"] == 200 and r.get("body") and r["body"].get("event_id"):
                out.update(r["body"]["event_id"])
    return out


def hist_sales(ids, prefix, batch=20):
    """Daily history and sales for events, in batches; skips events already covered."""
    done_h, done_s = covered("/v1/listings/historical"), covered("/v1/sales")
    todo = [i for i in ids if i not in done_h or i not in done_s]
    for k in range(0, len(todo), batch):
        b = todo[k:k + batch]
        h = b[0][:6]
        if any(i not in done_h for i in b):
            for _ in paged("POST", "/v1/listings/historical", f"{prefix}_hist_{h}", body={"event_id": b}):
                pass
        if any(i not in done_s for i in b):
            for _ in paged("POST", "/v1/sales", f"{prefix}_sales_{h}", body={"event_id": b}):
                pass


def sales_ids():
    """Sales only (no history) for the events listed in DATAIQ_IDS (a JSON list), in batches of 20 (008 amendment 3)."""
    ids = json.loads(Path(os.environ["DATAIQ_IDS"]).read_text())
    done = covered("/v1/sales")
    todo = [i for i in ids if i not in done]
    for k in range(0, len(todo), 20):
        b = todo[k:k + 20]
        for _ in paged("POST", "/v1/sales", f"sec_sales_{b[0][:6]}", body={"event_id": b}):
            pass
    print("sales_ids phase done; calls:", calls_made())


def daily():
    """D-067 daily pull: history and sales for the events in DATAIQ_IDS (priority order from scripts/daily_ids.py),
    in batches of 20, until done or the cap (1,200 a day; one folder per day: data/raw/dataiq-daily/<date>/)."""
    ids = json.loads(Path(os.environ["DATAIQ_IDS"]).read_text())
    hist_sales(ids, "day")
    print("daily phase done; calls:", calls_made())


def catalogue():
    # concerts in the US and Canada dated 2026-11-30 to 2028-12-31 (venue-local dates)
    for country in ("US", "CA"):
        tag = f"cat_{country}"
        if (OUT / f"{tag}.done").exists():
            continue
        for _ in paged("POST", "/v1/events", tag, body={"country": country, "primary_category": "Concert", "date_after": "2026-11-30T00:00:00", "date_before": "2028-12-31T00:00:00"}):
            pass
        (OUT / f"{tag}.done").write_text("ok")
    print("catalogue phase done; calls:", calls_made())


def history():
    """History and sales for linked shows, in the priority order written by scripts/dataiq_link.py, until the cap."""
    order = json.loads((OUT.parent.parent / "derived" / "dataiq-2026-12-05" / "priority.json").read_text())
    hist_sales(order, "pri")
    print("history phase done; calls:", calls_made())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    # one process at a time (D-056): an exclusive lock file, removed on exit
    import atexit, os
    lock = OUT / "pull.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode()); os.close(fd)
    except FileExistsError:
        print("STOPPED: another pull holds", lock); sys.exit(3)
    atexit.register(lambda: lock.unlink(missing_ok=True))
    try:
        {"probe": probe, "artists": artists, "catalogue": catalogue, "history": history,
         "refresh": lambda: artists(live=False), "sales_ids": sales_ids, "daily": daily}[sys.argv[1]]()  # refresh: the three artists' events, history and sales (D-059)
    except StopPull as e:
        print("STOPPED:", e); sys.exit(2)
