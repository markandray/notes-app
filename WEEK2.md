# Week 2: move your notes into PostgreSQL

**Goal:** notes are still there after you restart the server, and you can explain every query.

Run all commands from this folder. You write code in three files: `sql/queries.sql`, `schema.sql` and `main.py`.

## What is already set up

| Name | What it is for |
|---|---|
| `sql_practice` | Database for part 1, with sample subjects and notes |
| `notes_app` | Your app's real database (empty for now) |
| `notes_app_test` | Used only by the tests, which wipe it every time |
| `db.py` | `get_connection()`, which opens a connection |

On a new computer, create them with `createdb <name>`, load the sample data with `psql sql_practice -f sql/practice_data.sql`, and install the packages with `.venv/bin/pip install -r requirements.txt`.

## Part 1: SQL joins (3 h)

Open the practice database and look around:

```bash
psql sql_practice
```

Type `SELECT * FROM notes;` and `SELECT * FROM subjects;`. Notice two things: one note has no subject, and one subject has no notes. Type `\q` to leave.

A join connects two tables. This one uses students and cities:

```sql
SELECT students.name, cities.name
FROM students
JOIN cities ON cities.id = students.city_id;
```

- `JOIN` keeps only the rows that match on both sides.
- `LEFT JOIN` keeps every row of the first table and fills the gaps with `NULL`.
- `GROUP BY` makes one row per group, so you can use `COUNT` and `SUM`.
- `WHERE` filters rows before grouping. `HAVING` filters groups after it.

Write your answers to Q2-Q6 in `sql/queries.sql`. Try each one in `psql` first. Then check them:

```bash
.venv/bin/pytest -k sql
```

**Q4 hint:** `COUNT(*)` counts rows, and `COUNT(column)` skips `NULL`. Only one of them gives Maths 0.

## Part 2: design the table (1.5 h)

Write one `CREATE TABLE` statement in `schema.sql`. Look up these in the [PostgreSQL docs](https://www.postgresql.org/docs/current/ddl.html):

- `GENERATED ALWAYS AS IDENTITY`: PostgreSQL creates the ids
- `PRIMARY KEY`, `NOT NULL` and `DEFAULT now()`
- `timestamptz`: a date and time with a time zone

```bash
.venv/bin/pytest -k table
```

When it passes, create the table in your real database:

```bash
psql notes_app -f schema.sql
```

## Part 3: connect the API (3.5 h)

Start with `list_notes`. This one is the example. Add the import at the top of `main.py` and replace the function:

```python
from db import get_connection


@app.get("/notes")
def list_notes():
    with get_connection() as conn:
        return conn.execute("SELECT id, title, body FROM notes ORDER BY id").fetchall()
```

Now change the others yourself, in this order:

1. **`find_note`**: `SELECT` the one row with that id. `fetchone()` gives you the row, or `None` if there isn't one. Keep your 404.
2. **`create_note`**: `INSERT` the title and body. Don't send an id. End the query with `RETURNING id, title, body` to get the new row back.
3. **`delete_note`**: use `find_note` first for the 404, then `DELETE`.
4. Remove the old `notes` list. Nothing should need it any more.

Pass values like this, never with an f-string:

```python
conn.execute("SELECT name FROM cities WHERE id = %s", (city_id,))
```

With an f-string, someone could type SQL into a note title and run it on your database. That is called **SQL injection**. The comma in `(city_id,)` matters too: without it, Python doesn't make a tuple.

```bash
.venv/bin/pytest -k api
```

When these pass, delete `test_main.py`. It tests the old list, and the week 2 tests cover the same endpoints.

## Final check

1. Start the server and create a note at http://127.0.0.1:8000/docs.
2. Stop the server with Ctrl+C and start it again.
3. Open http://127.0.0.1:8000/notes. Your note is still there.

## Questions to answer without looking

1. What is the difference between `JOIN` and `LEFT JOIN`? Give an example with notes and subjects.
2. Why can't you use `WHERE` for Q5?
3. What is SQL injection, and how does `%s` prevent it?
4. Finding a note by id used to be O(n). Why is it fast now?
5. Your app opens a new connection for every request. Why could that be slow, and what is a connection pool?

Keep 2 hours for 3-5 DSA problems, as usual.
