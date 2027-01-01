# Week 1: your first API

**Goal:** four working endpoints on GitHub, and you can explain every line.

Run all commands from this folder.

## Set up (once)

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

This makes a private Python environment for the project. If you ever move the folder, delete `.venv` and run this again.

**In VS Code:** press Cmd+Shift+P, choose "Python: Select Interpreter", and pick the one inside `.venv`.

## Start the server

```bash
.venv/bin/fastapi dev main.py
```

Open http://127.0.0.1:8000/docs. You can try every endpoint there. The server reloads each time you save `main.py`. Press Ctrl+C to stop it.

## Check your work

```bash
.venv/bin/pytest
```

At the start, 1 test passes and 6 fail. When all 7 pass, the exercises are done.

To check a single exercise:

```bash
.venv/bin/pytest -k exercise_1
```

## Read the example first

```python
@app.get("/notes")
def list_notes():
    return notes
```

- `@app.get("/notes")` means: when someone sends a GET request to `/notes`, run the function below.
- Whatever the function returns is sent back as JSON.

## The exercises

Write each one in `main.py`, under its comment.

### 1. Get one note: `GET /notes/{note_id}`

- The part in `{ }` becomes an argument of your function. Give it the type `int`.
- Loop through `notes` and return the one whose id matches.
- If nothing matches, use `raise HTTPException(...)` with a `status_code` and a `detail` message.

### 2. Create a note: `POST /notes`

- Take one argument of type `NoteIn`. FastAPI fills it from the request.
- Work out a new id that isn't used yet, build a dictionary like the others, and add it to `notes`.
- The normal success status is 200. Find out how to make the decorator return 201.
- Think about it: what does your id code do when the list is empty?

### 3. Delete a note: `DELETE /notes/{note_id}`

- Find the note, remove it, and return nothing with status 204.
- Use the same 404 rule as exercise 1. If you are copying code, move it into a helper function.

## If you get stuck

1. Read the last line of the error first.
2. Try for 20 minutes, using the [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/).
3. Then ask for a hint, not the answer.

## Week plan (10 hours)

| When | What | Time |
|---|---|---|
| Day 1 | Run the server, read `main.py`, do exercise 1 | 2 h |
| Day 2 | Exercise 2 | 2 h |
| Day 3 | Exercise 3 and the helper function | 2 h |
| Day 4 | Python practice: functions, classes, errors | 2 h |
| Any day | 3-5 DSA problems | 2 h |

## Questions to answer without looking

1. What is the difference between GET, POST and DELETE?
2. What do 200, 201, 204, 404 and 422 mean?
3. Who checks that `title` was sent, and where is that rule written?
4. Why do your notes disappear when the server restarts?
