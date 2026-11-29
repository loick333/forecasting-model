"""Stage 1 pull: run every sql/*.sql and write a dated, immutable snapshot (constitution 8.2).

Run from the repo root, with the tunnel open:
    .venv\\Scripts\\python -m src.pull 2026-11-29

All tables are read in ONE read-only REPEATABLE READ transaction, so the snapshot is
consistent across tables even while the company's collectors keep writing.
Timestamps come back in UTC. Output: data/raw/<date>/<table>.parquet and the
manifest docs/snapshots/<date>.md (committed).
"""
import hashlib
import sys
import time
from pathlib import Path

import pandas as pd
import psycopg

from src.db import connect

CHUNK = 50_000


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def pull_table(conn: psycopg.Connection, sql_file: Path, out_dir: Path) -> dict:
    table = sql_file.stem
    query = sql_file.read_text(encoding="utf-8")
    body = query.split("\n", 1)[1].strip().rstrip(";")
    start = time.time()
    with conn.cursor() as cur:
        cur.execute(f"select count(*) from ({body}) s")
        server_rows = cur.fetchone()[0]
    frames = []
    with conn.cursor(name=f"pull_{table}") as cur:
        cur.execute(body)
        cols = None
        while rows := cur.fetchmany(CHUNK):
            cols = cols or [d.name for d in cur.description]
            frames.append(pd.DataFrame(rows, columns=cols))
        if cols is None:
            cols = [d.name for d in cur.description]
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=cols)
    out = out_dir / f"{table}.parquet"
    df.to_parquet(out, index=False)
    if len(df) != server_rows:
        raise RuntimeError(f"{table}: wrote {len(df)} rows, server has {server_rows}")
    return {
        "table": table, "rows": len(df), "columns": len(df.columns),
        "mb": out.stat().st_size / 1e6, "sha256": sha256(out),
        "sql_sha256": hashlib.sha256(query.encode("utf-8")).hexdigest(),
        "seconds": time.time() - start,
    }


def write_manifest(date: str, server_time, results: list[dict], total_s: float) -> Path:
    lines = [
        f"# Snapshot {date}", "",
        "Pulled by `src/pull.py` through the read-only connection (constitution 8.2), in one read-only REPEATABLE READ transaction.",
        f"- **Server time of the snapshot:** {server_time.isoformat()}",
        f"- **Local folder:** `data/raw/{date}/` (git-ignored)",
        f"- **Pull duration:** {total_s / 60:.1f} minutes",
        f"- **Tables:** {len(results)}, **rows:** {sum(r['rows'] for r in results):,}", "",
        "| Table | Rows | Columns | MB | Parquet SHA-256 | SQL SHA-256 | Seconds |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r['table']} | {r['rows']:,} | {r['columns']} | {r['mb']:.1f} | `{r['sha256'][:16]}` | `{r['sql_sha256'][:16]}` | {r['seconds']:.0f} |")
    path = Path("docs/snapshots") / f"{date}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main(date: str) -> None:
    out_dir = Path("data/raw") / date
    if out_dir.exists() and any(out_dir.iterdir()):
        raise SystemExit(f"{out_dir} already has files: snapshots are immutable, pick a new date")
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    results = []
    conn = connect()
    conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("set local time zone 'UTC'")
                cur.execute("select now()")
                server_time = cur.fetchone()[0]
            for sql_file in sorted(Path("sql").glob("*.sql")):
                r = pull_table(conn, sql_file, out_dir)
                results.append(r)
                print(f"{r['table']:<22} {r['rows']:>10,} rows  {r['seconds']:>5.0f}s", flush=True)
    finally:
        conn.close()
    path = write_manifest(date, server_time, results, time.time() - t0)
    print(f"Manifest: {path}")


if __name__ == "__main__":
    main(sys.argv[1])
