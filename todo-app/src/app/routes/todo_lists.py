"""Todo list routes."""

import re
from typing import Annotated

from fastapi import APIRouter, Depends, Form, Request, Response
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import (
    get_accessible_list,
    get_current_user_id,
    get_own_lists,
    get_shared_lists,
)
from app.database import ListShare, Todo, TodoList, User, get_db
from app.utils import format_date, format_date_input, is_due_today, is_overdue

router = APIRouter(prefix="/api/lists", tags=["lists"])
templates = Jinja2Templates(directory="src/app/templates")

# Add utility functions to template globals
templates.env.globals["is_overdue"] = is_overdue
templates.env.globals["is_due_today"] = is_due_today
templates.env.globals["format_date"] = format_date
templates.env.globals["format_date_input"] = format_date_input

# Templates render color into a style attribute, so anything else injects CSS
_HEX_COLOR = re.compile(r"#[0-9a-fA-F]{6}")


@router.get("", response_class=HTMLResponse)
async def get_lists(
    request: Request,
    user_id: Annotated[str, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    """Get all lists for sidebar."""
    return templates.TemplateResponse(
        request=request,
        name="partials/sidebar_lists.html",
        context={
            "lists": get_own_lists(db, user_id),
            "shared_lists": get_shared_lists(db, user_id),
            "active_list": None,
        },
    )


@router.post("", response_class=HTMLResponse)
async def create_list(
    request: Request,
    user_id: Annotated[str, Depends(get_current_user_id)],
    name: Annotated[str, Form()],
    description: Annotated[str | None, Form()] = None,
    color: Annotated[str, Form()] = "#3b82f6",
    db: Session = Depends(get_db),
):
    """Create a new todo list."""
    # Validate name
    if not name.strip():
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Name is required"},
        )

    if len(name) > 100:
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Name must be 100 characters or less"},
        )

    if not _HEX_COLOR.fullmatch(color):
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Invalid color"},
        )

    # Calculate next position
    max_pos = (
        db.query(func.max(TodoList.position))
        .filter(TodoList.user_id == user_id)
        .scalar()
    )
    new_pos = (max_pos or -1) + 1

    # Create list
    new_list = TodoList(
        user_id=user_id,
        name=name.strip(),
        description=description.strip() if description else None,
        color=color,
        position=new_pos,
    )
    db.add(new_list)
    db.commit()
    db.refresh(new_list)

    # Return list item for sidebar and redirect to the new list
    response = templates.TemplateResponse(
        request=request,
        name="partials/todo_list_item.html",
        context={"list": new_list, "active_list": None},
    )
    response.headers["HX-Redirect"] = f"/app/lists/{new_list.id}"
    return response


@router.get("/{list_id}", response_class=HTMLResponse)
async def get_list(
    request: Request,
    list_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    """Get a specific list and its todos."""
    list_obj = get_accessible_list(db, list_id, user_id)

    if not list_obj:
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "List not found"},
            status_code=404,
        )

    todos = (
        db.query(Todo)
        .filter(Todo.list_id == list_id)
        .order_by(Todo.position)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="partials/todo_list_content.html",
        context={"list": list_obj, "todos": todos, "is_owner": list_obj.user_id == user_id},
    )


@router.put("/{list_id}", response_class=HTMLResponse)
async def update_list(
    request: Request,
    list_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    name: Annotated[str, Form()],
    description: Annotated[str | None, Form()] = None,
    color: Annotated[str, Form()] = "#3b82f6",
    db: Session = Depends(get_db),
):
    """Update a todo list."""
    list_obj = get_accessible_list(db, list_id, user_id)

    if not list_obj:
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "List not found"},
            status_code=404,
        )

    if list_obj.user_id != user_id:
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Not authorized"},
            status_code=403,
        )

    # Validate name
    if not name.strip():
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Name is required"},
        )

    if len(name) > 100:
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Name must be 100 characters or less"},
        )

    if not _HEX_COLOR.fullmatch(color):
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Invalid color"},
        )

    list_obj.name = name.strip()
    list_obj.description = description.strip() if description else None
    list_obj.color = color
    db.commit()
    db.refresh(list_obj)

    return templates.TemplateResponse(
        request=request,
        name="partials/todo_list_item.html",
        context={"list": list_obj, "active_list": list_obj},
    )


