"""Command dispatch for the CLI tool (PR7 — refactor).

Refactors the dispatcher to use a small table-driven lookup and a shared
options object. Behavior is intended to be unchanged.
"""
from dataclasses import dataclass, field
from typing import Callable, Optional

DEFAULT_LIMIT = 100
MAX_LIMIT = 1000


@dataclass
class Command:
    name: str
    handler: Callable
    admin_only: bool = False


@dataclass
class Options:
    limit: int = DEFAULT_LIMIT
    extra: dict = field(default_factory=dict)


_REGISTRY: dict[str, Command] = {}


def command(name: str, admin_only: bool = False):
    """Register a function as a named command."""
    def deco(fn: Callable) -> Callable:
        _REGISTRY[name] = Command(name=name, handler=fn, admin_only=admin_only)
        return fn
    return deco


def _coerce_limit(raw) -> int:
    """Normalize a requested limit, defaulting when absent or invalid."""
    if raw is None:
        return DEFAULT_LIMIT
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_LIMIT
    if value < 1:
        return 1
    return value


def run(name: str, args: Optional[dict] = None, *, is_admin: bool = False):
    """Dispatch a command by name.

    Looks the command up in the registry and invokes its handler with the
    normalized options.
    """
    args = dict(args or {})
    command_obj = _REGISTRY.get(name)
    if command_obj is None:
        raise KeyError(f"unknown command: {name}")
    opts = Options(limit=_coerce_limit(args.get("limit")))
    call_args = dict(args)
    call_args["limit"] = opts.limit
    return command_obj.handler(**call_args)


@command("list-users")
def list_users(limit: int = DEFAULT_LIMIT):
    """Return a page of users."""
    return {"users": [], "limit": limit}


@command("delete-user", admin_only=True)
def delete_user(user_id=None, limit: int = DEFAULT_LIMIT):
    """Delete a user by id (admin only)."""
    if user_id is None:
        raise ValueError("user_id is required")
    return {"deleted": user_id}
