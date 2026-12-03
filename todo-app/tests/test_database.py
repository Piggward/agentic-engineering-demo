"""Tests for the startup schema step."""

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.pool import NullPool

import app.database
from app.database import Base, init_db

PRE_RELEASE_TODOS = """
CREATE TABLE todos (
    id VARCHAR(36) PRIMARY KEY,
    list_id VARCHAR(36) NOT NULL REFERENCES todo_lists(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    note TEXT,
    is_completed BOOLEAN,
    completed_at DATETIME,
    due_date DATETIME,
    priority VARCHAR(10),
    position INTEGER,
    created_at DATETIME,
    updated_at DATETIME
)
"""


def _pre_release_engine(tmp_path):
    """Build a SQLite file whose todos table predates the completer."""
    engine = create_engine(f"sqlite:///{tmp_path / 'todo.db'}", poolclass=NullPool)
    with engine.begin() as conn:
        # users and todo_lists already have their current shape; only todos predates it
        Base.metadata.tables["users"].create(conn)
        Base.metadata.tables["todo_lists"].create(conn)
        conn.execute(text(PRE_RELEASE_TODOS))
        conn.execute(
            text("INSERT INTO users (id, email, password) VALUES ('u1', 'old@example.com', 'pw')")
        )
        conn.execute(
            text("INSERT INTO todo_lists (id, user_id, name) VALUES ('l1', 'u1', 'Old List')")
        )
        conn.execute(
            text(
                "INSERT INTO todos (id, list_id, title, is_completed) "
                "VALUES ('t1', 'l1', 'Open task', 0)"
            )
        )
        conn.execute(
            text(
                "INSERT INTO todos (id, list_id, title, is_completed, completed_at) "
                "VALUES ('t2', 'l1', 'Done task', 1, '2026-11-01 10:00:00')"
            )
        )
    return engine


def _todos_state(engine):
    """Return the todos column names and rows."""
    columns = [c["name"] for c in inspect(engine).get_columns("todos")]
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT * FROM todos ORDER BY id")).mappings().all()
    return columns, [dict(r) for r in rows]


class TestInitDb:
    """Tests for init_db upgrading an existing database."""

    def test_init_db_adds_completer_and_keeps_rows(self, tmp_path, monkeypatch):
        """Test init_db adds completed_by_id to a pre-release todos table and is idempotent."""
        engine = _pre_release_engine(tmp_path)
        monkeypatch.setattr(app.database, "engine", engine)
        assert "completed_by_id" not in _todos_state(engine)[0]

        init_db()
        columns, rows = _todos_state(engine)
        assert "completed_by_id" in columns
        assert [(r["title"], bool(r["is_completed"])) for r in rows] == [
            ("Open task", False),
            ("Done task", True),
        ]
        assert rows[1]["completed_at"] is not None
        assert rows[1]["completed_by_id"] is None

        init_db()
        assert _todos_state(engine) == (columns, rows)
