"""Connection and schema helpers."""

from __future__ import annotations

import os
from importlib import resources

import psycopg

DEFAULT_DSN = "postgresql://ledger:ledger@localhost:55432/ledger"  # D-003


def dsn() -> str:
    return os.environ.get("LEDGER_DSN", DEFAULT_DSN)


def connect(autocommit: bool = False) -> psycopg.Connection:
    return psycopg.connect(dsn(), autocommit=autocommit)


def reset_schema(conn: psycopg.Connection) -> None:
    """Drop and recreate every ledger table so each run starts from the same state."""
    sql = resources.files("ledger").joinpath("schema.sql").read_text()
    with conn.transaction():
        conn.execute("DROP TABLE IF EXISTS entries, transfers, accounts CASCADE")
        conn.execute(sql)
