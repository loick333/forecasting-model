"""Write one SELECT per table into sql/, listing every readable column explicitly.

Run from the repo root, with the tunnel open:
    .venv\\Scripts\\python -m scripts.generate_pull_sql events venues ...

jsonb/json columns are cast to text (Parquet-safe). Partitioned tables are read
through their parent only, so partitions are never pulled twice. Free-text note
columns have email addresses and phone numbers redacted on the server, so they
never reach this machine (constitution 8.3).
"""
import sys
from pathlib import Path

from src.db import connect

COLUMNS_SQL = """
select column_name, data_type
from information_schema.columns
where table_schema = 'public' and table_name = %s
  and has_column_privilege(quote_ident(table_schema) || '.' || quote_ident(table_name), column_name, 'SELECT')
order by ordinal_position
"""


EMAIL_RE = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
PHONE_RE = r"\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}"  # North American numbers; strict so seat ranges survive


def redacted(ident: str) -> str:
    inner = f"regexp_replace({ident}, '{EMAIL_RE}', '[email removed]', 'g')"
    return f"regexp_replace({inner}, '{PHONE_RE}', '[phone removed]', 'g') as {ident}"


def select_for(table: str, cols: list[tuple[str, str]]) -> str:
    parts = []
    for name, dtype in cols:
        ident = f'"{name}"'
        if dtype in ("json", "jsonb"):
            parts.append(f"{ident}::text as {ident}")
        elif "note" in name.lower() and dtype in ("text", "character varying"):
            parts.append(redacted(ident))
        else:
            parts.append(ident)
    return f"-- {table}: generated from column-level grants; do not edit by hand\nselect\n  " + ",\n  ".join(parts) + f"\nfrom public.\"{table}\";\n"


def main(tables: list[str]) -> None:
    out = Path("sql")
    with connect() as conn, conn.cursor() as cur:
        for t in tables:
            cur.execute(COLUMNS_SQL, (t,))
            cols = cur.fetchall()
            if not cols:
                print(f"SKIP {t}: no readable columns")
                continue
            (out / f"{t}.sql").write_text(select_for(t, cols), encoding="utf-8")
            print(f"{t}: {len(cols)} columns")


if __name__ == "__main__":
    main(sys.argv[1:])
