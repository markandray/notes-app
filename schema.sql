-- Design the notes table for your API. Write one CREATE TABLE statement below.
--
-- It needs four columns:
--   id          a whole number that PostgreSQL creates itself; the primary key
--   title       text, required
--   body        text, required
--   created_at  date and time with time zone, required, filled in automatically

CREATE TABLE notes (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
