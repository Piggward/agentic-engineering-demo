# Record who completed a task

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S04

## Feature Overview and Goal

**Intent**: The success metric of list sharing is the share of completions made by a User other than the list's Owner, and it cannot be observed until a completion records who made it.

**Expected Outcomes**:

- [OC01] Every completion stores the User who made it, and un-completing a Task clears it with the completion time.
- [OC02] An existing `todo.db` gains the completer at startup with every row kept, and Tasks completed before the release keep an empty completer.
- [OC03] The PRD's success-metric query separates completions by the Owner from completions by Recipients and leaves out completions with no recorded completer.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr6-record-who-completed-a-task` – the three completer rules and "nothing in the UI shows it".
- `docs/specs/let-people-share-their-lists/prd.md#success-metrics` – the metric query scenario S05 runs ("How observed").
- `docs/adrs/ADR-003-guarded-column-add.md#decision` – the guarded `ALTER TABLE` in `init_db`; its Implementation Notes name the upgrade test.


## Acceptance Scenarios

- **S01 [OC01] The Owner's completion records the Owner**
  - **Given** Owner `test@example.com` has the Incomplete Task "Test Todo" in "Test List"
  - **When** the Owner completes "Test Todo", then un-completes it
  - **Then** after completing, its completer is the Owner and its completion time is set; after un-completing, both are empty

- **S02 [OC01] A Recipient's completion records the Recipient**
  - **Given** "Test List" with the Incomplete Task "Test Todo" is shared with `partner@example.com`
  - **When** the partner completes "Test Todo"
  - **Then** its completer is the partner, not the Owner, and the response is the one the Owner gets for the same toggle

- **S03 [OC01] Un-completing clears another User's completion**
  - **Given** the partner completed "Test Todo" on the shared "Test List"
  - **When** the Owner un-completes it, then completes it again
  - **Then** after un-completing, completer and completion time are both empty; after completing again, the completer is the Owner

- **S04 [OC02] Startup upgrades an existing database without losing rows**
  - **Given** a database file whose `todos` table predates the completer, holding one User, one Todo List, one Incomplete Task and one Task completed before the release
  - **When** the app's startup schema step (`init_db`) runs against it, and then runs a second time
  - **Then** after the first run `todos` has the completer column, both Tasks keep their titles and completion state, and the pre-release completed Task's completer is empty; the second run changes neither the columns nor the rows and raises nothing

- **S05 [OC03] The metric query counts Recipient completions**
  - **Given** a shared list where the Owner completed one Task through the app, the partner completed another through the app, and a third Task is completed with an empty completer, as a pre-release completion is
  - **When** the PRD's success-metric query runs: completed Tasks joined to their Todo List, completer set, grouped by whether the completer equals the list's Owner
  - **Then** it reports one completion by the Owner and one by another User, and the Task with no completer is in neither group


## Structural Criteria

- **SC01** No template or script renders the completer: FR6 keeps it out of the UI in this release.


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – the completer column on `Todo`, and the guarded add in `init_db`.
- `src/app/routes/todos.py` – `toggle_todo` sets and clears the completer.
- `tests/test_todos.py`, new `tests/test_database.py`, `tests/test_integration.py`.

### What We're NOT Doing
- Showing the completer anywhere in the UI – FR6 defers it past this release.
- A route, script or admin page that runs the metric query – the PRD only says how it is observed; scenario S05's test is its one home.
  ASSUMPTION: the metric query ships only in TI03's test, run by hand against `todo.db` when the metric is read – a request to read the metric in the app or from a script would add that surface and move the query there.
- A `Todo` relationship to the completing `User` – nothing reads it in this release.
- Clearing a completer when its User is deleted – no route deletes a User, and SQLite foreign keys are not enforced (ADR-001 Consequences).
- Backfilling completers for Tasks completed before the release – FR6 keeps them empty.
- Alembic or any migration tool – ADR-003 rejects it.


## Architecture Decision

