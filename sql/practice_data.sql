-- Practice data for the SQL exercises. Safe to load again at any time.

DROP TABLE IF EXISTS notes;
DROP TABLE IF EXISTS subjects;

CREATE TABLE subjects (
    id   integer PRIMARY KEY,
    name text NOT NULL
);

CREATE TABLE notes (
    id         integer PRIMARY KEY,
    title      text NOT NULL,
    pages      integer NOT NULL,
    subject_id integer REFERENCES subjects (id)  -- may be NULL: no subject
);

INSERT INTO subjects (id, name) VALUES
    (1, 'DBMS'),
    (2, 'OS'),
    (3, 'Networks'),
    (4, 'Maths');

INSERT INTO notes (id, title, pages, subject_id) VALUES
    (1, 'SQL joins', 4, 1),
    (2, 'Indexes', 3, 1),
    (3, 'Transactions', 6, 1),
    (4, 'Deadlock', 5, 2),
    (5, 'Paging', 2, 2),
    (6, 'TCP handshake', 3, 3),
    (7, 'Exam timetable', 1, NULL);
