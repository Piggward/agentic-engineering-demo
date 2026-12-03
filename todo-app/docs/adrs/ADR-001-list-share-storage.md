# ADR-001: Store shares in a `list_shares` table

## Status
Accepted (2026-12-02)

## Context
List sharing (`docs/specs/let-people-share-their-lists/prd.md`) links one Todo List to one Recipient User, at most one share per (list, User), deleted with its list or when removed or left, with no history (PRD Data Requirements). The schema is built by `create_all` with no migration tool (`src/app/database.py` `init_db`), and existing `todo.db` files must keep their data, so a table shape is costly to change after the first release.

## Decision
A new ORM class `ListShare` in `src/app/database.py`, table `list_shares`:
- `id` String(36) primary key, `default=generate_uuid`, like every other table.
- `list_id` FK `todo_lists.id`, `user_id` FK `users.id` (the Recipient), `created_at` with `utc_now`.
- `UniqueConstraint("list_id", "user_id")` and an index on `user_id` for the "Shared with me" sidebar query.
- `TodoList.shares` and `User.shares` relationships with `cascade="all, delete-orphan"`, so deleting a list or a User removes its shares.

## Consequences
- `create_all` creates the table on existing databases at startup; no migration step.
- The unique constraint and index must be right in the first release: `create_all` never alters an existing table, and SQLite cannot add a unique constraint to one afterwards.
- A duplicate insert raises `IntegrityError`, which the global `SQLAlchemyError` handler (`src/app/main.py`) turns into a 500. The share route checks for an existing share first to return "Already shared with this user".
- The schema does not stop an Owner sharing with themself; FR1's check against `list_obj.user_id` does, with a test.
- SQLite foreign keys are not enforced, so `ondelete="CASCADE"` protects nothing. Shares are removed only through `db.delete(...)` or the relationship cascades, never `db.query(...).delete()`.
- `User.shares` is unexercised today (no route deletes a User) and costs one line.

A second opinion checked this against the PRD, the code and a throwaway SQLAlchemy script (two `delete-orphan` parents, FK-id construction, duplicate insert, `create_all` on an existing DB) and raised no objection; the four traps above come from it.

**Reversal**: one-way door – reshaping the table means hand-written SQL against every existing `todo.db`.

## Alternatives Considered
1. **Composite primary key `(list_id, user_id)`, no `id`** – rejected: uniqueness for free, but breaks the UUID-key convention every other table follows, for one saved column.
2. **Bare `secondary` association Table, no model class** – rejected: no `created_at`, and remove/leave go through relationship collections instead of a row the routes can query and delete.
3. **Floor option – extend `todo_lists`** (e.g. a column of Recipient ids) – rejected: a list has many Recipients; the table gives uniqueness and the sidebar index the column cannot.

## Implementation Notes
- Sidebar NFR (PRD: one query for own lists plus one for shared lists): one query on `list_shares` joined to `todo_lists` and `users` for the Owner email; lazy `share.todo_list.user.email` per entry would add a query per list.

## Project Compliance
Follows the conventions in `CLAUDE.md`: plural snake_case table name, UUID string key, `utc_now`, ORM cascades as in `decisions-discovered.md` ("Cascades in the ORM, not the database"), legacy `db.query` API.

## References
- `docs/specs/let-people-share-their-lists/prd.md` (Data Requirements, FR1, FR5, NFR Performance)
- ADR-002, ADR-003
