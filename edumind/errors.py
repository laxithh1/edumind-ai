"""Error and log helpers. Every EduMind error prints a clear line in the terminal."""

import sys
import traceback


def log_error(where: str, message: str, exc: Exception | None = None) -> None:
    """Print '[EduMind ERROR] where: message' to stderr, plus the traceback if exc is given."""
    print(f"[EduMind ERROR] {where}: {message}", file=sys.stderr)
    if exc is not None:
        traceback.print_exception(type(exc), exc, exc.__traceback__, file=sys.stderr)


def log_info(where: str, message: str) -> None:
    """Print '[EduMind] where: message' for normal progress messages."""
    print(f"[EduMind] {where}: {message}")


class EduMindError(Exception):
    """An expected problem. user_message is shown to the student; it is logged on creation."""

    def __init__(self, user_message: str, where: str = "app") -> None:
        super().__init__(user_message)
        self.user_message = user_message
        self.where = where
        log_error(where, user_message)


class NoTextError(EduMindError):
    """Raised when a PDF has no readable text (for example a scanned PDF)."""
