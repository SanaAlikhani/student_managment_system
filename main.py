"""
Student Management System — CLI entry point.

Run with: python main.py
"""

from db import init_db
from models import Student, Course, Enrollment
from validators import ValidationError

MENU = """
=== Student Management System ===
1. Add student
2. List students
3. Update student
4. Delete student
5. Add course
6. List courses
7. Enroll student in course
8. Assign grade
9. View a student's enrollments
0. Exit
"""


def add_student():
    try:
        first = input("First name: ")
        last = input("Last name: ")
        email = input("Email: ")
        dob = input("Date of birth (YYYY-MM-DD): ")
        student = Student.create(first, last, email, dob)
        print(f"Created student #{student.student_id}: {student.first_name} {student.last_name}")
    except ValidationError as e:
        print(f"Error: {e}")


def list_students():
    students = Student.get_all()
    if not students:
        print("No students yet.")
    for s in students:
        print(f"  [{s.student_id}] {s.first_name} {s.last_name} — {s.email}")


def update_student():
    try:
        sid = int(input("Student ID to update: "))
        print("Leave a field blank to keep it unchanged.")
        email = input("New email: ").strip() or None
        Student.update(sid, email=email)
        print("Updated.")
    except ValidationError as e:
        print(f"Error: {e}")
    except ValueError:
        print("Student ID must be a number.")


def delete_student():
    try:
        sid = int(input("Student ID to delete: "))
        Student.delete(sid)
        print("Deleted.")
    except ValueError:
        print("Student ID must be a number.")


def add_course():
    try:
        code = input("Course code (e.g. CE101): ")
        title = input("Course title: ")
        credits = input("Credits (1-6): ")
        course = Course.create(code, title, credits)
        print(f"Created course #{course.course_id}: {course.course_code} — {course.title}")
    except ValidationError as e:
        print(f"Error: {e}")


def list_courses():
    courses = Course.get_all()
    if not courses:
        print("No courses yet.")
    for c in courses:
        print(f"  [{c.course_id}] {c.course_code} — {c.title} ({c.credits} credits)")


def enroll():
    try:
        sid = int(input("Student ID: "))
        cid = int(input("Course ID: "))
        Enrollment.enroll(sid, cid)
        print("Enrolled.")
    except (ValidationError, ValueError) as e:
        print(f"Error: {e}")


def assign_grade():
    try:
        sid = int(input("Student ID: "))
        cid = int(input("Course ID: "))
        grade = input("Grade (A, A-, B+, ...): ")
        Enrollment.assign_grade(sid, cid, grade)
        print("Grade recorded.")
    except (ValidationError, ValueError) as e:
        print(f"Error: {e}")


def view_transcript():
    try:
        sid = int(input("Student ID: "))
        rows = Enrollment.for_student(sid)
        if not rows:
            print("No enrollments found.")
        for r in rows:
            grade = r["grade"] or "(no grade yet)"
            print(f"  {r['course_code']} — {r['title']} ({r['credits']} credits): {grade}")
    except ValueError:
        print("Student ID must be a number.")


ACTIONS = {
    "1": add_student,
    "2": list_students,
    "3": update_student,
    "4": delete_student,
    "5": add_course,
    "6": list_courses,
    "7": enroll,
    "8": assign_grade,
    "9": view_transcript,
}


def main():
    init_db()
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = ACTIONS.get(choice)
        if action:
            action()
        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
