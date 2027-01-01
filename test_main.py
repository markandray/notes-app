"""Tests for week 1. They tell you when each exercise is done.

You don't need to change this file, but do read it.
"""

import pytest
from fastapi.testclient import TestClient

import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def fresh_notes():
    """Start every test with the same two notes."""
    main.notes[:] = [
        {"id": 1, "title": "SQL joins", "body": "Matching rows."},
        {"id": 2, "title": "Deadlock", "body": "Waiting forever."},
    ]


def test_example_list_notes():
    response = client.get("/notes")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_exercise_1_get_one_note():
    response = client.get("/notes/2")
    assert response.status_code == 200
    assert response.json()["title"] == "Deadlock"


def test_exercise_1_missing_note_is_404():
    response = client.get("/notes/999")
    assert response.status_code == 404
    # FastAPI's own "no such page" message is "Not Found". Write a clearer one.
    assert response.json()["detail"] != "Not Found"


def test_exercise_2_create_note():
    response = client.post("/notes", json={"title": "TCP", "body": "Three-way handshake."})
    assert response.status_code == 201
    created = response.json()
    assert created["title"] == "TCP"
    assert created["id"] not in (1, 2)
    assert created in client.get("/notes").json()


def test_exercise_2_title_is_required():
    response = client.post("/notes", json={"body": "No title here."})
    assert response.status_code == 422


def test_exercise_3_delete_note():
    response = client.delete("/notes/1")
    assert response.status_code == 204
    assert [note["id"] for note in client.get("/notes").json()] == [2]


def test_exercise_3_missing_note_is_404():
    response = client.delete("/notes/999")
    assert response.status_code == 404
    assert response.json()["detail"] != "Not Found"
