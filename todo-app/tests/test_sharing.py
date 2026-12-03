"""Tests for list sharing and Recipient access."""

import re
from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from sqlalchemy import event, inspect
from sqlalchemy.exc import IntegrityError

from app.core.deps import create_session, get_own_lists, get_shared_lists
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
    def _setup(self, client, db_session, shared_list, stranger):
        """Add a todo to the shared list and act as the stranger."""
        self.todo_list = shared_list
        self.todo = _add_todo(db_session, shared_list, "Bread", 0)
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


def _make_list(db_session, user, name, position, color="#3b82f6"):
    """Create a list owned by the user."""
    todo_list = TodoList(user_id=user.id, name=name, color=color, position=position)
    db_session.add(todo_list)
    db_session.commit()
    db_session.refresh(todo_list)
    return todo_list


def _share(db_session, todo_list, user):
    """Share a list with the user."""
    share = ListShare(list_id=todo_list.id, user_id=user.id)
    db_session.add(share)
    db_session.commit()
    return share


def _shared_section(text):
    """Return the Shared with me section's markup, up to the end of the sidebar."""
    assert 'id="shared-lists"' in text
    return text.split('id="shared-lists"', 1)[1].split("</aside>", 1)[0]


def _own_section(text):
    """Return the reorder form's markup, which holds the User's own lists."""
    return text.split('id="sidebar-lists"', 1)[1].split("</form>", 1)[0]


def _entry(text, list_id):
    """Return one sidebar entry's markup, up to the next entry or the end of its section."""
    rest = text.split(f'id="list-{list_id}"', 1)[1]
    return re.split(r'class="list-item|</form>|id="shared-lists"', rest, maxsplit=1)[0]


def _header(text):
    """Return the list header's markup."""
    return text.split('class="list-header"', 1)[1].split('class="search-bar"', 1)[0]


def _is_active(text, list_id):
    """Return whether the sidebar entry of the list carries the active class."""
    return re.search(rf'class="list-item[^"]*\bactive\b[^"]*"\s+id="list-{list_id}"', text) is not None


