"""Password hashing and verification using bcrypt."""

import bcrypt

from edumind.errors import log_error


def hash_password(password: str) -> str:
    """Hash a password using bcrypt and return the hash as a string."""
    pw_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pw_bytes, salt).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a plain password against a stored bcrypt hash string."""
    try:
        pw_bytes = password.encode("utf-8")
        hash_bytes = password_hash.encode("utf-8")
        return bcrypt.checkpw(pw_bytes, hash_bytes)
    except (ValueError, TypeError, AttributeError):
        log_error("passwords", "Stored password hash is invalid.")
        return False

