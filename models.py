"""
Domain models: Student, Course, Enrollment.

Each class owns its own CRUD operations, so the CLI layer (main.py)
never touches SQL directly — it just calls methods on these objects.
"""

import sqlite3
from dataclasses import dataclass
from typing import Optional

from db import get_connection
import validators as v


@dataclass
class Student:
    student_id: Optional[int]
    first_name: str
    last_name: str
    email: str
    date_of_birth: str

    @classmethod
    def create(cls, first_name, last_name, email, date_of_birth):
        first_name = v.validate_name(first_name, "First name")
        last_name = v.validate_name(last_name, "Last name")
        email = v.validate_email(email)
        v.validate_date_of_birth(date_of_birth)  # validated, stored as ISO text

        with get_connection() as conn:
            try:
                cur = conn.execute(
                    "INSERT INTO students (first_name, last_name, email, date_of_birth) "
                    "VALUES (?, ?, ?, ?)",
                    (first_name, last_name, email, date_of_birth),
                )
            except sqlite3.IntegrityError:
                raise v.ValidationError(f"A student with email '{email}' already exists.")
        return cls(cur.lastrowid, first_name, last_name, email, date_of_birth)

    @staticmethod
    def get_all():
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM students ORDER BY last_name").fetchall()
        return [Student(**dict(r)) for r in rows]

    @staticmethod
    def get_by_id(student_id: int):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM students WHERE student_id = ?", (student_id,)
            ).fetchone()
        return Student(**dict(row)) if row else None

    @staticmethod
    def update(student_id: int, **fields):
        if not fields:
            return
        allowed = {"first_name", "last_name", "email", "date_of_birth"}
        updates = {k: val for k, val in fields.items() if k in allowed and val is not None}
        if "email" in updates:
            updates["email"] = v.validate_email(updates["email"])
        if not updates:
            return
        set_clause = ", ".join(f"{col} = ?" for col in updates)
        with get_connection() as conn:
            conn.execute(
                f"UPDATE students SET {set_clause} WHERE student_id = ?",
                (*updates.values(), student_id),
            )

    @staticmethod
    def delete(student_id: int):
        with get_connection() as conn:
            conn.execute("DELETE FROM enrollments WHERE student_id = ?", (student_id,))
            conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))


@dataclass
class Course:
    course_id: Optional[int]
    course_code: str
    title: str
    credits: int

    @classmethod
    def create(cls, course_code, title, credits):
        credits = v.validate_credits(credits)
        title = title.strip()
        if not title:
            raise v.ValidationError("Course title cannot be empty.")

        with get_connection() as conn:
            try:
                cur = conn.execute(
                    "INSERT INTO courses (course_code, title, credits) VALUES (?, ?, ?)",
                    (course_code.strip().upper(), title, credits),
                )
            except sqlite3.IntegrityError:
                raise v.ValidationError(f"Course code '{course_code}' already exists.")
        return cls(cur.lastrowid, course_code.upper(), title, credits)

    @staticmethod
    def get_all():
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM courses ORDER BY course_code").fetchall()
        return [Course(**dict(r)) for r in rows]

    @staticmethod
    def delete(course_id: int):
        with get_connection() as conn:
            conn.execute("DELETE FROM enrollments WHERE course_id = ?", (course_id,))
            conn.execute("DELETE FROM courses WHERE course_id = ?", (course_id,))


class Enrollment:
    @staticmethod
    def enroll(student_id: int, course_id: int):
        if not Student.get_by_id(student_id):
            raise v.ValidationError(f"No student with id {student_id}.")
        with get_connection() as conn:
            course = conn.execute(
                "SELECT 1 FROM courses WHERE course_id = ?", (course_id,)
            ).fetchone()
            if not course:
                raise v.ValidationError(f"No course with id {course_id}.")
            try:
                conn.execute(
                    "INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)",
                    (student_id, course_id),
                )
            except sqlite3.IntegrityError:
                raise v.ValidationError("Student is already enrolled in this course.")

    @staticmethod
    def assign_grade(student_id: int, course_id: int, grade: str):
        grade = v.validate_grade(grade)
        with get_connection() as conn:
            cur = conn.execute(
                "UPDATE enrollments SET grade = ? WHERE student_id = ? AND course_id = ?",
                (grade, student_id, course_id),
            )
            if cur.rowcount == 0:
                raise v.ValidationError("No matching enrollment found to grade.")

    @staticmethod
    def for_student(student_id: int):
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT c.course_code, c.title, c.credits, e.grade
                FROM enrollments e
                JOIN courses c ON c.course_id = e.course_id
                WHERE e.student_id = ?
                ORDER BY c.course_code
                """,
                (student_id,),
            ).fetchall()
        return [dict(r) for r in rows]
