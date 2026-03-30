from __future__ import annotations

from starlette.requests import Request


SESSION_USER_ID_KEY = "user_id"


def set_session_user_id(request: Request, user_id: int) -> None:
    request.session[SESSION_USER_ID_KEY] = user_id


def get_session_user_id(request: Request) -> int | None:
    value = request.session.get(SESSION_USER_ID_KEY)
    return value if isinstance(value, int) else None


def clear_session(request: Request) -> None:
    request.session.clear()
