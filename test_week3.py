"""Tests for week 3. They tell you when each part is done.

Part 1: .venv/bin/pytest -k check
Part 2: .venv/bin/pytest -k edit
Part 3: .venv/bin/pytest -k search
"""

import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


def add_note(conn, title, body="Some text"):
    """Put a note straight into the database and return its id."""
    return conn.execute(
        "INSERT INTO notes (title, body) VALUES (%s, %s) RETURNING id", (title, body)
    ).fetchone()["id"]


def all_notes(conn):
    return conn.execute("SELECT id, title, body FROM notes ORDER BY id").fetchall()


# ---------- Part 1: input checks ----------


@pytest.mark.parametrize(
    "title", ["", "   ", "x" * 201], ids=["empty", "only-spaces", "too-long"]
)
def test_check_rejects_a_bad_title(conn, title):
    response = client.post("/notes", json={"title": title, "body": "Text"})
    assert response.status_code == 422
    assert all_notes(conn) == []


@pytest.mark.parametrize(
    "body", ["", "   ", "x" * 10_001], ids=["empty", "only-spaces", "too-long"]
)
def test_check_rejects_a_bad_body(conn, body):
    response = client.post("/notes", json={"title": "Title", "body": body})
    assert response.status_code == 422
    assert all_notes(conn) == []


def test_check_accepts_the_longest_allowed_note(conn):
    response = client.post("/notes", json={"title": "x" * 200, "body": "y" * 10_000})
    assert response.status_code == 201


def test_check_removes_spaces_at_both_ends(conn):
    client.post("/notes", json={"title": "  TCP  ", "body": "  Three-way handshake  "})
    assert all_notes(conn)[0]["title"] == "TCP"
    assert all_notes(conn)[0]["body"] == "Three-way handshake"


# ---------- Part 2: edit a note ----------


def test_edit_changes_title_and_body(conn):
    note_id = add_note(conn, "Old title", "Old text")
    response = client.put(f"/notes/{note_id}", json={"title": "New title", "body": "New text"})
    assert response.status_code == 200
    expected = {"id": note_id, "title": "New title", "body": "New text"}
    assert response.json() == expected
    assert all_notes(conn) == [expected]


def test_edit_leaves_other_notes_alone(conn):
    other_id = add_note(conn, "Other", "Do not touch")
    note_id = add_note(conn, "Old title", "Old text")
    response = client.put(f"/notes/{note_id}", json={"title": "New title", "body": "New text"})
    assert response.status_code == 200
    assert all_notes(conn)[0] == {"id": other_id, "title": "Other", "body": "Do not touch"}


def test_edit_missing_note_is_404(conn):
    response = client.put("/notes/999", json={"title": "New title", "body": "New text"})
    assert response.status_code == 404
    assert all_notes(conn) == []


def test_edit_rejects_bad_input(conn):
    note_id = add_note(conn, "Old title", "Old text")
    response = client.put(f"/notes/{note_id}", json={"title": "", "body": "New text"})
    assert response.status_code == 422
    assert all_notes(conn)[0]["title"] == "Old title"


# ---------- Part 3: search ----------


@pytest.fixture
def sample_notes(conn):
    add_note(conn, "TCP handshake", "SYN, SYN-ACK, ACK")
    add_note(conn, "Deadlock", "Two processes wait forever")
    add_note(conn, "Networks exam", "Revise tcp and udp")


def search(text):
    response = client.get("/notes", params={"search": text})
    assert response.status_code == 200
    return [note["title"] for note in response.json()]


def test_search_looks_in_title_and_body_and_ignores_case(sample_notes):
    assert search("tcp") == ["TCP handshake", "Networks exam"]
    assert search("TCP") == ["TCP handshake", "Networks exam"]


def test_search_matches_part_of_a_word(sample_notes):
    assert search("lock") == ["Deadlock"]


def test_search_without_a_match_is_an_empty_list(sample_notes):
    assert search("photosynthesis") == []


def test_search_is_optional(sample_notes):
    assert len(client.get("/notes").json()) == 3


def test_search_treats_text_as_text(sample_notes):
    """The SQL injection example you explained in week 2."""
    assert search("' OR '1'='1") == []
