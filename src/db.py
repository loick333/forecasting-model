"""Read-only connection to the company database (constitution 8.2).

Goes through the Cloudflare Access tunnel, which must be open first:
    cloudflared access tcp --hostname db.bas-canada.ca --url localhost:15432
Credentials come from .env (never committed). Every session is forced read-only
and every statement is capped at 5 minutes, so a pull can't write or hog the
company's PC.
"""
import os

import psycopg
from dotenv import load_dotenv

STATEMENT_TIMEOUT_MS = 300_000


def connect() -> psycopg.Connection:
    load_dotenv()
    conn = psycopg.connect(
        host=os.environ["BAS_DB_HOST"],
        port=os.environ.get("BAS_DB_PORT", "5432"),
        dbname=os.environ["BAS_DB_NAME"],
        user=os.environ["BAS_DB_USER"],
        password=os.environ["BAS_DB_PASSWORD"],
        connect_timeout=10,
        application_name="bas-research-pull",
        options=f"-c default_transaction_read_only=on -c statement_timeout={STATEMENT_TIMEOUT_MS}",
    )
    conn.read_only = True
    return conn
