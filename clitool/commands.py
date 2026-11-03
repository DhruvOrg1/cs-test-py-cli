"""Command dispatch for the CLI tool (clean baseline).

`run()` looks a command up by name, enforces admin-only access, clamps the
`limit` argument into a safe range, and dispatches to the handler.
"""
from typing import Callable, Optional

_COMMANDS: dict[str, Callable] = {}

DEFAULT_LIMIT = 100
MAX_LIMIT = 1000


def command(name: str):
    """Register a function as a named command."""
    def deco(fn: Callable) -> Callable:
        _COMMANDS[name] = fn
        return fn
    return deco


def admin(fn: Callable) -> Callable:
    """Mark a command as admin-only."""
    fn.admin_only = True
    return fn


def _coerce_limit(raw) -> int:
    """Clamp a requested limit into [1, MAX_LIMIT], defaulting when absent/invalid."""
    if raw is None:
        return DEFAULT_LIMIT
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_LIMIT
    if value < 1:
        return 1
    if value > MAX_LIMIT:
        return MAX_LIMIT
    return value


def run(name: str, args: Optional[dict] = None, *, is_admin: bool = False):
    """Dispatch a command by name.

    Unknown commands raise KeyError. Admin-only commands require ``is_admin``.
    The ``limit`` argument is always clamped into a safe range before dispatch.
    """
    args = dict(args or {})
    if name not in _COMMANDS:
        raise KeyError(f"unknown command: {name}")
    fn = _COMMANDS[name]
    if getattr(fn, "admin_only", False) and not is_admin:
        raise PermissionError(f"command '{name}' requires admin")
    args["limit"] = _coerce_limit(args.get("limit"))
    return fn(**args)


@command("list-users")
def list_users(limit: int = DEFAULT_LIMIT):
    """Return a page of users."""
    return {"users": [], "limit": limit}


@command("delete-user")
@admin
def delete_user(user_id=None, limit: int = DEFAULT_LIMIT):
    """Delete a user by id (admin only)."""
    if user_id is None:
        raise ValueError("user_id is required")
    return {"deleted": user_id}
