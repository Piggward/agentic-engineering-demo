# ADR-001: Shared-list access model – share table checked by one access function

## Status
Accepted

## Context
Lists are private: every list and todo route filters on `TodoList.user_id == session user`, and todos are authorised through their parent list (`_verify_list_access`, `src/app/routes/todos.py`). The shared-lists PRD (`docs/specs/let-people-share-their-lists/prd.md`) commits Phase 1: an owner shares one list read-only with other registered users, recipients see it in a "Shared with me" section, the server refuses every recipient change, and the owner revokes access, effective on the next request. Phases 2–4 (invitations, roles, notifications) are the direction but uncommitted.

Constraints: prototype, a handful of users, one SQLite file, single process, no external services (`docs/PRODUCT.md` § Proportionality); HTML-only responses; `create_all` without migrations; `PRAGMA foreign_keys` off, so cascades are ORM-only.

The decision was contested and compared on weighted criteria (confirmed before research): Enforcement safety 35, Phase 1 fit 20, Proportionality fit 20, Testability 10, Consistency with existing patterns 10, Growth path to Phases 2–3 5 (cut from 15 as YAGNI for uncommitted phases).

## Decision
Sharing is a `list_shares` table – one row per (list, recipient), unique on the pair, indexed on (user_id, list_id) – beside the existing `TodoList.user_id` owner column, and every request on a single list goes through one access function that names the level it needs (owner or viewer, no default) and returns the list with the access held.

Decisive criteria: Enforcement safety – one place decides owner / viewer / no access instead of about nine copied three-way branches – and, against the same design with a role column, Proportionality fit: a role with one value is speculative in Phase 1. Testability and Consistency broke ties. Weighted: 85 of 100, against 82, 68 and 53 for the alternatives below.

Scope of the function: single-list access only. Listing queries (the owner's sidebar, `GET /api/lists`) stay owner-only, and "Shared with me" is its own query. A refusal is a value or a custom exception that an HTML handler renders, never a bare `HTTPException`; status codes per ADR-002.

## Consequences
- Easier: FR3 is enforced in one function that can be unit-tested alone; routes pass the returned access level to templates to render read-only; revoke is effective on the next request because access is read from the database per request.
- Harder: every list, todo and page route on a single list is rewired once; `_verify_list_access` is replaced. A new route that writes its own query bypasses the function – the route × {owner, viewer, stranger} test matrix is the guard.
- Shares leave with their list and with a deleted user only through ORM `delete-orphan` cascades on both `TodoList` and `User`; a bulk or raw delete would orphan them, because foreign keys are off.
- A new table needs no database recreate: `create_all` adds it to an existing `todo.db`. The PRD's line that the share data requires recreating `todo.db` is stricter than needed.
- Second-opinion objections the decision was kept over:
  - How `POST /api/lists/reorder` treats a shared list id (skip as today, or refuse) is left to `plan`: shared lists never appear in the owner's sortable sidebar, so only a crafted request carries one, and the data stays unchanged either way.
  - A recipient's sidebar renders the owner's list name and colour, which today reach an inline `onclick` and a `style` attribute unvalidated (GAP-D03, GAP-D04 in `docs/requirements-discovered.md`). This is template escaping, outside the access model; it is left to `plan` as a named risk.

**Reversal**: one-way door – the table shape alone is cheap to change behind the function, but reversing the route seam and the refusal contract means rewiring every single-list route again and rewriting the route × role tests.

## Alternatives Considered
1. **Share table with a role column + the same function** (82) – rejected: a role with one value in Phase 1 is speculative; the editor role is one column away when Phase 3 is committed. Reconsider if Phase 3 is scheduled while real pilot data exists.
2. **Membership table holding the owner too** (53) – rejected: either two sources of truth for ownership or a rewrite of all list queries, the seed, fixtures and the user-delete cascade; SQLite cannot enforce exactly one owner.
3. **Workspace ownership** – rejected, not scored: exceeds stage prototype and the `docs/PRODUCT.md` Non-Goal "Team or project management features".
4. **Invite link per list** – rejected, not scored: `docs/PRODUCT.md` Non-Goal "Link or public sharing"; PRD Out of Scope.
5. **Floor option – extend what exists: the share table with each route's inline filter edited in place** (68) – rejected: the Decision buys one checked place instead of about nine copied owner / recipient / none branches, and avoids the trap that widening the shared `_verify_list_access` opens all five todo writes to recipients.

## Implementation Notes
- Add `ListShare` (list_id, user_id, created_at) with a unique (list_id, user_id) constraint and an index on (user_id, list_id); relationships with `cascade="all, delete-orphan"` from `TodoList` and `User`.
- Add the access function: arguments db, list_id, user_id, required level (owner | viewer, no default); returns the list and the level held; refusal per ADR-002 through a custom exception with an HTML handler that branches like the existing 401 handler (`src/app/main.py`), page routes redirecting to `/app`.
- Replace `_verify_list_access` and the single-list filters in `src/app/routes/todo_lists.py`, `todos.py` and `pages.py`; leave the listing queries owner-only; add the "Shared with me" query.
- Tests: a route × {owner, viewer, stranger} matrix over every list and todo route; `tests/test_todos.py:222` and `:243` change from 403 to 404 (ADR-002).
- Detection of shared list existence: use `TodoList.shares.any(...)`, not an outer join with OR (duplicate counts).

## Project Compliance
- HTML over the wire (`CLAUDE.md` Do Not / Never): refusals render HTML or HTMX headers, never JSON.
- `docs/ARCHITECTURE.md` Key Constraints: keeps per-route ownership on `TodoList.user_id` for the owner, ORM cascades, `create_all` without migrations; replaces "todos are authorized through their parent list (`_verify_list_access`)" with the access function.
- `docs/PRODUCT.md` § Proportionality: one table, no new process or service.

## References
- PRD: `docs/specs/let-people-share-their-lists/prd.md`
- Trade-off analysis: `docs/research/shared-list-access-model/recommendation.md`, `tradeoff-matrix.md`, `research.md`, `design-tree.md`
- ADR-002 – recipient refusal status codes
