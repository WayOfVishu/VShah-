"""PostgreSQL access. Always pass values as query parameters, never in the SQL text."""

from pathlib import Path

import psycopg
from psycopg.rows import dict_row

SCHEMA = Path(__file__).resolve().parents[1] / "db" / "schema.sql"


def connect(url: str) -> psycopg.Connection:
    """Use as `with connect(url) as conn:`. psycopg then commits on success,
    rolls back on an error, and closes the connection either way."""
    return psycopg.connect(url, row_factory=dict_row, connect_timeout=10)  # Neon wakes from sleep first


def create_tables(url: str) -> None:
    with connect(url) as conn:
        conn.execute(SCHEMA.read_text(encoding="utf-8"))
