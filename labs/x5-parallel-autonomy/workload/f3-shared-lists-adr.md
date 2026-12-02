# ADR-001: Share lists through a per-list access grant table

## Status
Accepted

## Context
The PRD (`docs/specs/let-people-share-their-lists/prd.md`) lets an owner give another registered user view-only access to one list and take it back (Phase 1), then adds an editor role and email invitations (Phase 2) and assignment and notices (Phase 3). Today a list is visible only to `TodoList.user_id`. The fork is how "this user may see that list" is modeled.

Constraints: prototype, a handful of users, one SQLite file, no migrations, new tables only, an existing `todo.db` must keep starting, no external services (`docs/PRODUCT.md`, PRD Compatibility NFR). People who never share keep today's answers (404 for a list, 403 for a todo).

Criteria and weights: PRD phases 1-3 fit 25, enforcement and immediate revoke 25, proportionality fit 20, reversal cost once shares exist 20, implementation size 10.

## Decision
Add a `list_shares` table, one row per (list, recipient): list id, recipient user id, `role`, created time, unique on (list, recipient). A user may read a list they own or hold a share on. Phase 1 writes only `viewer`. Chosen on the two criteria that decided it, PRD phases fit and enforcement and revoke: it is the only option that shows the owner who has access and revokes one person, and it leaves existing tables untouched.

`role` is in the table from the start because adding a column to an existing table later needs a recreated database, which the Compatibility NFR rules out. Pending invitations (Phase 2) get their own table.

## Consequences
Easier: per-recipient revoke is a row delete that takes effect on the next request; Phase 2 roles are a value on the row; assignment and notices can reference the share and user ids.
Harder: every single-list route must consult the share, so one missed route is a leak; shares must be deleted through an ORM cascade on `TodoList` and `User` because SQLite foreign keys are off; Phase 2 invitations for unregistered emails need a second table.

**Reversal**: one-way door – Phase 2 and 3 reference the share table (role, assignee, notices), and with no Alembic, moving to another model means a hand-written backfill script over existing share rows plus a rewrite of the access function and every route that calls it.

## Alternatives Considered
1. **Workspace-level ownership** (3-table model, `workspace_id` on `todo_lists`) – rejected, 1.65 of 5: it cannot share or revoke one list, needs a column on an existing table and a personal workspace per user, and the PRD puts workspaces out of scope.
2. **Invite link** (token table) – rejected, 1.75 of 5: the PRD puts link sharing out of scope, and redeeming a link must still write a recipient row for the owner to see who has access, so the token only sits in front of the share table. A forwarded link admits people the owner did not name.
3. **Floor option – extend what exists** (one nullable recipient column on `todo_lists`) – rejected: it holds one recipient per list against FR2's several, and a column on an existing table breaks "new tables only" and the Compatibility NFR. Its 2.85 is unresearched. The Decision buys several recipients and per-recipient revoke over it, with no change to an existing table.
4. **Separate role table in Phase 2, or a database recreate at Phase 2** (alternatives to the `role` column) – rejected: a second lookup on every check, or lost data against the Compatibility NFR.

## Implementation Notes
- One function returns owner, viewer or none for a single list. Single-list routes use it, keep their current no-access status code (404 for list-scoped routes, 403 for todo-id routes), and answer 403 for a viewer's write.
- Collection queries and the sidebar reorder stay owner-only (FR4). A separate shared-lists query, ordered by share creation time, feeds the "Shared with me" section (FR3).
- Delete shares with `cascade="all, delete-orphan"` on the `TodoList` and `User` relationships.
- Test every list and todo write route as a viewer (the PRD's "0 viewer writes" metric).
- Sequence: access function and share table first, routes second, UI last.

## Project Compliance
Aligned with `docs/PRODUCT.md` Proportionality (new table only, no migration, no service) and `docs/ARCHITECTURE.md` (ownership per route through the parent list; cascades through the ORM). Settles the PRD's open question on the sharing model.

## References
- `docs/specs/let-people-share-their-lists/prd.md`
- `docs/research/sharing-access-model/recommendation.md`, `research.md`, `tradeoff-matrix.md`
