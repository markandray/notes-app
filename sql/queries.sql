-- Write one query under each question. Keep the "-- Q" lines as they are,
-- because the tests use them to find your answers.

-- Q1 (example, already done)
-- Title and pages of every note longer than 3 pages.
SELECT title, pages
FROM notes
WHERE pages > 3;

-- Q2
-- Title and subject name of every note that has a subject.
SELECT notes.title, subjects.name
FROM notes
JOIN subjects ON subjects.id = notes.subject_id;

-- Q3
-- Title and subject name of EVERY note. No subject? Show NULL.
SELECT notes.title, subjects.name
FROM notes
LEFT JOIN subjects ON subjects.id = notes.subject_id;

-- Q4
-- Every subject name and how many notes it has. Maths must show 0.
SELECT subjects.name, COUNT(notes.id) AS note_count
FROM subjects
LEFT JOIN notes ON subjects.id = notes.subject_id
GROUP BY subjects.name;

-- Q5
-- Subject name and total pages, only for subjects with more than 6 pages in total.
SELECT subjects.name, SUM(notes.pages) AS total_pages
FROM subjects
JOIN notes ON notes.subject_id = subjects.id
GROUP BY subjects.name
HAVING SUM(notes.pages) > 6;


-- Q6
-- Names of subjects that have no notes.
SELECT subjects.name
FROM subjects
LEFT JOIN notes ON subjects.id = notes.subject_id
WHERE notes.id IS NULL;
