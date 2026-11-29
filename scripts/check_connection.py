"""Check the database connection without writing anything.

Run from the repo root:  .venv\\Scripts\\python -m scripts.check_connection

Reports: who we are, whether the session is read-only, which tables the role
can read, and any readable column whose name suggests personal data.
"""
import sys

import psycopg

from src.db import connect

PERSONAL_HINTS = ("buyer", "billing", "barcode", "email", "phone", "customer", "payment", "address")

TABLES_SQL = """
select table_schema, table_name
from information_schema.tables
where table_schema not in ('pg_catalog', 'information_schema')
  and has_any_column_privilege(quote_ident(table_schema) || '.' || quote_ident(table_name), 'SELECT')
order by 1, 2
"""

COLUMNS_SQL = """
select table_schema, table_name, column_name
from information_schema.columns
where table_schema not in ('pg_catalog', 'information_schema')
  and has_column_privilege(quote_ident(table_schema) || '.' || quote_ident(table_name), column_name, 'SELECT')
order by 1, 2, 3
"""


def main() -> int:
    try:
        conn = connect()
    except KeyError as e:
        print(f"Missing setting in .env: {e}")
        return 1
    except psycopg.OperationalError as e:
        print(f"Could not connect: {e}".strip())
        return 1

    with conn, conn.cursor() as cur:
        cur.execute("select current_user, current_database(), version()")
        user, db, version = cur.fetchone()
        cur.execute("show transaction_read_only")
        read_only = cur.fetchone()[0]
        print(f"Connected as {user} to {db}\n{version}")
        print(f"Session read-only: {read_only}")
        if read_only != "on":
            print("STOP: session is not read-only.")
            return 2

        cur.execute(TABLES_SQL)
        tables = cur.fetchall()
        print(f"\nReadable tables: {len(tables)}")
        for schema, name in tables:
            print(f"  {schema}.{name}")

        cur.execute(COLUMNS_SQL)
        flagged = [r for r in cur.fetchall() if any(h in r[2].lower() for h in PERSONAL_HINTS)]
        print(f"\nReadable columns that may hold personal data: {len(flagged)}")
        for schema, table, col in flagged:
            print(f"  {schema}.{table}.{col}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
