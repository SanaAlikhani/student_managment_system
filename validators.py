"""
Input validation for the Student Management System.

Kept as a single, dedicated validation layer (rather than scattering
checks across the codebase) so there is exactly one place that decides
whether input is acceptable.
"""

import re
from datetime import datetime

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(Exception):
    """Raised when input fails validation, with a human-readable reason."""


def validate_name(name: str, field: str = "name") -> str:
    name = name.strip()
    if not name:
        raise ValidationError(f"{field} cannot be empty.")
    if not all(part.isalpha() or part in " -'" for part in name):
        raise ValidationError(f"{field} contains invalid characters.")
    return name


def validate_email(email: str) -> str:
    email = email.strip().lower()
    if not EMAIL_PATTERN.match(email):
        raise ValidationError(f"'{email}' is not a valid email address.")
    return email


def validate_date_of_birth(date_str: str) -> datetime:
    try:
        dob = datetime.strptime(date_str.strip(), "%Y-%m-%d")
    except ValueError:
        raise ValidationError("Date of birth must be in YYYY-MM-DD format.")
    if dob >= datetime.now():
        raise ValidationError("Date of birth must be in the past.")
    return dob


def validate_credits(credits) -> int:
    try:
        credits = int(credits)
    except (TypeError, ValueError):
        raise ValidationError("Credits must be a whole number.")
    if not (1 <= credits <= 6):
        raise ValidationError("Credits must be between 1 and 6.")
    return credits


def validate_grade(grade: str) -> str:
    grade = grade.strip().upper()
    allowed = {"A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"}
    if grade not in allowed:
        raise ValidationError(f"'{grade}' is not a recognized grade.")
    return grade
