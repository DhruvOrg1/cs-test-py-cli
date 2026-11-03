"""Input validation helpers (PR6 — medium, intentionally clean).

This module is deliberately written to be safe and idiomatic: specific
exceptions, no string-built SQL or shell, bounded inputs, context managers.
It exists to measure the reviewer's *false-positive* (invalid-issue) rate.
"""
import ipaddress
import re
from pathlib import Path
from typing import Iterable

# A deliberately simple, anchored email pattern (good enough for CLI validation).
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_USERNAME_RE = re.compile(r"^[a-z][a-z0-9_-]{2,31}$")


class ValidationError(ValueError):
    """Raised when an input fails validation."""


def validate_email(value: str) -> str:
    """Return the normalized email address, or raise ValidationError."""
    if not isinstance(value, str):
        raise ValidationError("email must be a string")
    candidate = value.strip().lower()
    if len(candidate) > 254:
        raise ValidationError("email is too long")
    if not _EMAIL_RE.match(candidate):
        raise ValidationError("email is not valid")
    return candidate


def validate_username(value: str) -> str:
    """Return the username if it matches the allowed pattern, else raise."""
    if not isinstance(value, str):
        raise ValidationError("username must be a string")
    candidate = value.strip()
    if not _USERNAME_RE.match(candidate):
        raise ValidationError(
            "username must be 3-32 chars, lowercase, start with a letter"
        )
    return candidate


def validate_port(value) -> int:
    """Return a valid TCP port number in [1, 65535], else raise."""
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise ValidationError("port must be an integer")
    if not (1 <= port <= 65535):
        raise ValidationError("port must be between 1 and 65535")
    return port


def validate_ip(value: str) -> str:
    """Return the canonical form of a valid IPv4/IPv6 address, else raise."""
    try:
        return str(ipaddress.ip_address(value))
    except ValueError:
        raise ValidationError("not a valid IP address")


def validate_int_in_range(value, low: int, high: int) -> int:
    """Return an int constrained to [low, high], else raise."""
    if low > high:
        raise ValueError("low must be <= high")
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValidationError("value must be an integer")
    if not (low <= parsed <= high):
        raise ValidationError(f"value must be between {low} and {high}")
    return parsed


def validate_choice(value, choices: Iterable[str]) -> str:
    """Return value if it is one of the allowed choices, else raise."""
    allowed = set(choices)
    if value not in allowed:
        raise ValidationError(f"value must be one of: {sorted(allowed)}")
    return value


def safe_subpath(base_dir: str, user_path: str) -> Path:
    """Resolve ``user_path`` under ``base_dir``, rejecting any traversal.

    Returns the resolved absolute Path, or raises ValidationError if the
    result escapes ``base_dir``.
    """
    base = Path(base_dir).resolve()
    candidate = (base / user_path).resolve()
    try:
        candidate.relative_to(base)
    except ValueError:
        raise ValidationError("path escapes the base directory")
    return candidate


def read_allowlisted_file(base_dir: str, user_path: str) -> str:
    """Safely read a text file located under ``base_dir``."""
    path = safe_subpath(base_dir, user_path)
    if not path.is_file():
        raise ValidationError("file does not exist")
    with path.open("r", encoding="utf-8") as fh:
        return fh.read()
