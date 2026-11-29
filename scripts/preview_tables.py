"""Show the readable columns and a few sample rows of chosen tables. Nothing is saved.

Run from the repo root, with the tunnel open:
    .venv\\Scripts\\python -m scripts.preview_tables events ticker_series_daily

Only readable columns are selected (column-level grants), long text is cut to
40 characters, and nothing is aggregated (programme section 3: no analysis
before the sample split).
"""
import sys

import pandas as pd
from psycopg import sql

from src.db import connect

N_ROWS = 3

COLUMNS_SQL = """
select column_name, data_type
from information_schema.columns
where table_schema = 'public' and table_name = %s
  and has_column_privilege(quote_ident(table_schema) || '.' || quote_ident(table_name), column_name, 'SELECT')
order by ordinal_position
"""

# Estimated row count from planner statistics (cheap; sums partitions for partitioned tables).
ROWS_SQL = """
select coalesce(sum(c.reltuples), 0)::bigint
from pg_class c
where c.oid = to_regclass('public.' || %s)
   or c.oid in (select inhrelid from pg_inherits where inhparent = to_regclass('public.' || %s))
"""


def preview(cur, table: str) -> None:
    cur.execute(COLUMNS_SQL, (table,))
    cols = cur.fetchall()
    if not cols:
        print(f"\n=== {table}: no readable columns ===")
        return
    cur.execute(ROWS_SQL, (table, table))
    est = cur.fetchone()[0]
    names = [c[0] for c in cols]
    cur.execute(
        sql.SQL("select {} from {} limit {}").format(
            sql.SQL(", ").join(sql.Identifier(n) for n in names),
            sql.Identifier("public", table),
            sql.Literal(N_ROWS),
        )
    )
    rows = cur.fetchall()
    df = pd.DataFrame(rows, columns=names).T
    df.columns = [f"row {i + 1}" for i in range(len(rows))]
    df.insert(0, "type", [c[1] for c in cols])
    df = df.map(lambda v: (str(v)[:40] + "...") if isinstance(v, str) and len(v) > 40 else v)
    print(f"\n=== {table}: about {est:,} rows, {len(names)} readable columns ===")
    print(df.to_string())


def main(tables: list[str]) -> None:
    with connect() as conn, conn.cursor() as cur:
        for t in tables:
            preview(cur, t)


if __name__ == "__main__":
    main(sys.argv[1:])
