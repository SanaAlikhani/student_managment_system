# Student Management System

A database-driven CLI application for managing students, courses, and
enrollments, built with Python and SQLite. Implements full CRUD operations
on a relational backend with a dedicated validation layer and
object-oriented, modular design.

## Design

- **`db.py`** — the only file that talks to SQLite directly. Owns the
  schema and connection handling, so raw SQL doesn't leak into the rest
  of the codebase.
- **`models.py`** — `Student`, `Course`, and `Enrollment` classes, each
  owning its own CRUD methods. The CLI layer never writes SQL — it just
  calls methods on these objects.
- **`validators.py`** — a single, dedicated validation layer. Every input
  (names, emails, dates, credits, grades) is checked in one place instead
  of scattered across the codebase, which was a lesson learned from an
  earlier version of this project where validation was bolted on
  ad-hoc and became hard to maintain.
- **`main.py`** — a simple text-menu CLI that wires the pieces together.

## Features

- Add / list / update / delete students
- Add / list courses
- Enroll a student in a course (with duplicate-enrollment protection)
- Assign a grade to an enrollment (validated against a fixed grade set)
- View a student's full transcript

## Running it

Requires Python 3.9+, no external dependencies (uses the standard library
`sqlite3` module).

```bash
python main.py
```

The database file (`student_management.db`) is created automatically on
first run.

## Example

```
=== Student Management System ===
1. Add student
2. List students
...
Choose an option: 1
First name: Sana
Last name: Alikhani
Email: sana@example.com
Date of birth (YYYY-MM-DD): 2004-03-14
Created student #1: Sana Alikhani
```

## Possible extensions

- Swap SQLite for PostgreSQL by changing only `db.py`
- Add a REST API layer (FastAPI/Flask) on top of `models.py` without
  touching the domain logic
- Add unit tests for `validators.py` and `models.py`
