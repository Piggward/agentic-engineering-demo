# ADR-002: One shared helper decides list access

## Status
Accepted (2026-12-02)

## Context
Recipients get every task action on a shared list, while renaming, recoloring, deleting and sharing stay with the Owner (PRD FR2, FR3). Today 11 inline `TodoList.user_id == user_id` filters in `routes/pages.py`, `routes/todo_lists.py` and `routes/todos.py`, plus the module-private `_verify_list_access` in `routes/todos.py`, do the check. The PRD's security NFR requires zero routes that serve or change a list for a User who is neither Owner nor Recipient; a check missed at one site leaks a list.

## Decision
`get_accessible_list(db, list_id, user_id) -> TodoList | None` in `src/app/core/deps.py` returns the list when the User is its Owner or a Recipient, else `None`. Every lookup of a list by id goes through it, and it replaces `_verify_list_access`. Owner-only routes (update, delete, share, remove Recipient) then check `list_obj.user_id == user_id` and answer 403 to a Recipient. A stranger gets today's response: 404 from list routes, 403 from todo routes, redirect from the page route.

Queries that list a User's own lists (sidebar, `/app` auto-select, reorder) keep filtering on `TodoList.user_id`; shared lists come from their own query (ADR-001).

## Consequences
- The Owner-or-Recipient rule lives in one function, testable on its own; new routes call it instead of writing a filter.
- Every by-id lookup site changes in one story, so that story touches all three route modules.

**Reversal**: two-way door – an internal function; inlining it again is a refactor under the existing tests.

## Alternatives Considered
1. **Extend each inline filter with an or-exists-share clause** – rejected: the rule stays spread over 11+ sites and the next route can forget it.
2. **FastAPI dependencies that load the list and raise on denial** – rejected: todo routes reach the list through the todo, and denial responses differ per route (status on the error partial vs bare `Response`), so this needs new exception handling.
3. **Floor option – extend `_verify_list_access`** – rejected as is: it is private to `routes/todos.py` and pages and list routes need it too; the Decision is this option moved to a shared module.

## Implementation Notes
- Tests per route for stranger (unchanged status) and Recipient (allowed task action, 403 on management), per the PRD security NFRs.

## Project Compliance
`core/deps.py` already holds the session and auth dependencies (`CLAUDE.md` Conventions). Uses the legacy `db.query` API.

## References
- `docs/specs/let-people-share-their-lists/prd.md` (FR2, FR3, NFR Security)
- ADR-001
