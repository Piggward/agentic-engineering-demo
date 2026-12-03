"""Authentication and dependency injection."""

from datetime import datetime, timedelta, timezone
from typing import Annotated, Optional
from uuid import uuid4

from fastapi import Cookie, HTTPException, Request, Response
from sqlalchemy import func
from sqlalchemy.orm import Session, contains_eager, selectinload

from app.database import ListShare, TodoList, User

# In-memory session storage - sessions lost on restart
sessions: dict[str, dict] = {}


def create_session(user_id: str) -> str:
    """Create a new session for a user."""
    session_id = str(uuid4())
    sessions[session_id] = {
        "user_id": user_id,
        "expires": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return session_id


def delete_session(session_id: str) -> None:
    """Delete a session."""
    if session_id in sessions:
        del sessions[session_id]


def get_session(session_id: Optional[str]) -> Optional[dict]:
    """Get session data if valid."""
    if not session_id or session_id not in sessions:
        return None
    session = sessions[session_id]
    if session["expires"] < datetime.now(timezone.utc):
        del sessions[session_id]
        return None
    return session


async def get_current_user_id(
    session_id: Annotated[Optional[str], Cookie()] = None
) -> str:
    """Dependency to get the current user ID from session."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return session["user_id"]


async def get_optional_user_id(
    session_id: Annotated[Optional[str], Cookie()] = None
) -> Optional[str]:
    """Dependency to optionally get the current user ID."""
    session = get_session(session_id)
    return session["user_id"] if session else None


def get_accessible_list(db: Session, list_id: str, user_id: str) -> TodoList | None:
    """Return the list if the user is its Owner or a Recipient, else None."""
    list_obj = db.query(TodoList).filter(TodoList.id == list_id).first()
    if not list_obj or list_obj.user_id == user_id:
        return list_obj
    share = (
        db.query(ListShare)
        .filter(ListShare.list_id == list_id, ListShare.user_id == user_id)
        .first()
    )
    return list_obj if share else None


def get_own_lists(db: Session, user_id: str) -> list[TodoList]:
    """Return the user's own lists in sidebar order, with their shares loaded."""
    return (
        db.query(TodoList)
        .filter(TodoList.user_id == user_id)
        .options(selectinload(TodoList.shares))
        .order_by(TodoList.position)
        .all()
    )


def get_shared_lists(db: Session, user_id: str) -> list[TodoList]:
    """Return the lists shared with the user in name order, with their Owner loaded."""
    return (
        db.query(TodoList)
        .join(ListShare, ListShare.list_id == TodoList.id)
        .join(User, TodoList.user_id == User.id)
        .filter(ListShare.user_id == user_id)
        .options(contains_eager(TodoList.user))
        .order_by(func.lower(TodoList.name))
        .all()
    )


def set_session_cookie(response: Response, session_id: str) -> None:
    """Set the session cookie on a response."""
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        max_age=3600,
        samesite="lax",
    )


def clear_session_cookie(response: Response) -> None:
    """Clear the session cookie."""
    response.delete_cookie(key="session_id")


def is_htmx_request(request: Request) -> bool:
    """Check if the request is from HTMX."""
    return request.headers.get("HX-Request") == "true"
