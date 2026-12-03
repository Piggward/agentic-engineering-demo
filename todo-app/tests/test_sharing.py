"""Tests for list sharing and Recipient access."""

import re

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from app.core.deps import create_session
from app.database import ListShare, Todo, TodoList, User


def _act_as(client, user):
    """Switch the client's session to the given user."""
    client.cookies.set("session_id", create_session(user.id))


def _add_todo(db_session, todo_list, title, position):
    """Add a todo to a list."""
    todo = Todo(list_id=todo_list.id, title=title, priority="low", position=position)
    db_session.add(todo)
    db_session.commit()
    db_session.refresh(todo)
    return todo


def _share_count(db_session, todo_list):
    """Count the shares of a list."""
    return db_session.query(ListShare).filter(ListShare.list_id == todo_list.id).count()


@pytest.fixture
def stranger(db_session):
    """Create a user with no share of the test list."""
    user = User(email="stranger@example.com", password="strangerpass")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


class TestListShare:
    """Tests for the list_shares table."""

    def test_duplicate_share_rejected(self, db_session, shared_list, partner):
        """Test a second share of the same list with the same user violates the constraint."""
        db_session.add(ListShare(list_id=shared_list.id, user_id=partner.id))
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_user_id_indexed(self, db_session):
        """Test the Shared with me lookup by user_id is indexed."""
        indexes = inspect(db_session.get_bind()).get_indexes("list_shares")
        assert any(index["column_names"] == ["user_id"] for index in indexes)

    def test_delete_list_removes_share(self, db_session, shared_list):
        """Test deleting a list removes its shares."""
        db_session.delete(shared_list)
        db_session.commit()
        assert db_session.query(ListShare).count() == 0

    def test_delete_recipient_removes_share(self, db_session, shared_list, partner):
        """Test deleting a Recipient removes their shares."""
        db_session.delete(partner)
        db_session.commit()
        assert db_session.query(ListShare).count() == 0
        assert db_session.query(TodoList).filter(TodoList.id == shared_list.id).count() == 1


class TestRecipientAccess:
    """Tests for a Recipient working a shared list."""

    def test_recipient_opens_list_page(self, client, db_session, shared_list, partner):
        """Test the Recipient gets the list page with its todos."""
        _add_todo(db_session, shared_list, "Bread", 0)
        _act_as(client, partner)
        response = client.get(f"/app/lists/{shared_list.id}", follow_redirects=False)
        assert response.status_code == 200
        assert b"Test List" in response.content
        assert b"Bread" in response.content

    def test_recipient_loads_list(self, client, db_session, shared_list, partner):
        """Test the Recipient gets the list through the sidebar's HTMX load."""
        _add_todo(db_session, shared_list, "Bread", 0)
        _act_as(client, partner)
        response = client.get(f"/api/lists/{shared_list.id}")
        assert response.status_code == 200
        assert b"Test List" in response.content
        assert b"Bread" in response.content

    def test_recipient_quick_adds_todo(self, client, db_session, shared_list, partner):
        """Test the Recipient quick-adds a todo into the shared list."""
        _act_as(client, partner)
        response = client.post("/api/todos", data={"list_id": shared_list.id, "title": "Milk"})
        assert response.status_code == 200
        assert b"Milk" in response.content
        assert db_session.query(Todo).filter(
            Todo.list_id == shared_list.id, Todo.title == "Milk"
        ).count() == 1

    def test_recipient_quick_add_blank_title(self, client, db_session, shared_list, partner):
        """Test the Recipient gets the Owner's validation on a blank title."""
        _act_as(client, partner)
        response = client.post("/api/todos", data={"list_id": shared_list.id, "title": "   "})
        assert response.status_code == 200
        assert b"Title is required" in response.content
        assert db_session.query(Todo).count() == 0

    def test_recipient_gets_todo(self, client, db_session, shared_list, partner):
        """Test the Recipient gets a single todo of the shared list."""
        bread = _add_todo(db_session, shared_list, "Bread", 0)
        _act_as(client, partner)
        response = client.get(f"/api/todos/{bread.id}")
        assert response.status_code == 200
        assert b"Bread" in response.content

    def test_recipient_edits_todo(self, client, db_session, shared_list, partner):
        """Test the Recipient edits a todo of the shared list."""
        bread = _add_todo(db_session, shared_list, "Bread", 0)
        _act_as(client, partner)
        response = client.put(
            f"/api/todos/{bread.id}",
            data={"title": "Rye bread", "note": "Sliced", "priority": "high"},
        )
        assert response.status_code == 200
        assert b"Rye bread" in response.content
        db_session.refresh(bread)
        assert bread.title == "Rye bread"
        assert bread.note == "Sliced"
        assert bread.priority == "high"

    def test_recipient_completes_todo(self, client, db_session, shared_list, partner):
        """Test the Recipient completes a todo and gets the count update."""
        eggs = _add_todo(db_session, shared_list, "Eggs", 0)
        _act_as(client, partner)
        response = client.patch(f"/api/todos/{eggs.id}/toggle")
        assert response.status_code == 200
        assert f"list-{shared_list.id}-count".encode() in response.content
        db_session.refresh(eggs)
        assert eggs.is_completed is True
        assert eggs.completed_at is not None

    def test_recipient_reorders_todo(self, client, db_session, shared_list, partner):
        """Test the Recipient moves a todo to first position."""
        bread = _add_todo(db_session, shared_list, "Bread", 0)
        eggs = _add_todo(db_session, shared_list, "Eggs", 1)
        milk = _add_todo(db_session, shared_list, "Milk", 2)
        _act_as(client, partner)
        response = client.post(f"/api/todos/{milk.id}/reorder", data={"position": 0})
        assert response.status_code == 200
        for todo in (bread, eggs, milk):
            db_session.refresh(todo)
        assert [milk.position, bread.position, eggs.position] == [0, 1, 2]

    def test_recipient_searches_todos(self, client, db_session, shared_list, partner):
        """Test the Recipient searches the shared list."""
        _add_todo(db_session, shared_list, "Milk", 0)
        _add_todo(db_session, shared_list, "Bread", 1)
        _act_as(client, partner)
        response = client.get(f"/api/todos/search?list_id={shared_list.id}&q=mil")
        assert response.status_code == 200
        assert b"Milk" in response.content
        assert b"Bread" not in response.content

    def test_recipient_deletes_todo(self, client, db_session, shared_list, partner):
        """Test the Recipient deletes a todo of the shared list."""
        bread = _add_todo(db_session, shared_list, "Bread", 0)
        _act_as(client, partner)
        response = client.delete(f"/api/todos/{bread.id}")
        assert response.status_code == 200
        assert db_session.query(Todo).filter(Todo.id == bread.id).count() == 0


