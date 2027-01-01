"""Tests for week 2. They tell you when each part is done.

Part 1: .venv/bin/pytest -k sql
Part 2: .venv/bin/pytest -k table
Part 3: .venv/bin/pytest -k api
"""

import re
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

import main
from db import get_connection

HERE = Path(__file__).parent
client = TestClient(main.app)


# ---------- Part 1: SQL queries ----------


def run_query(number):
    """Run one answer from sql/queries.sql on fresh practice data."""
    parts = re.split(r"^-- Q(\d).*$", (HERE / "sql/queries.sql").read_text(), flags=re.M)
    query = dict(zip(parts[1::2], parts[2::2]))[str(number)]
    if not re.sub(r"--.*", "", query).strip():
        pytest.fail(f"Write your answer to Q{number} in sql/queries.sql")

    with get_connection() as conn:
        # Work in a temporary schema and undo everything afterwards.
        conn.execute("CREATE SCHEMA practice")
        conn.execute("SET LOCAL search_path TO practice")
        conn.execute((HERE / "sql/practice_data.sql").read_text())
        rows = conn.execute(query).fetchall()
        conn.rollback()
    # Only the values matter here, not the column names or the order of rows.
    return sorted((tuple(row.values()) for row in rows), key=str)


def same_rows(*rows):
    return sorted(rows, key=str)


def test_sql_q1_example():
    assert run_query(1) == same_rows(("SQL joins", 4), ("Transactions", 6), ("Deadlock", 5))


NOTES_WITH_SUBJECT = [
    ("SQL joins", "DBMS"),
    ("Indexes", "DBMS"),
    ("Transactions", "DBMS"),
    ("Deadlock", "OS"),
    ("Paging", "OS"),
    ("TCP handshake", "Networks"),
]


def test_sql_q2_notes_with_a_subject():
    assert run_query(2) == same_rows(*NOTES_WITH_SUBJECT)


def test_sql_q3_every_note():
    assert run_query(3) == same_rows(*NOTES_WITH_SUBJECT, ("Exam timetable", None))


def test_sql_q4_notes_per_subject():
    assert run_query(4) == same_rows(("DBMS", 3), ("OS", 2), ("Networks", 1), ("Maths", 0))


def test_sql_q5_subjects_with_many_pages():
    assert run_query(5) == same_rows(("DBMS", 13), ("OS", 7))


def test_sql_q6_subjects_without_notes():
    assert run_query(6) == [("Maths",)]


# ---------- Parts 2 and 3: your table and your API ----------


@pytest.fixture
def conn():
    """Build your table from schema.sql, empty, in the test database."""
    with get_connection() as conn:
        # This deletes the table, so make sure it can only be the test one.
        assert conn.info.dbname == "notes_app_test"
        conn.execute("DROP TABLE IF EXISTS notes CASCADE")
        conn.execute((HERE / "schema.sql").read_text())
        conn.commit()
        if conn.execute("SELECT to_regclass('notes') AS name").fetchone()["name"] is None:
            pytest.fail("schema.sql does not create a table called notes yet")
        conn.commit()
        conn.autocommit = True
        yield conn


def add_note(conn, title, body="Some text"):
    """Put a note straight into the database and return its id."""
    return conn.execute(
        "INSERT INTO notes (title, body) VALUES (%s, %s) RETURNING id", (title, body)
    ).fetchone()["id"]


def test_table_creates_ids(conn):
    assert add_note(conn, "First") != add_note(conn, "Second")


def test_table_id_is_the_primary_key(conn):
    row = conn.execute(
        "SELECT pg_get_constraintdef(oid) AS definition FROM pg_constraint"
        " WHERE conrelid = 'notes'::regclass AND contype = 'p'"
    ).fetchone()
    assert row is not None, "the table has no primary key"
    assert row["definition"] == "PRIMARY KEY (id)"


@pytest.mark.parametrize("title, body", [(None, "text"), ("title", None)])
def test_table_requires_title_and_body(conn, title, body):
    with pytest.raises(psycopg.errors.NotNullViolation):
        add_note(conn, title, body)


def test_table_fills_in_created_at(conn):
    add_note(conn, "First")
    created_at = conn.execute("SELECT created_at FROM notes").fetchone()["created_at"]
    assert created_at is not None
    assert created_at.tzinfo is not None, "use a type that includes the time zone"


def test_api_lists_notes_from_the_database(conn):
    assert client.get("/notes").json() == []
    add_note(conn, "First")
    add_note(conn, "Second")
    assert [note["title"] for note in client.get("/notes").json()] == ["First", "Second"]


def test_api_gets_one_note(conn):
    add_note(conn, "First")
    note_id = add_note(conn, "Second", "Hello")
    response = client.get(f"/notes/{note_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Second"
    assert response.json()["body"] == "Hello"


def test_api_missing_note_is_404(conn):
    assert client.get("/notes/999").status_code == 404
    assert client.delete("/notes/999").status_code == 404


def test_api_saves_a_new_note(conn):
    response = client.post("/notes", json={"title": "TCP", "body": "Handshake"})
    assert response.status_code == 201
    saved = conn.execute("SELECT id, title, body FROM notes").fetchall()
    assert saved == [{"id": response.json()["id"], "title": "TCP", "body": "Handshake"}]


def test_api_deletes_only_that_note(conn):
    keep = add_note(conn, "Keep")
    remove = add_note(conn, "Remove")
    assert client.delete(f"/notes/{remove}").status_code == 204
    assert conn.execute("SELECT id FROM notes").fetchall() == [{"id": keep}]


def test_api_never_reuses_an_id(conn):
    """The problem you explained in week 1."""
    new_note = {"title": "Note", "body": "Text"}
    old_id = client.post("/notes", json=new_note).json()["id"]
    client.delete(f"/notes/{old_id}")
    assert conn.execute("SELECT count(*) AS n FROM notes").fetchone()["n"] == 0
    assert client.post("/notes", json=new_note).json()["id"] != old_id


def test_api_treats_text_as_text(conn):
    """Fails if you build SQL with an f-string instead of %s."""
    title = "It's a test'); DROP TABLE notes; --"
    response = client.post("/notes", json={"title": title, "body": "x"})
    assert response.status_code == 201
    assert conn.execute("SELECT title FROM notes").fetchone()["title"] == title
