"""Todo CRUD endpoints with filtering and pagination."""

import math
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from ..auth import get_current_user
from ..database import get_db
from ..models import (
    PaginatedTodoResponse,
    Priority,
    TodoCreate,
    TodoResponse,
    TodoUpdate,
)

router = APIRouter(prefix="/api/todos", tags=["Todos"])


def _row_to_response(row) -> TodoResponse:
    return TodoResponse(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"]),
        priority=row["priority"],
        due_date=row["due_date"],
        user_id=row["user_id"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@router.post("/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate, user: dict = Depends(get_current_user)):
    """Create a new todo item."""
    now = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        cursor = conn.execute(
            """INSERT INTO todos (title, description, priority, due_date, user_id, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (todo.title, todo.description, todo.priority.value, todo.due_date, user["id"], now, now),
        )
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _row_to_response(row)


@router.get("/", response_model=PaginatedTodoResponse)
def list_todos(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    completed: Optional[bool] = Query(None, description="Filter by completed status"),
    priority: Optional[Priority] = Query(None, description="Filter by priority"),
    due_before: Optional[str] = Query(None, description="Filter todos due before date (YYYY-MM-DD)", pattern=r"^\d{4}-\d{2}-\d{2}$"),
    due_after: Optional[str] = Query(None, description="Filter todos due after date (YYYY-MM-DD)", pattern=r"^\d{4}-\d{2}-\d{2}$"),
    user: dict = Depends(get_current_user),
):
    """List todos with filtering and pagination."""
    conditions = ["user_id = ?"]
    params: list = [user["id"]]

    if completed is not None:
        conditions.append("completed = ?")
        params.append(int(completed))
    if priority is not None:
        conditions.append("priority = ?")
        params.append(priority.value)
    if due_before is not None:
        conditions.append("due_date <= ?")
        params.append(due_before)
    if due_after is not None:
        conditions.append("due_date >= ?")
        params.append(due_after)

    where = " AND ".join(conditions)

    with get_db() as conn:
        # Total count
        total = conn.execute(f"SELECT COUNT(*) as cnt FROM todos WHERE {where}", params).fetchone()["cnt"]

        # Paginated results
        offset = (page - 1) * page_size
        rows = conn.execute(
            f"SELECT * FROM todos WHERE {where} ORDER BY created_at DESC LIMIT ? OFFSET ?",
            params + [page_size, offset],
        ).fetchall()

    items = [_row_to_response(r) for r in rows]
    pages = math.ceil(total / page_size) if total > 0 else 1

    return PaginatedTodoResponse(items=items, total=total, page=page, page_size=page_size, pages=pages)


@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int, user: dict = Depends(get_current_user)):
    """Get a single todo by ID."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM todos WHERE id = ? AND user_id = ?", (todo_id, user["id"])
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return _row_to_response(row)


@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, update: TodoUpdate, user: dict = Depends(get_current_user)):
    """Update a todo item."""
    with get_db() as conn:
        existing = conn.execute(
            "SELECT * FROM todos WHERE id = ? AND user_id = ?", (todo_id, user["id"])
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

        # Build SET clause dynamically from provided fields
        fields_to_update = {}
        if update.title is not None:
            fields_to_update["title"] = update.title
        if update.description is not None:
            fields_to_update["description"] = update.description
        if update.completed is not None:
            fields_to_update["completed"] = int(update.completed)
        if update.priority is not None:
            fields_to_update["priority"] = update.priority.value
        if update.due_date is not None:
            fields_to_update["due_date"] = update.due_date

        if not fields_to_update:
            return _row_to_response(existing)

        fields_to_update["updated_at"] = datetime.now(timezone.utc).isoformat()

        set_clause = ", ".join(f"{k} = ?" for k in fields_to_update)
        values = list(fields_to_update.values()) + [todo_id, user["id"]]

        conn.execute(
            f"UPDATE todos SET {set_clause} WHERE id = ? AND user_id = ?",
            values,
        )
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()

    return _row_to_response(row)


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, user: dict = Depends(get_current_user)):
    """Delete a todo item."""
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM todos WHERE id = ? AND user_id = ?", (todo_id, user["id"])
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
