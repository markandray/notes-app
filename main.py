"""Notes API, week 1.

Notes are stored in PostgreSQL, so they persist across server restarts.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from db import get_connection

app = FastAPI(title="Notes API")


class NoteIn(BaseModel):
    """What someone sends us when they create a note."""

    title: str
    body: str

@app.get("/notes")
def list_notes():
    with get_connection() as conn:
        return conn.execute("SELECT id, title, body FROM notes ORDER BY id").fetchall()

def find_note(note_id: int):
    with get_connection() as conn:
        note = conn.execute(
            "SELECT id, title, body FROM notes WHERE id = %s",
            (note_id,),
        ).fetchone()
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

@app.get("/notes/{note_id}")
def get_note(note_id: int):
    return find_note(note_id)

@app.post("/notes", status_code=201)
def create_note(note: NoteIn):
    with get_connection() as conn:
        return conn.execute(
            "INSERT INTO notes (title, body) VALUES (%s, %s) "
            "RETURNING id, title, body",
            (note.title, note.body),
        ).fetchone()

@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    find_note(note_id)
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM notes WHERE id = %s",
            (note_id,),
        )