**Approach**: a nullable `Todo.completed_by_id` (`String(36)`, `ForeignKey("users.id")`), set by `toggle_todo` to the session User on completion and cleared with `completed_at` on un-completion; `init_db` adds it to existing databases with ADR-003's guard after `create_all`. See ADR: `docs/adrs/ADR-003-guarded-column-add.md`.
**Why this over the floor**: the floor, inferring the completer from the list's Owner or its shares, cannot tell Owner from Recipient on a list with Recipients and loses completions once a share ends (PRD Success Metrics: "Needs no share history"); the migration floor is settled by ADR-003.
ASSUMPTION: the column is named `completed_by_id`, after the `user_id` / `list_id` foreign-key naming – a different name settled by a reviewer or by the metric's consumer changes the model, the guard's column check and scenario S05's query together.


## Constraints & Gotchas

- **Constraint**: `init_db` binds the module-level `engine` on `./todo.db`, and the `client` fixture's `TestClient(app)` runs the lifespan (`init_db`, `seed_demo_data`) against that real file in every client test – Workaround: the upgrade test in TI02 points `init_db` at a `tmp_path` database (for example by monkeypatching `app.database.engine`) and never builds the pre-release shape in `./todo.db`; a broken guard fails the whole suite at startup, so run the full tier after TI02.
- **Constraint**: story S01 replaces `_verify_list_access` in `toggle_todo` with `get_accessible_list` and adds the `partner` and `shared_list` fixtures to `tests/conftest.py` – Workaround: build on both; do not reintroduce the old helper or redefine the fixtures.


## Implementation Plan

### Implementation Tasks

- **TI01** `Todo.completed_by_id` exists, and `toggle_todo` stores the session User in it on completion and clears it with `completed_at` on un-completion
  - Follows `src/app/routes/todos.py#toggle_todo`'s existing `completed_at` line; uses story S01's `shared_list` and `partner` fixtures, acting as the partner by swapping the `session_id` cookie as `tests/test_todos.py#TestTodoAccess` does.
  - **Verify**: `cmd: uv run pytest tests/test_todos.py::TestTodoCompleter -q` – one test per scenario S01–S03, each driving `PATCH /api/todos/{id}/toggle` and asserting status 200 and, after `db_session.refresh`, `completed_by_id` and `completed_at` after every toggle; scenario S02's test also asserts the partner's response carries the Task row as the Owner's does
  - **SATISFIES**: S01, S02, S03

- **TI02** `init_db` adds the completer column to a `todos` table that lacks it and does nothing when it exists
  - Depends on TI01.
  - **Verify**: `cmd: uv run pytest tests/test_database.py::TestInitDb -q && uv run pytest -q` – against a `tmp_path` SQLite file built with the pre-release `todos` shape and the rows of scenario S04, the first `init_db` adds `completed_by_id` (seen through `inspect(...).get_columns("todos")`) with both Tasks intact and the pre-release completer empty; a second `init_db` leaves columns and rows unchanged; the full tier passes with the guard running at startup
  - **SATISFIES**: S04

- **TI03** The PRD's success-metric query over completions made through the toggle route separates Owner from Recipient and leaves out an empty completer
  - Depends on TI01.
  - **Verify**: `cmd: uv run pytest tests/test_integration.py::TestUserJourneys::test_metric_counts_recipient_completions -q` – Owner and partner each complete a Task through `PATCH /api/todos/{id}/toggle`, a third Task is stored completed with no completer, and the query written in the test from the PRD's "How observed" cell returns one Owner completion and one non-Owner completion
  - **SATISFIES**: S05

- **TI04** No template or static script references the completer
  - **Verify**: `cmd: test -z "$(git grep -n -e completed_by -- src/app/templates src/app/static)"` – no match
  - **SATISFIES**: SC01


## Implementation Observations

- Tests were written test-first by the story run itself, following the `Tests` conventions in `CLAUDE.md`, not through a separate `andthen:testing` skill run; each was red before its code (TI01: 3 failed, TI02: 1 failed).
- Falsifiability: removing the `completed_by_id` line from `toggle_todo` fails 4 tests (TestTodoCompleter and the metric test).
- `docs/requirements-discovered.md` RULE-D15 now names the completer (review finding 3, applied as a doc-only tidy).
- Reviewed: fresh reviewer, `andthen:review --quick --fix` over the S04 paths against this FIS; no correctness defects, all four attestation claims held. Fixed 2 LOW findings (over-long test signature/docstring in `tests/test_todos.py`, `== True` → `.is_(True)` in the metric query). Noted 1 (RULE-D15 stale), since fixed. Nothing open.
