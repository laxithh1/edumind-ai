"""Authentication service: rules and logic for signing up and logging in."""

import re

from edumind import config
from edumind.auth.passwords import hash_password, verify_password
from edumind.db.users import create_user, get_user_by_email
from edumind.errors import EduMindError

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def sign_up(first_name: str, email: str, password: str) -> dict:
    """Validate student sign-up fields, hash password, create user, and return profile."""
    clean_first_name = first_name.strip()
    if not clean_first_name:
        raise EduMindError("Please enter your first name.", "auth")

    if len(clean_first_name) > config.FIRST_NAME_MAX:
        raise EduMindError(
            f"First name must be {config.FIRST_NAME_MAX} characters or fewer.", "auth"
        )

    clean_email = email.strip().lower()
    if not EMAIL_PATTERN.match(clean_email):
        raise EduMindError("Please enter a valid email address.", "auth")

    if len(password) < config.PASSWORD_MIN_LENGTH:
        raise EduMindError(
            f"Password must be at least {config.PASSWORD_MIN_LENGTH} characters.", "auth"
        )

    password_hash = hash_password(password)
    user_id = create_user(clean_first_name, clean_email, password_hash)

    return {
        "id": user_id,
        "first_name": clean_first_name,
        "email": clean_email,
    }


def log_in(email: str, password: str) -> dict:
    """Validate credentials and return student profile upon successful login."""
    clean_email = email.strip()
    if not clean_email or not password:
        raise EduMindError("Please enter your email and password.", "auth")

    user = get_user_by_email(clean_email)
    if user is None:
        raise EduMindError("Email or password is incorrect.", "auth")

    if not verify_password(password, user["password_hash"]):
        raise EduMindError("Email or password is incorrect.", "auth")

    return {
        "id": user["id"],
        "first_name": user["first_name"],
        "email": user["email"],
    }

