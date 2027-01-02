"""Shared test setup. Every test uses the test database, never your real notes."""

import os
from pathlib import Path

import pytest

os.environ["DATABASE_URL"] = "postgresql:///notes_app_test"

from db import get_connection  # noqa: E402 (the address above must be set first)

SCHEMA = Path(__file__).parent / "schema.sql"


@pytest.fixture
def conn():
    """Build your table from schema.sql, empty, in the test database."""
    with get_connection() as conn:
        # This deletes the table, so make sure it can only be the test one.
        assert conn.info.dbname == "notes_app_test"
        conn.execute("DROP TABLE IF EXISTS notes CASCADE")
        conn.execute(SCHEMA.read_text())
        conn.commit()
        if conn.execute("SELECT to_regclass('notes') AS name").fetchone()["name"] is None:
            pytest.fail("schema.sql does not create a table called notes yet")
        conn.commit()
        conn.autocommit = True
        yield conn
