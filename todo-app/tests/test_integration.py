"""Integration tests for full user journeys."""

import re
from datetime import datetime, timezone

import pytest
from sqlalchemy import func

from app.database import ListShare, Todo, TodoList, User


class TestUserJourneys:
    """Full user journey integration tests."""

    def test_register_create_list_add_todo_logout_login_verify(self, client, db_session):
        """Test complete user journey: register -> add list -> add todo -> logout -> login -> verify."""
        # Register
        response = client.post(
            "/auth/register",
            data={
                "email": "journey@example.com",
                "password": "journey123",
                "confirm_password": "journey123",
            },
        )
        assert response.status_code == 200
        assert "session_id" in client.cookies

        # Create list
        response = client.post(
            "/api/lists",
            data={
                "name": "Journey List",
                "description": "Test journey",
                "color": "#10b981",
            },
        )
        assert response.status_code == 200

        # Get the created list
        created_list = db_session.query(TodoList).filter(TodoList.name == "Journey List").first()
        assert created_list is not None

        # Add todo
        response = client.post(
            "/api/todos",
            data={
                "list_id": created_list.id,
                "title": "Journey Todo",
            },
        )
        assert response.status_code == 200

        # Logout
        response = client.post("/auth/logout")
        assert response.status_code == 200

        # Login again
        response = client.post(
            "/auth/login",
            data={
                "email": "journey@example.com",
                "password": "journey123",
            },
        )
        assert response.status_code == 200

        # Verify data persisted
        response = client.get(f"/api/lists/{created_list.id}")
        assert response.status_code == 200
        assert b"Journey List" in response.content
        assert b"Journey Todo" in response.content

    def test_delete_list_cascades_to_todos(self, authenticated_client, test_user, db_session):
        """Test that deleting a list also deletes all its todos."""
        # Create list with multiple todos
        todo_list = TodoList(
            user_id=test_user.id,
            name="Cascade Test List",
            position=0,
        )
        db_session.add(todo_list)
        db_session.commit()

        # Add todos
        for i in range(5):
            todo = Todo(
                list_id=todo_list.id,
                title=f"Cascade Todo {i}",
                position=i,
            )
            db_session.add(todo)
        db_session.commit()

        # Verify todos exist
        todo_count = db_session.query(Todo).filter(Todo.list_id == todo_list.id).count()
        assert todo_count == 5

        # Delete list
        list_id = todo_list.id
        response = authenticated_client.delete(f"/api/lists/{list_id}")
        assert response.status_code == 200

        # Verify list deleted
        deleted_list = db_session.query(TodoList).filter(TodoList.id == list_id).first()
        assert deleted_list is None

        # Verify all todos deleted (CASCADE)
        remaining_todos = db_session.query(Todo).filter(Todo.list_id == list_id).count()
        assert remaining_todos == 0

    def test_delete_user_cascades_to_lists_and_todos(self, db_session):
        """Test that deleting a user cascades to all their lists and todos."""
        # Create user
        user = User(email="cascade@example.com", password="cascade123")
        db_session.add(user)
        db_session.commit()

        # Create lists with todos
        for i in range(2):
            todo_list = TodoList(
                user_id=user.id,
                name=f"User List {i}",
                position=i,
            )
            db_session.add(todo_list)
            db_session.commit()

            for j in range(3):
                todo = Todo(
                    list_id=todo_list.id,
                    title=f"User Todo {i}-{j}",
                    position=j,
                )
                db_session.add(todo)
        db_session.commit()

        # Verify data exists
        list_count = db_session.query(TodoList).filter(TodoList.user_id == user.id).count()
        assert list_count == 2

        # Delete user
        user_id = user.id
        db_session.delete(user)
        db_session.commit()

        # Verify all data deleted
        remaining_lists = db_session.query(TodoList).filter(TodoList.user_id == user_id).count()
        assert remaining_lists == 0

    def test_protected_route_redirect_with_next(self, client, test_user, db_session):
        """Test that protected routes redirect to login with next parameter."""
        # Create a list for the user
        todo_list = TodoList(
            user_id=test_user.id,
            name="Protected List",
            position=0,
        )
        db_session.add(todo_list)
        db_session.commit()

        # Try to access without authentication
        response = client.get(f"/app/lists/{todo_list.id}", follow_redirects=False)
        assert response.status_code == 302
        assert f"/login?next=/app/lists/{todo_list.id}" in response.headers["location"]

    def test_todo_completion_updates_count(self, authenticated_client, test_list, db_session):
        """Test that completing a todo updates the list count via OOB swap."""
        # Create todo
        todo = Todo(
            list_id=test_list.id,
            title="Count Test Todo",
            position=0,
        )
        db_session.add(todo)
        db_session.commit()

        # Toggle completion
        response = authenticated_client.patch(f"/api/todos/{todo.id}/toggle")
        assert response.status_code == 200

        # Response should include OOB swap for count
        assert b"hx-swap-oob" in response.content

    def test_todo_search_filters_correctly(self, authenticated_client, test_list, db_session):
        """Test that search filters todos correctly."""
        # Create todos with different titles
        todos_data = [
            "Buy groceries",
            "Buy new laptop",
            "Call mom",
            "Send email to boss",
            "Buy birthday gift",
        ]
        for i, title in enumerate(todos_data):
            todo = Todo(list_id=test_list.id, title=title, position=i)
            db_session.add(todo)
        db_session.commit()

        # Search for "buy"
        response = authenticated_client.get(
            f"/api/todos/search?list_id={test_list.id}&q=buy"
        )
        assert response.status_code == 200

        # Should find 3 todos with "buy" in title
        content = response.content.decode()
        assert "Buy groceries" in content
        assert "Buy new laptop" in content
        assert "Buy birthday gift" in content
        assert "Call mom" not in content
        assert "Send email" not in content

    def test_owner_shares_list_and_recipient_works_it(self, client, db_session):
        """Test Owner and Recipient each log in and see the other's change on one shared list."""
        db_session.add_all([
            User(email="owner@example.com", password="ownerpass"),
            User(email="partner@example.com", password="partnerpass"),
        ])
        db_session.commit()

        # Each logs in through the login route; keep both sessions
        sessions = {}
        credentials = (
            ("owner@example.com", "ownerpass"),
            ("partner@example.com", "partnerpass"),
        )
        for email, password in credentials:
            response = client.post("/auth/login", data={"email": email, "password": password})
            assert response.status_code == 200
            assert "HX-Redirect" in response.headers
            sessions[email] = client.cookies.get("session_id")
            client.cookies.clear()

        # Owner creates and shares the list
        client.cookies.set("session_id", sessions["owner@example.com"])
        response = client.post("/api/lists", data={"name": "Groceries"})
        assert response.status_code == 200
        groceries = db_session.query(TodoList).filter(TodoList.name == "Groceries").one()
        response = client.post(
            f"/api/lists/{groceries.id}/shares", data={"email": "partner@example.com"}
        )
        assert response.status_code == 200
        assert b"partner@example.com" in response.content
        assert db_session.query(ListShare).filter(ListShare.list_id == groceries.id).count() == 1

        # Partner quick-adds Milk
        client.cookies.set("session_id", sessions["partner@example.com"])
        response = client.post("/api/todos", data={"list_id": groceries.id, "title": "Milk"})
        assert response.status_code == 200
        milk = db_session.query(Todo).filter(Todo.title == "Milk").one()

        # Owner sees Milk and completes it
        client.cookies.set("session_id", sessions["owner@example.com"])
        response = client.get(f"/app/lists/{groceries.id}")
        assert response.status_code == 200
        assert b"Milk" in response.content
        response = client.patch(f"/api/todos/{milk.id}/toggle")
        assert response.status_code == 200

        # Partner reopens the list and sees Milk completed
        client.cookies.set("session_id", sessions["partner@example.com"])
        response = client.get(f"/app/lists/{groceries.id}")
        assert response.status_code == 200
        assert b"Shared by owner@example.com" in response.content
        milk_row = re.search(rf'class="todo-item completed[^"]*"\s+id="todo-{milk.id}"', response.text)
        assert milk_row is not None

    def test_recipient_finds_shared_list_in_sidebar(self, client, db_session, test_user, partner):
        """Test the partner lands on a list shared with them and the Owner sees the marker."""
        sessions = {}
        for email, password in (
            ("test@example.com", "testpass123"),
            ("partner@example.com", "partnerpass"),
        ):
            response = client.post("/auth/login", data={"email": email, "password": password})
            assert response.status_code == 200
            sessions[email] = client.cookies.get("session_id")
            client.cookies.clear()

        # Owner creates and shares Groceries
        client.cookies.set("session_id", sessions["test@example.com"])
        client.post("/api/lists", data={"name": "Groceries"})
        groceries = db_session.query(TodoList).filter(TodoList.name == "Groceries").one()
        response = client.post(
            f"/api/lists/{groceries.id}/shares", data={"email": "partner@example.com"}
        )
        assert response.status_code == 200

        # Partner, owning no list, opens /app and lands on Groceries
        client.cookies.set("session_id", sessions["partner@example.com"])
        response = client.get("/app")
        assert response.status_code == 200
        assert response.url.path == f"/app/lists/{groceries.id}"
        section = response.text.split('id="shared-lists"', 1)[1]
        assert "Shared with me" in section
        assert "Groceries" in section
        assert "test@example.com" in section

        # Owner's next page load shows the marker
        client.cookies.set("session_id", sessions["test@example.com"])
        response = client.get(f"/app/lists/{groceries.id}")
        assert "shared-marker" in response.text

    def _share_groceries_and_add_milk(self, client, db_session, recipients):
        """Log the Owner and each Recipient in, share Groceries with them, and have the partner add Milk."""
        users = [("test@example.com", "testpass123"), *recipients]
        sessions = {}
        for email, password in users:
            response = client.post("/auth/login", data={"email": email, "password": password})
            assert response.status_code == 200
            sessions[email] = client.cookies.get("session_id")
            client.cookies.clear()

        client.cookies.set("session_id", sessions["test@example.com"])
        client.post("/api/lists", data={"name": "Groceries"})
        groceries = db_session.query(TodoList).filter(TodoList.name == "Groceries").one()
        for email, _ in recipients:
            response = client.post(f"/api/lists/{groceries.id}/shares", data={"email": email})
            assert response.status_code == 200

        client.cookies.set("session_id", sessions["partner@example.com"])
        response = client.post("/api/todos", data={"list_id": groceries.id, "title": "Milk"})
        assert response.status_code == 200
        return groceries, sessions

    def _owner_marker(self, client, sessions, groceries):
        """Return whether the Owner's next list page shows the marker in the sidebar and the header."""
        client.cookies.set("session_id", sessions["test@example.com"])
        text = client.get(f"/app/lists/{groceries.id}").text
        sidebar = text.split('id="sidebar-lists"', 1)[1].split("</form>", 1)[0]
        header = text.split('class="list-header"', 1)[1].split('class="search-bar"', 1)[0]
        return "shared-marker" in sidebar, "shared-marker" in header

    def _assert_share_ended(self, client, sessions, groceries):
        """Assert Milk stays for the Owner and the former Recipient has lost Groceries."""
        client.cookies.set("session_id", sessions["test@example.com"])
        assert b"Milk" in client.get(f"/app/lists/{groceries.id}").content

        client.cookies.set("session_id", sessions["partner@example.com"])
        text = client.get("/app").text
        section = text.split('id="shared-lists"', 1)[1].split("</aside>", 1)[0]
        assert "Groceries" not in section
        response = client.get(f"/app/lists/{groceries.id}", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["location"] == "/app"
        response = client.post("/api/todos", data={"list_id": groceries.id, "title": "Eggs"})
        assert response.status_code == 404

    def test_share_ends_by_remove_keeps_tasks(self, client, db_session, test_user, partner):
        """Test the Owner removing Recipients keeps Milk, ends access, and clears the marker with the last."""
        db_session.add(User(email="third@example.com", password="thirdpass"))
        db_session.commit()
        third = db_session.query(User).filter(User.email == "third@example.com").one()
        groceries, sessions = self._share_groceries_and_add_milk(
            client, db_session, [("partner@example.com", "partnerpass"), ("third@example.com", "thirdpass")]
        )

        # Owner removes the partner; the third User keeps the marker on
        client.cookies.set("session_id", sessions["test@example.com"])
        response = client.delete(f"/api/lists/{groceries.id}/shares/{partner.id}")
        assert response.status_code == 200
        assert self._owner_marker(client, sessions, groceries) == (True, True)
        self._assert_share_ended(client, sessions, groceries)

        # Owner removes the last Recipient; the marker clears
        client.cookies.set("session_id", sessions["test@example.com"])
        response = client.delete(f"/api/lists/{groceries.id}/shares/{third.id}")
        assert response.status_code == 200
        assert self._owner_marker(client, sessions, groceries) == (False, False)
        assert db_session.query(Todo).filter(Todo.list_id == groceries.id).count() == 1

    def test_share_ends_by_leave_keeps_tasks(self, client, db_session, test_user, partner):
        """Test the partner leaving keeps Milk, ends their access, and clears the Owner's marker."""
        groceries, sessions = self._share_groceries_and_add_milk(
            client, db_session, [("partner@example.com", "partnerpass")]
        )
        assert self._owner_marker(client, sessions, groceries) == (True, True)

        client.cookies.set("session_id", sessions["partner@example.com"])
        response = client.delete(f"/api/lists/{groceries.id}/shares")
        assert response.status_code == 200
        assert response.headers["HX-Redirect"] == "/app"

        self._assert_share_ended(client, sessions, groceries)
        assert self._owner_marker(client, sessions, groceries) == (False, False)

    def test_metric_counts_recipient_completions(
        self, client, test_user, partner, shared_list, db_session
    ):
        """Test the PRD success-metric query splits Owner from Recipient completions."""
        from app.core.deps import create_session

        owner_task, partner_task = (
            Todo(list_id=shared_list.id, title=title, position=i)
            for i, title in enumerate(["Owner task", "Partner task"])
        )
        pre_release = Todo(
            list_id=shared_list.id,
            title="Pre-release task",
            position=2,
            is_completed=True,
            completed_at=datetime(2026, 11, 1, tzinfo=timezone.utc),
        )
        db_session.add_all([owner_task, partner_task, pre_release])
        db_session.commit()

        for user, task in [(test_user, owner_task), (partner, partner_task)]:
            client.cookies.set("session_id", create_session(user.id))
            assert client.patch(f"/api/todos/{task.id}/toggle").status_code == 200

        # PRD Success Metrics, "How observed"
        by_owner = (Todo.completed_by_id == TodoList.user_id).label("by_owner")
        counts = dict(
            db_session.query(by_owner, func.count(Todo.id))
            .join(TodoList, Todo.list_id == TodoList.id)
            .filter(Todo.is_completed.is_(True), Todo.completed_by_id.isnot(None))
            .group_by(by_owner)
            .all()
        )
        assert counts == {True: 1, False: 1}
