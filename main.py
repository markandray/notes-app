"""Notes API, week 1.

Notes live in a normal Python list for now, so they reset every time the
server restarts. In week 2 you will move them into PostgreSQL.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Notes API")


class NoteIn(BaseModel):
    """What someone sends us when they create a note."""

    title: str
    body: str


notes = [
    {"id": 1, "title": "SQL joins", "body": "INNER JOIN keeps only matching rows."},
    {"id": 2, "title": "OS: deadlock", "body": "Two processes wait on each other forever."},
]


@app.get("/notes")
def list_notes():
    return notes

def find_note(note_id: int):
    for note in notes:
        if note["id"] == note_id:
            return note
    raise HTTPException(status_code=404, detail="Note not found")

@app.get("/notes/{note_id}")
def get_note(note_id: int):
    return find_note(note_id)

@app.post("/notes", status_code=201)
def create_note(note: NoteIn):
    new_id = max((n["id"] for n in notes), default=0) + 1
    new_note = {
        "id": new_id,
        "title": note.title,
        "body": note.body
    }
    notes.append(new_note)
    return new_note

@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    note = find_note(note_id)
    notes.remove(note)