@contextmanager
def _count_statements(db_session):
    """Collect the SQL statements run on the test database."""
    statements = []

    def record(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    bind = db_session.get_bind()
    event.listen(bind, "before_cursor_execute", record)
    try:
        yield statements
    finally:
        event.remove(bind, "before_cursor_execute", record)


@pytest.fixture
def third(db_session):
    """Create a third user who shares a list with the partner."""
    user = User(email="third@example.com", password="thirdpass")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def partner_sidebar(db_session, test_user, partner, third):
    """Give the partner "Work" and share "Groceries" and "chores" with them."""
    work = _make_list(db_session, partner, "Work", 0)
    groceries = _make_list(db_session, test_user, "Groceries", 0, "#ef4444")
    _add_todo(db_session, groceries, "Bread", 0)
    eggs = _add_todo(db_session, groceries, "Eggs", 1)
    eggs.is_completed = True
    db_session.commit()
    chores = _make_list(db_session, third, "chores", 0, "#10b981")
    _share(db_session, groceries, partner)
    _share(db_session, chores, partner)
    return SimpleNamespace(work=work, groceries=groceries, chores=chores)


class TestSidebarQueries:
    """Tests for the own-lists and shared-lists sidebar queries."""

    def test_shared_lists_only_shared_with_user(
        self, db_session, partner_sidebar, partner, third, stranger
    ):
        """Test only lists shared with the User come back, in case-insensitive name order."""
        _share(db_session, _make_list(db_session, third, "Attic", 1), stranger)
        names = [todo_list.name for todo_list in get_shared_lists(db_session, partner.id)]
        assert names == ["chores", "Groceries"]

    def test_owner_and_shares_loaded_without_further_query(
        self, db_session, partner_sidebar, test_user, partner
    ):
        """Test reading the Owner email and the shares runs no statement per list."""
        db_session.expire_all()
        shared = get_shared_lists(db_session, partner.id)
        own = get_own_lists(db_session, test_user.id)
        with _count_statements(db_session) as statements:
            emails = [todo_list.user.email for todo_list in shared]
            shared_flags = [bool(todo_list.shares) for todo_list in own]
        assert emails == ["third@example.com", "test@example.com"]
        assert shared_flags == [True]
        assert statements == []


class TestSharedWithMe:
    """Tests for the Shared with me sidebar section."""

    def test_section_lists_shared_entries(self, client, partner_sidebar, partner):
        """Test the partner sees own lists, then shared entries by name with Owner, color, count."""
        _act_as(client, partner)
        response = client.get(f"/app/lists/{partner_sidebar.work.id}")
        assert response.status_code == 200
        assert "Work" in _own_section(response.text)
        section = _shared_section(response.text)
        assert "Shared with me" in section
        assert section.index("chores") < section.index("Groceries")
        chores = _entry(section, partner_sidebar.chores.id)
        assert "third@example.com" in chores
        assert "#10b981" in chores
        assert f'id="list-{partner_sidebar.chores.id}-count">0<' in chores
        groceries = _entry(section, partner_sidebar.groceries.id)
        assert "test@example.com" in groceries
        assert "#ef4444" in groceries
        assert f'id="list-{partner_sidebar.groceries.id}-count">1<' in groceries

    def test_no_section_without_share(self, authenticated_client, db_session, test_list, partner):
        """Test no Shared with me section renders for a User without shares."""
        work = _make_list(db_session, partner, "Work", 0)
        _act_as(authenticated_client, partner)
        response = authenticated_client.get(f"/app/lists/{work.id}")
        assert 'id="shared-lists"' in response.text
        assert "Shared with me" not in response.text

        # After the Owner deletes the only list shared with the partner
        _share(db_session, test_list, partner)
        assert "Shared with me" in authenticated_client.get(f"/app/lists/{work.id}").text
        db_session.delete(test_list)
        db_session.commit()
        response = authenticated_client.get(f"/app/lists/{work.id}")
        assert "Shared with me" not in response.text

    def test_owner_page_has_no_section(self, authenticated_client, shared_list):
        """Test the Owner of a shared list gets no Shared with me section."""
        response = authenticated_client.get(f"/app/lists/{shared_list.id}")
        assert response.status_code == 200
        assert "Shared with me" not in response.text

    def test_shared_entry_opens_as_active_list(self, client, partner_sidebar, partner):
        """Test the shared entry loads the list at its URL and is the highlighted Active list."""
        groceries_id = partner_sidebar.groceries.id
        _act_as(client, partner)
        response = client.get(f"/app/lists/{groceries_id}")
        assert response.status_code == 200
        assert _is_active(response.text, groceries_id)
        assert not _is_active(response.text, partner_sidebar.work.id)
        entry = _entry(_shared_section(response.text), groceries_id)
        assert f'hx-get="/api/lists/{groceries_id}"' in entry
        assert f'hx-push-url="/app/lists/{groceries_id}"' in entry
        assert 'hx-target="#main-content"' in entry
        assert client.get(f"/api/lists/{groceries_id}").status_code == 200

    def test_section_outside_reorder_form(self, client, partner_sidebar, partner):
        """Test shared entries sit after the reorder form and carry no drag or management controls."""
        _act_as(client, partner)
        text = client.get(f"/app/lists/{partner_sidebar.work.id}").text
        form_end = text.index("</form>", text.index('id="sidebar-lists"'))
        assert text.index('id="shared-lists"') > form_end
        section = _shared_section(text)
        for markup in ("drag-handle", 'name="list_id"', "edit-list-btn", "delete-list-btn"):
            assert markup not in section


class TestSharedCounts:
    """Tests for the Incomplete count of a shared entry."""

    def test_task_actions_update_shared_count(
        self, client, db_session, partner_sidebar, partner, test_user
    ):
        """Test the partner's quick-add and complete swap the shared entry's count."""
        groceries_id = partner_sidebar.groceries.id
        count_id = f'id="list-{groceries_id}-count"'
        _act_as(client, partner)
        page = client.get(f"/app/lists/{groceries_id}").text
        assert count_id in _shared_section(page)

        response = client.post("/api/todos", data={"list_id": groceries_id, "title": "Milk"})
        assert f'{count_id} hx-swap-oob="true">2<' in response.text
        bread = db_session.query(Todo).filter(Todo.title == "Bread").one()
        response = client.patch(f"/api/todos/{bread.id}/toggle")
        assert f'{count_id} hx-swap-oob="true">1<' in response.text

        _act_as(client, test_user)
        page = client.get(f"/app/lists/{groceries_id}").text
        assert f'{count_id}>1<' in _entry(_own_section(page), groceries_id)


class TestSidebarResponses:
    """Tests for the sidebar fragments of GET /api/lists and reorder."""

    def _assert_sidebar(self, text, sidebar, home):
        """Assert own lists Home then Work, and the out-of-band Shared with me section."""
        assert text.index(f'id="list-{home.id}"') < text.index(f'id="list-{sidebar.work.id}"')
        oob = re.search(r'<div id="shared-lists"[^>]*hx-swap-oob="true"', text)
        assert oob is not None
        section = text[oob.start():]
        assert "Shared with me" in section
        assert "third@example.com" in _entry(section, sidebar.chores.id)
        assert f'id="list-{sidebar.chores.id}-count">0<' in section
        assert "test@example.com" in _entry(section, sidebar.groceries.id)
        assert f'id="list-{sidebar.groceries.id}-count">1<' in section

    def test_reorder_and_get_render_section(self, client, db_session, partner_sidebar, partner):
        """Test reorder and GET /api/lists render own lists in order and the section."""
        home = _make_list(db_session, partner, "Home", 1)
        _act_as(client, partner)
        response = client.post(
            "/api/lists/reorder", data={"list_id": [home.id, partner_sidebar.work.id]}
        )
        assert response.status_code == 200
        self._assert_sidebar(response.text, partner_sidebar, home)
        response = client.get("/api/lists")
        assert response.status_code == 200
        self._assert_sidebar(response.text, partner_sidebar, home)

    def test_reorder_touches_only_own_lists(
        self, client, db_session, partner_sidebar, partner, test_user
    ):
        """Test a reorder naming a shared list moves only the partner's own lists."""
        groceries = partner_sidebar.groceries
        work = partner_sidebar.work
        home = _make_list(db_session, partner, "Home", 1)
        errands = _make_list(db_session, test_user, "Errands", 1)
        _act_as(client, partner)
        client.post("/api/lists/reorder", data={"list_id": [groceries.id, home.id, work.id]})
        db_session.expire_all()
        assert home.position < work.position
        assert groceries.position == 0

        # Groceries last in the request would move to position 2 if reorder touched it
        client.post("/api/lists/reorder", data={"list_id": [home.id, work.id, groceries.id]})
        db_session.expire_all()
        assert groceries.position == 0

        _act_as(client, test_user)
        text = client.get("/api/lists").text
        assert text.index(f'id="list-{groceries.id}"') < text.index(f'id="list-{errands.id}"')


class TestAutoSelect:
    """Tests for the list /app opens."""

    def test_app_picks_own_list_first(self, client, partner_sidebar, partner, db_session):
        """Test /app opens the first shared entry only while the User owns no list."""
        db_session.delete(partner_sidebar.work)
        db_session.commit()
        _act_as(client, partner)
        response = client.get("/app", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["location"] == f"/app/lists/{partner_sidebar.chores.id}"

        client.post("/api/lists", data={"name": "Work"})
        work = db_session.query(TodoList).filter(
            TodoList.user_id == partner.id, TodoList.name == "Work"
        ).one()
        response = client.get("/app", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["location"] == f"/app/lists/{work.id}"

    def test_app_without_lists_renders_empty_state(self, client, stranger):
        """Test /app renders the empty state for a User with no own or shared list."""
        _act_as(client, stranger)
        response = client.get("/app", follow_redirects=False)
        assert response.status_code == 200
        assert b"Select a list to get started" in response.content


class TestSharedMarker:
    """Tests for the Owner's shared marker."""

    def test_marker_on_shared_list_only(self, client, db_session, test_user, partner):
        """Test the marker shows on the Owner's shared list and not elsewhere."""
        groceries = _make_list(db_session, test_user, "Groceries", 0)
        work = _make_list(db_session, test_user, "Work", 1)
        _share(db_session, groceries, partner)

        _act_as(client, test_user)
        text = client.get(f"/app/lists/{groceries.id}").text
        assert "shared-marker" in _entry(_own_section(text), groceries.id)
        assert "shared-marker" not in _entry(_own_section(text), work.id)
        assert "shared-marker" in _header(text)
        assert "shared-marker" in _header(client.get(f"/api/lists/{groceries.id}").text)
        text = client.get(f"/app/lists/{work.id}").text
        assert "shared-marker" not in _header(text)
        assert "shared-marker" not in _entry(_own_section(text), work.id)

        _act_as(client, partner)
        assert "shared-marker" not in client.get(f"/app/lists/{groceries.id}").text
        assert "shared-marker" not in client.get(f"/api/lists/{groceries.id}").text

    def test_marker_follows_current_shares(self, authenticated_client, db_session, test_list, partner):
        """Test the marker appears after a share and is gone once the share is deleted."""
        url = f"/app/lists/{test_list.id}"
        assert "shared-marker" not in authenticated_client.get(url).text

        authenticated_client.post(
            f"/api/lists/{test_list.id}/shares", data={"email": "partner@example.com"}
        )
        text = authenticated_client.get(url).text
        assert "shared-marker" in _entry(_own_section(text), test_list.id)
        assert "shared-marker" in _header(text)

        db_session.delete(db_session.query(ListShare).one())
        db_session.commit()
        text = authenticated_client.get(url).text
        assert "shared-marker" not in _entry(_own_section(text), test_list.id)
        assert "shared-marker" not in _header(text)


class TestSidebarQueryCount:
    """Tests that sidebar renders add no per-list query for sharing."""

    def _statements(self, client, db_session, url):
        """Count the SQL statements of one request on a fresh identity map."""
        db_session.expire_all()
        with _count_statements(db_session) as statements:
            assert client.get(url).status_code == 200
        return len(statements)

    def test_shared_own_list_adds_at_most_one(self, client, db_session, test_user, partner):
        """Test one more own list with a share raises the Owner's sidebar statements by at most 1."""
        first = _make_list(db_session, test_user, "First", 0)
        _act_as(client, test_user)
        urls = ("/api/lists", f"/app/lists/{first.id}")
        before = [self._statements(client, db_session, url) for url in urls]
        _share(db_session, _make_list(db_session, test_user, "Second", 1), partner)
        after = [self._statements(client, db_session, url) for url in urls]
        assert all(a - b <= 1 for a, b in zip(after, before)), (before, after)

    def test_shared_list_adds_at_most_one(self, client, db_session, partner_sidebar, partner, third):
        """Test one more list shared with the partner raises their sidebar statements by at most 1."""
        _act_as(client, partner)
        urls = ("/api/lists", f"/app/lists/{partner_sidebar.work.id}")
        before = [self._statements(client, db_session, url) for url in urls]
        _share(db_session, _make_list(db_session, third, "Attic", 1), partner)
        after = [self._statements(client, db_session, url) for url in urls]
        assert all(a - b <= 1 for a, b in zip(after, before)), (before, after)


def _shared_user_ids(db_session, todo_list):
    """Return the ids of the users the list is shared with."""
    db_session.expire_all()
    return {
        share.user_id
        for share in db_session.query(ListShare).filter(ListShare.list_id == todo_list.id)
    }


def _recipients(text):
    """Return the Share dialog's Recipient list markup, which the form's placeholder email precedes."""
    return text.split('id="share-recipients"', 1)[1].split("</sl-dialog>", 1)[0]


@pytest.fixture
def two_recipients(db_session, shared_list, partner, third):
    """Share the test list with the partner and the third user."""
    _share(db_session, shared_list, third)
    return shared_list


class TestRemoveRecipient:
    """Tests for the Owner removing a Recipient."""

    def test_owner_removes_recipient(
        self, authenticated_client, db_session, two_recipients, partner, third
    ):
        """Test the Owner's remove deletes only that share and returns the updated Recipients."""
        response = authenticated_client.delete(
            f"/api/lists/{two_recipients.id}/shares/{partner.id}"
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/html")
        assert b'id="share-recipients"' in response.content
        assert b"third@example.com" in response.content
        assert b"partner@example.com" not in response.content
        assert _shared_user_ids(db_session, two_recipients) == {third.id}

    def test_recipient_remove_forbidden(self, client, db_session, two_recipients, partner, third):
        """Test a Recipient's remove of another Recipient or of themself answers 403."""
        _act_as(client, partner)
        for user in (third, partner):
            response = client.delete(f"/api/lists/{two_recipients.id}/shares/{user.id}")
            assert response.status_code == 403
        assert _shared_user_ids(db_session, two_recipients) == {partner.id, third.id}

    def test_stranger_remove_not_found(self, client, db_session, shared_list, partner, stranger):
        """Test a stranger's remove answers 404 and keeps the share."""
        _act_as(client, stranger)
        response = client.delete(f"/api/lists/{shared_list.id}/shares/{partner.id}")
        assert response.status_code == 404
        assert _shared_user_ids(db_session, shared_list) == {partner.id}

    def test_remove_unshared_user_not_found(
        self, authenticated_client, db_session, shared_list, partner, stranger
    ):
        """Test removing a registered user with no share answers 404 and changes nothing."""
        response = authenticated_client.delete(
            f"/api/lists/{shared_list.id}/shares/{stranger.id}"
        )
        assert response.status_code == 404
        assert _shared_user_ids(db_session, shared_list) == {partner.id}

    def test_remove_own_id_not_found(
        self, authenticated_client, db_session, shared_list, partner, test_user
    ):
        """Test the Owner removing their own id answers 404 and changes nothing."""
        response = authenticated_client.delete(
            f"/api/lists/{shared_list.id}/shares/{test_user.id}"
        )
        assert response.status_code == 404
        assert _shared_user_ids(db_session, shared_list) == {partner.id}

    def test_remove_already_removed_not_found(
        self, authenticated_client, db_session, two_recipients, partner, third
    ):
        """Test removing a Recipient a second time answers 404 and keeps the other share."""
        url = f"/api/lists/{two_recipients.id}/shares/{partner.id}"
        assert authenticated_client.delete(url).status_code == 200
        assert authenticated_client.delete(url).status_code == 404
        assert _shared_user_ids(db_session, two_recipients) == {third.id}


class TestShareDialogRemove:
    """Tests for the Remove control in the Share dialog."""

    def test_remove_control_per_recipient(self, authenticated_client, two_recipients, partner, third):
        """Test each Recipient row has a Remove control sending its remove, with no inline onclick."""
        response = authenticated_client.get(f"/app/lists/{two_recipients.id}")
        assert response.status_code == 200
        tags = re.findall(rb"<sl-button[^>]*remove-recipient-btn[^>]*>", response.content)
        assert len(tags) == 2
        for user in (partner, third):
            url = f'hx-delete="/api/lists/{two_recipients.id}/shares/{user.id}"'.encode()
            tag = next(tag for tag in tags if url in tag)
            assert b'hx-target="#share-recipients"' in tag
            assert b"onclick" not in tag


class TestLeaveList:
    """Tests for a Recipient leaving a shared list."""

    def test_recipient_leaves(self, client, db_session, two_recipients, partner, third, test_user):
        """Test Leave deletes only the Recipient's share, redirects to /app, and the Owner's dialog drops them."""
        _act_as(client, partner)
        response = client.delete(f"/api/lists/{two_recipients.id}/shares")
        assert response.status_code == 200
        assert response.headers["HX-Redirect"] == "/app"
        assert response.content == b""
        assert _shared_user_ids(db_session, two_recipients) == {third.id}

        _act_as(client, test_user)
        recipients = _recipients(client.get(f"/app/lists/{two_recipients.id}").text)
        assert "third@example.com" in recipients
        assert "partner@example.com" not in recipients

    def test_owner_leave_not_found(self, authenticated_client, db_session, shared_list, partner):
        """Test the Owner's Leave answers 404 and keeps the share."""
        response = authenticated_client.delete(f"/api/lists/{shared_list.id}/shares")
        assert response.status_code == 404
        assert _shared_user_ids(db_session, shared_list) == {partner.id}

    def test_leave_twice_not_found(self, client, db_session, two_recipients, partner, third):
        """Test a second Leave by the same Recipient answers 404 and changes nothing."""
        _act_as(client, partner)
        url = f"/api/lists/{two_recipients.id}/shares"
        assert client.delete(url).status_code == 200
        assert client.delete(url).status_code == 404
        assert _shared_user_ids(db_session, two_recipients) == {third.id}

    def test_stranger_leave_not_found(self, client, db_session, shared_list, partner, stranger):
        """Test a stranger's Leave answers 404 and keeps the partner's share."""
        _act_as(client, stranger)
        response = client.delete(f"/api/lists/{shared_list.id}/shares")
        assert response.status_code == 404
        assert _shared_user_ids(db_session, shared_list) == {partner.id}


class TestLeaveButton:
    """Tests for the Recipient's Leave button."""

    def _leave_button_tag(self, content):
        """Return the Leave button's opening tag, or None."""
        match = re.search(rb"<sl-button[^>]*leave-list-header-btn[^>]*>", content)
        return match.group(0) if match else None

    def test_recipient_header_has_leave(self, client, shared_list, partner):
        """Test the Recipient's page and list load show Leave without inline onclick."""
        _act_as(client, partner)
        for url in (f"/app/lists/{shared_list.id}", f"/api/lists/{shared_list.id}"):
            tag = self._leave_button_tag(client.get(url).content)
            assert tag is not None
            assert b"onclick" not in tag

    def test_owner_header_has_no_leave(self, authenticated_client, shared_list):
        """Test the Owner's page and list load have no Leave button."""
        for url in (f"/app/lists/{shared_list.id}", f"/api/lists/{shared_list.id}"):
            assert b"leave-list-header-btn" not in authenticated_client.get(url).content
