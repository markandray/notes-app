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


# Example endpoint: already works. Read it before you write your own.
@app.get("/notes")
def list_notes():
    return notes

def find_note(note_id: int):
    for note in notes:
        if note["id"] == note_id:
            return note
    raise HTTPException(status_code=404, detail="Note not found")    

# Exercise 1: GET /notes/{note_id}
# Return the one note with that id, or a 404 error if it does not exist.
@app.get("/notes/{note_id}")
def get_note(note_id: int):
    return find_note(note_id)   

# Exercise 2: POST /notes
# Create a note from a NoteIn, give it a new id, and return it with status 201.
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

# Exercise 3: DELETE /notes/{note_id}
# Remove the note and return status 204, or a 404 error if it does not exist.
@app.delete("/notes/{note_id}", status_code=204)
def delete_note(note_id: int):
    note = find_note(note_id)
    notes.remove(note)
    return None