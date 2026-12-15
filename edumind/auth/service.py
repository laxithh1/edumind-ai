"""Authentication service: rules and logic for signing up and logging in."""

import re

from edumind import config
from edumind.auth.passwords import hash_password, verify_password
from edumind.db.users import (
    create_user,
    delete_user,
    get_user_by_email,
    update_first_name,
    update_password_hash,
)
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



def _clean_first_name(first_name: str) -> str:
    """Trim a first name and check its length."""
    clean = first_name.strip()
    if not clean:
        raise EduMindError("Please enter your first name.", "auth")
    if len(clean) > config.FIRST_NAME_MAX:
        raise EduMindError(f"First name must be {config.FIRST_NAME_MAX} characters or fewer.", "auth")
    return clean


def change_first_name(user: dict, first_name: str) -> dict:
    """Save a new first name and return the updated profile."""
    clean = _clean_first_name(first_name)
    update_first_name(user["id"], clean)
    return {**user, "first_name": clean}


def change_password(user: dict, current_password: str, new_password: str, confirm_password: str) -> None:
    """Check the current password, then save the new one."""
    record = get_user_by_email(user["email"])
    if record is None or not verify_password(current_password, record["password_hash"]):
        raise EduMindError("Your current password is incorrect.", "auth")
    if len(new_password) < config.PASSWORD_MIN_LENGTH:
        raise EduMindError(
            f"Password must be at least {config.PASSWORD_MIN_LENGTH} characters.", "auth"
        )
    if new_password != confirm_password:
        raise EduMindError("The new passwords don't match.", "auth")
    update_password_hash(user["id"], hash_password(new_password))


def delete_account(user: dict, password: str) -> None:
    """Check the password, then delete the account with all its notebooks, files and search indexes."""
    from edumind.db.notebooks import list_notebooks
    from edumind.rag.indexer import delete_notebook_data

    record = get_user_by_email(user["email"])
    if record is None or not verify_password(password, record["password_hash"]):
        raise EduMindError("Password is incorrect, so the account was not deleted.", "auth")
    for notebook in list_notebooks(user["id"]):
        delete_notebook_data(user["id"], notebook["id"])
    delete_user(user["id"])


def sign_in_with_google(email: str, name: str, email_verified: bool) -> dict:
    """Log in the student Google confirmed. A first visit creates their account."""
    import secrets

    if not email_verified:
        raise EduMindError("Google hasn't verified this email address, so it can't be used to sign in.", "auth")
    clean_email = email.strip().lower()
    record = get_user_by_email(clean_email)
    if record is None:
        first_name = (name.strip().split(" ")[0] if name.strip() else clean_email.split("@")[0])
        first_name = first_name[: config.FIRST_NAME_MAX]
        # Google accounts have no EduMind password: store the hash of a random one nobody knows.
        user_id = create_user(first_name, clean_email, hash_password(secrets.token_urlsafe(32)))
        return {"id": user_id, "first_name": first_name, "email": clean_email}
    return {"id": record["id"], "first_name": record["first_name"], "email": record["email"]}