@router.delete("/{list_id}")
async def delete_list(
    request: Request,
    list_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    """Delete a todo list (CASCADE deletes todos)."""
    list_obj = get_accessible_list(db, list_id, user_id)

    if not list_obj:
        return Response(status_code=404)

    if list_obj.user_id != user_id:
        return Response(status_code=403)

    db.delete(list_obj)
    db.commit()

    response = Response(status_code=200)
    response.headers["HX-Redirect"] = "/app"
    return response


@router.post("/{list_id}/shares", response_class=HTMLResponse)
async def share_list(
    request: Request,
    list_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    email: Annotated[str, Form()] = "",
    db: Session = Depends(get_db),
):
    """Share a list with a registered user by email."""
    list_obj = get_accessible_list(db, list_id, user_id)
    if not list_obj:
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "List not found"},
            status_code=404,
        )

    if list_obj.user_id != user_id:
        return templates.TemplateResponse(
            request=request,
            name="partials/error.html",
            context={"error": "Not authorized"},
            status_code=403,
        )

    # Validate email
    email = email.strip()
    recipient = db.query(User).filter(User.email == email).first() if email else None
    error = None
    if not email:
        error = "Email is required"
    elif not recipient:
        error = "No user with that email"
    elif recipient.id == user_id:
        error = "You already own this list"
    elif (
        db.query(ListShare)
        .filter(ListShare.list_id == list_id, ListShare.user_id == recipient.id)
        .first()
    ):
        # Checked before insert: a duplicate hits the unique constraint and a 500
        error = "Already shared with this user"

    if not error:
        db.add(ListShare(list_id=list_id, user_id=recipient.id))
        db.commit()

    return templates.TemplateResponse(
        request=request,
        name="partials/share_recipients.html",
        context={"list": list_obj, "error": error},
    )


@router.delete("/{list_id}/shares/{recipient_id}", response_class=HTMLResponse)
async def remove_recipient(
    request: Request,
    list_id: str,
    recipient_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    """Remove a Recipient's share of the Owner's list."""
    list_obj = get_accessible_list(db, list_id, user_id)
    if not list_obj:
        return Response(status_code=404)

    if list_obj.user_id != user_id:
        return Response(status_code=403)

    share = (
        db.query(ListShare)
        .filter(ListShare.list_id == list_id, ListShare.user_id == recipient_id)
        .first()
    )
    if not share:
        return Response(status_code=404)

    db.delete(share)
    db.commit()

    return templates.TemplateResponse(
        request=request,
        name="partials/share_recipients.html",
        context={"list": list_obj, "error": None},
    )


@router.delete("/{list_id}/shares")
async def leave_list(
    list_id: str,
    user_id: Annotated[str, Depends(get_current_user_id)],
    db: Session = Depends(get_db),
):
    """Leave a list shared with the user."""
    # No share covers the Owner and strangers alike
    share = (
        db.query(ListShare)
        .filter(ListShare.list_id == list_id, ListShare.user_id == user_id)
        .first()
    )
    if not share:
        return Response(status_code=404)

    db.delete(share)
    db.commit()

    response = Response(status_code=200)
    response.headers["HX-Redirect"] = "/app"
    return response


@router.post("/reorder", response_class=HTMLResponse)
async def reorder_lists(
    request: Request,
    user_id: Annotated[str, Depends(get_current_user_id)],
    list_id: Annotated[list[str], Form()],
    db: Session = Depends(get_db),
):
    """Reorder lists based on drag-and-drop. list_id contains IDs in new order."""
    # Update positions based on order received
    for position, lid in enumerate(list_id):
        list_obj = db.query(TodoList).filter(
            TodoList.id == lid, TodoList.user_id == user_id
        ).first()
        if list_obj:
            list_obj.position = position

    db.commit()

    # Determine active list from referer URL
    referer = request.headers.get("referer", "")
    active_list_id = None
    if "/app/lists/" in referer:
        active_list_id = referer.split("/app/lists/")[-1].split("?")[0]

    active_list = None
    if active_list_id:
        active_list = get_accessible_list(db, active_list_id, user_id)

    return templates.TemplateResponse(
        request=request,
        name="partials/sidebar_lists.html",
        context={
            "lists": get_own_lists(db, user_id),
            "shared_lists": get_shared_lists(db, user_id),
            "active_list": active_list,
        },
    )
