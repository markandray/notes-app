# Week 3: edit, search and check input

**Goal:** bad input gives a clear error, never a crash, and users can edit and find their notes.

Run all commands from this folder. This week you only change `main.py`.

## Part 1: check the input (2 h)

Right now your API saves a note with an empty title. Your rules:

- `title`: 1 to 200 characters
- `body`: 1 to 10,000 characters
- Spaces at both ends are removed first, so a title made only of spaces counts as empty

Put the rules on the model, and FastAPI checks every request before your function runs. Here is the pattern with cities:

```python
from pydantic import BaseModel, ConfigDict, Field


class CityIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=50)
```

Change `NoteIn` the same way. You don't need any `if` statements.

```bash
.venv/bin/pytest -k check
```

Then try an empty title at http://127.0.0.1:8000/docs and read the 422 error. Find the part that says which field is wrong.

## Part 2: edit a note (2.5 h)

Write `PUT /notes/{note_id}`.

- It takes two arguments: `note_id` from the URL and a `NoteIn` from the request.
- It changes the title and body, and returns the updated note with status 200.
- If the note doesn't exist, it returns your usual 404.

The SQL pattern:

```sql
UPDATE cities SET name = %s WHERE id = %s RETURNING id, name
```

If no row matches, `fetchone()` gives you `None`. That means one query is enough: you don't need `find_note` first.

**Be careful:** without `WHERE`, `UPDATE` changes every row in the table. The values must also be in the same order as the `%s` marks.

```bash
.venv/bin/pytest -k edit
```

## Part 3: search (2.5 h)

Make `GET /notes?search=tcp` return only matching notes. `GET /notes` must still return all of them.

An argument that isn't in the URL path becomes a **query parameter**. Giving it a default makes it optional:

```python
@app.get("/cities")
def list_cities(country: str | None = None):
```

- Look in both the title and the body.
- Ignore upper and lower case: use `ILIKE`.
- In `ILIKE`, `%` means "any text", so `%tcp%` finds `tcp` anywhere.
- Keep the notes in id order.

Build the pattern in Python, then pass it as a value:

```python
pattern = f"%{country}%"
conn.execute("SELECT name FROM cities WHERE country ILIKE %s", (pattern,))
```

**Think about it:** there is an f-string here, but it is safe. Why?

```bash
.venv/bin/pytest -k search
```

## Final check

```bash
.venv/bin/pytest
```

All 35 tests should pass: 18 from week 2 and 17 from this week.

## Bonus (only if you have time)

There are no tests for these. Write your own.

1. Search for `%`. You get every note. Why, and how would you fix it?
2. Add `limit` to `GET /notes`, from 1 to 100, with a default of 50.
3. Send the title `"a\u0000b"` in the docs page. You get a 500 error, because PostgreSQL can't store that character. Return a 422 instead.

## Questions to answer without looking

1. What is the difference between POST, PUT and PATCH?
2. Why check the input in the API when the table already has `NOT NULL`?
3. Why is the f-string in the search pattern safe, when an f-string in the SQL is not?
4. Your id lookup uses an index. Why can't `ILIKE '%tcp%'` use a normal index?
5. Two people open the same note and both save changes. What happens to the first person's changes?

Keep 2 hours for 3-5 DSA problems, as usual.