class TestStrangerAccess:
    """Tests that a user with no share gets today's responses."""

    @pytest.fixture(autouse=True)
    def _setup(self, client, db_session, test_list, partner, stranger):
        """Share the test list with the partner, add a todo, and act as the stranger."""
        db_session.add(ListShare(list_id=test_list.id, user_id=partner.id))
        db_session.commit()
        self.todo_list = test_list
        self.todo = _add_todo(db_session, test_list, "Bread", 0)
        self.db = db_session
        _act_as(client, stranger)

    def _assert_unchanged(self):
        """Assert the list, its todo and its share are as set up."""
        self.db.expire_all()
        assert self.db.query(TodoList).filter(TodoList.id == self.todo_list.id).one().name == "Test List"
        todos = self.db.query(Todo).filter(Todo.list_id == self.todo_list.id).all()
        assert [(t.title, t.is_completed, t.position) for t in todos] == [("Bread", False, 0)]
        assert _share_count(self.db, self.todo_list) == 1

    def test_list_page_redirects(self, client):
        """Test the stranger's list page request redirects to /app."""
        response = client.get(f"/app/lists/{self.todo_list.id}", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["location"] == "/app"

    def test_get_list_not_found(self, client):
        """Test the stranger's list load answers 404."""
        response = client.get(f"/api/lists/{self.todo_list.id}")
        assert response.status_code == 404
        assert b"Bread" not in response.content

    def test_update_list_not_found(self, client):
        """Test the stranger's list update answers 404."""
        response = client.put(f"/api/lists/{self.todo_list.id}", data={"name": "Mine"})
        assert response.status_code == 404
        self._assert_unchanged()

    def test_delete_list_not_found(self, client):
        """Test the stranger's list delete answers 404."""
        response = client.delete(f"/api/lists/{self.todo_list.id}")
        assert response.status_code == 404
        self._assert_unchanged()

    def test_share_list_not_found(self, client):
        """Test the stranger's share answers 404."""
        response = client.post(
            f"/api/lists/{self.todo_list.id}/shares", data={"email": "stranger@example.com"}
        )
        assert response.status_code == 404
        self._assert_unchanged()

    def test_search_not_found(self, client):
        """Test the stranger's search answers 404."""
        response = client.get(f"/api/todos/search?list_id={self.todo_list.id}&q=bre")
        assert response.status_code == 404
        assert b"Bread" not in response.content

    def test_quick_add_not_found(self, client):
        """Test the stranger's quick-add answers 404."""
        response = client.post("/api/todos", data={"list_id": self.todo_list.id, "title": "Milk"})
        assert response.status_code == 404
        self._assert_unchanged()

    def test_get_todo_forbidden(self, client):
        """Test the stranger's todo load answers 403."""
        response = client.get(f"/api/todos/{self.todo.id}")
        assert response.status_code == 403
        assert b"Bread" not in response.content

    def test_update_todo_forbidden(self, client):
        """Test the stranger's todo update answers 403."""
        response = client.put(f"/api/todos/{self.todo.id}", data={"title": "Hacked"})
        assert response.status_code == 403
        self._assert_unchanged()

    def test_toggle_todo_forbidden(self, client):
        """Test the stranger's toggle answers 403."""
        response = client.patch(f"/api/todos/{self.todo.id}/toggle")
        assert response.status_code == 403
        self._assert_unchanged()

    def test_delete_todo_forbidden(self, client):
        """Test the stranger's todo delete answers 403."""
        response = client.delete(f"/api/todos/{self.todo.id}")
        assert response.status_code == 403
        self._assert_unchanged()

    def test_reorder_todo_forbidden(self, client, db_session):
        """Test the stranger's reorder answers 403."""
        _add_todo(db_session, self.todo_list, "Eggs", 1)
        response = client.post(f"/api/todos/{self.todo.id}/reorder", data={"position": 1})
        assert response.status_code == 403
        db_session.refresh(self.todo)
        assert self.todo.position == 0


class TestOwnerOnly:
    """Tests that list management stays with the Owner."""

    def test_recipient_update_forbidden(self, client, db_session, shared_list, partner):
        """Test the Recipient's list update answers 403 and leaves the list unchanged."""
        _act_as(client, partner)
        response = client.put(
            f"/api/lists/{shared_list.id}", data={"name": "Mine", "color": "#ef4444"}
        )
        assert response.status_code == 403
        assert b"Not authorized" in response.content
        db_session.refresh(shared_list)
        assert shared_list.name == "Test List"
        assert shared_list.color == "#3b82f6"

    def test_recipient_delete_forbidden(self, client, db_session, shared_list, partner):
        """Test the Recipient's list delete answers 403 and keeps the list and share."""
        _act_as(client, partner)
        response = client.delete(f"/api/lists/{shared_list.id}")
        assert response.status_code == 403
        assert "HX-Redirect" not in response.headers
        assert db_session.query(TodoList).filter(TodoList.id == shared_list.id).count() == 1
        assert _share_count(db_session, shared_list) == 1

    def test_owner_delete_removes_list_todos_and_shares(
        self, authenticated_client, db_session, shared_list, partner
    ):
        """Test the Owner deleting a shared list removes its todo and share, and the Recipient loses it."""
        list_id = shared_list.id
        _add_todo(db_session, shared_list, "Bread", 0)
        response = authenticated_client.delete(f"/api/lists/{list_id}")
        assert response.status_code == 200
        db_session.expire_all()
        assert db_session.query(TodoList).filter(TodoList.id == list_id).count() == 0
        assert db_session.query(Todo).filter(Todo.list_id == list_id).count() == 0
        assert db_session.query(ListShare).filter(ListShare.list_id == list_id).count() == 0

        _act_as(authenticated_client, partner)
        response = authenticated_client.get(f"/app/lists/{list_id}", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["location"] == "/app"


class TestShareList:
    """Tests for the share action."""

    def test_share_with_registered_user(self, authenticated_client, db_session, test_list, partner):
        """Test the Owner shares a list and sees the Recipient in the response."""
        response = authenticated_client.post(
            f"/api/lists/{test_list.id}/shares", data={"email": "partner@example.com"}
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert b'id="share-recipients"' in response.content
        assert b"partner@example.com" in response.content
        share = db_session.query(ListShare).filter(ListShare.list_id == test_list.id).one()
        assert share.user_id == partner.id

    def test_share_trims_whitespace(self, authenticated_client, db_session, test_list, partner):
        """Test surrounding whitespace in the email is ignored."""
        response = authenticated_client.post(
            f"/api/lists/{test_list.id}/shares", data={"email": "  partner@example.com  "}
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        share = db_session.query(ListShare).filter(ListShare.list_id == test_list.id).one()
        assert share.user_id == partner.id

    def test_share_unknown_email(self, authenticated_client, db_session, test_list, partner):
        """Test an unregistered email is rejected."""
        response = authenticated_client.post(
            f"/api/lists/{test_list.id}/shares", data={"email": "nobody@example.com"}
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert b"No user with that email" in response.content
        assert _share_count(db_session, test_list) == 0

    def test_share_email_case_mismatch(self, authenticated_client, db_session, test_list, partner):
        """Test the email match is exact, so a different letter case is unknown."""
        response = authenticated_client.post(
            f"/api/lists/{test_list.id}/shares", data={"email": "Partner@Example.com"}
        )
        assert response.status_code == 200
        assert b"No user with that email" in response.content
        assert _share_count(db_session, test_list) == 0

    def test_share_with_self(self, authenticated_client, db_session, test_list):
        """Test the Owner cannot share with themself."""
        response = authenticated_client.post(
            f"/api/lists/{test_list.id}/shares", data={"email": "test@example.com"}
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert b"You already own this list" in response.content
        assert _share_count(db_session, test_list) == 0

    def test_share_twice(self, authenticated_client, db_session, shared_list):
        """Test a second share with the same user is rejected without a server error."""
        response = authenticated_client.post(
            f"/api/lists/{shared_list.id}/shares", data={"email": "partner@example.com"}
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert b"Already shared with this user" in response.content
        assert _share_count(db_session, shared_list) == 1

    def test_share_blank_email(self, authenticated_client, db_session, test_list):
        """Test a blank email is rejected."""
        response = authenticated_client.post(
            f"/api/lists/{test_list.id}/shares", data={"email": "   "}
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert b"Email is required" in response.content
        assert _share_count(db_session, test_list) == 0

    def test_recipient_cannot_share(self, client, db_session, shared_list, partner):
        """Test a Recipient's share answers 403 and records nothing."""
        third = User(email="third@example.com", password="thirdpass")
        db_session.add(third)
        db_session.commit()
        _act_as(client, partner)
        response = client.post(
            f"/api/lists/{shared_list.id}/shares", data={"email": "third@example.com"}
        )
        assert response.status_code == 403
        assert response.headers["content-type"].startswith("text/html")
        assert b"Not authorized" in response.content
        assert _share_count(db_session, shared_list) == 1


class TestListHeader:
    """Tests for the Owner and Recipient list headers."""

    def _share_button_tag(self, content):
        """Return the Share button's opening tag, or None."""
        match = re.search(rb"<sl-icon-button[^>]*share-list-header-btn[^>]*>", content)
        return match.group(0) if match else None

    def test_owner_page_has_share_dialog(self, authenticated_client, shared_list):
        """Test the Owner's page has a Share button without inline onclick and lists the Recipient."""
        response = authenticated_client.get(f"/app/lists/{shared_list.id}")
        assert response.status_code == 200
        tag = self._share_button_tag(response.content)
        assert tag is not None
        assert b"onclick" not in tag
        assert b'id="share-list-dialog"' in response.content
        assert b"partner@example.com" in response.content
        assert b"Shared by" not in response.content

    def test_owner_list_load_has_share_dialog(self, authenticated_client, shared_list):
        """Test the Owner's HTMX list load has the Share button and the Recipient."""
        response = authenticated_client.get(f"/api/lists/{shared_list.id}")
        assert response.status_code == 200
        tag = self._share_button_tag(response.content)
        assert tag is not None
        assert b"onclick" not in tag
        assert b"partner@example.com" in response.content

    def test_recipient_header(self, client, shared_list, partner):
        """Test the Recipient's header names the Owner and has no management buttons."""
        _act_as(client, partner)
        for url in (f"/app/lists/{shared_list.id}", f"/api/lists/{shared_list.id}"):
            response = client.get(url)
            assert response.status_code == 200
            assert b"Shared by test@example.com" in response.content
            assert b"edit-list-header-btn" not in response.content
            assert b"delete-list-header-btn" not in response.content
            assert b"share-list-header-btn" not in response.content
            assert b"share-list-dialog" not in response.content
