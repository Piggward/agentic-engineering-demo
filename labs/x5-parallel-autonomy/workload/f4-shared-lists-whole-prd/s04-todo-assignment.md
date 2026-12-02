# Todo assignment

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S04

## Feature Overview and Goal

**Intent**: People who keep a list together stop asking "who does this one?" in a side message: an owner or editor names one person with access to the list on a todo, everyone with access sees the name, and it goes away when that person's access does.

**Expected Outcomes** (the mechanics are the scenarios'):

- [OC01] An owner or editor assigns a todo to one person with access to its list, and everyone with access sees the assignee on the todo.
- [OC02] Only an owner or editor assigns, and only a person with access can be assigned.
- [OC03] Revoking a share clears that person's assignments in the list, and a list that was never shared looks as it does today.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr7-todo-assignment` – the three acceptance criteria, owner or editor assigns, one assignee per todo
- `docs/specs/let-people-share-their-lists/prd.md#fr2-see-and-revoke-a-lists-shares` – the revoke the clearing rides on
- `docs/specs/let-people-share-their-lists/prd.md#fr5-editor-role` – what an editor may do; assignment is the one todo-level action story S02 left out
- `docs/specs/let-people-share-their-lists/prd.md#data-requirements` – the assignee is added as a new table; no change to existing tables
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – access decided on the server, non-sharers' answers unchanged, existing `todo.db` keeps starting
- `docs/specs/let-people-share-their-lists/s01-view-only-sharing.md` – the access function, revoke route, read-only templates and route-table test this story extends; its scenario numbers are cited as "story S01's S<NN>"
- `docs/specs/let-people-share-their-lists/s02-editor-role.md` – the editor role, the role rules beside the access function and the role passed to every render site; cited as "story S02's S<NN>"
- `docs/adrs/ADR-001-per-list-access-grant.md#implementation-notes` – one access function; status codes stay per route kind; cascades through the ORM
- `docs/UBIQUITOUS_LANGUAGE.md#sharing` – owner, recipient, share, role, viewer, revoke; no synonyms in code, UI or tests
- `docs/PRODUCT.md#product-principles` – personal before collaborative: a user who never shares sees no new control
- `docs/ARCHITECTURE.md#key-constraints` – no migrations, SQLite foreign keys off, HTML over the wire


## Acceptance Scenarios

Names: owner `owner@example.com`; `bob@example.com` is an editor, `carol@example.com` a viewer; `dave@example.com` is registered with no share; `nobody@example.com` has no account. "Groceries" is the owner's list and holds the todos "Milk", "Eggs" and "Bread" unless a scenario says otherwise.

- **S01 [OC01] The owner assigns a todo**
  - **Given** "Groceries" is shared with bob
  - **When** the owner assigns "Milk" to `bob@example.com`
  - **Then** "Milk" shows bob as its assignee and "Eggs" shows none

- **S02 [OC01] An editor assigns a todo**
  - **Given** "Groceries" is shared with bob as an editor
  - **When** bob assigns "Eggs" to `owner@example.com`
  - **Then** "Eggs" shows the owner as its assignee

- **S03 [OC01] A viewer can be the assignee**
  - **Given** "Groceries" is shared with carol as a viewer
  - **When** the owner assigns "Bread" to `carol@example.com`
  - **Then** "Bread" shows carol as its assignee, because a person with access is a person with access whatever the role

- **S04 [OC01] Assigning again replaces the assignee**
  - **Given** "Milk" is assigned to bob and "Groceries" is also shared with carol
  - **When** the owner assigns "Milk" to `carol@example.com`
  - **Then** "Milk" shows carol and no longer bob, and holds one assignee

- **S05 [OC01] Everyone with access sees the assignee**
  - **Given** "Milk" is assigned to bob, and "Groceries" is shared with bob and carol
  - **When** carol opens "Groceries", and bob opens it
  - **Then** both see "Milk" with bob's email as its assignee

- **S06 [OC01] Editing or completing a todo keeps its assignee**
  - **Given** "Milk" is assigned to carol and bob is an editor
  - **When** bob updates "Milk" (title, note, due date, priority) and then toggles it complete
  - **Then** the todo fragment each request returns shows carol as the assignee, and the assignment is still carol's

- **S07 [OC02] A person without access cannot be assigned**
  - **Given** "Milk" is assigned to bob, and dave has no share on "Groceries"
  - **When** the owner assigns "Milk" to `dave@example.com`, then to `nobody@example.com`, then to an empty assignee
  - **Then** each time the owner sees "That person does not have access to this list." and "Milk" is still assigned to bob

- **S08 [OC02] A viewer or a stranger cannot assign, and a missing todo is missing**
  - **Given** "Groceries" is shared with carol as a viewer, and dave has no share
  - **When** carol assigns "Milk" to herself, dave assigns it to himself, and the owner assigns a todo id that does not exist
  - **Then** carol and dave get 403 and no assignment is created, and the owner gets 404 (the answers for a todo write by a viewer, by no access, and for a missing todo)

- **S09 [OC02] Assign controls follow the role**
  - **Given** "Groceries" is shared with bob as an editor and with carol as a viewer, with "Milk" assigned to bob
  - **When** the owner, bob and carol each view it
  - **Then** the owner's and bob's pages offer an assign control on each todo that lists the owner, bob and carol by email, and carol's page offers none but shows bob as the assignee of "Milk"

- **S10 [OC03] Revoking a share clears that person's assignments in the list**
  - **Given** the owner's "Groceries" and "Errands" are both shared with bob; "Milk" and "Eggs" in "Groceries" are assigned to bob, "Bread" is assigned to carol (also a recipient), and "Soap" in "Errands" is assigned to bob
  - **When** the owner revokes bob's share of "Groceries"
  - **Then** "Milk" and "Eggs" show no assignee, "Bread" is still carol's and "Soap" is still bob's

- **S11 [OC03] A list that was never shared looks as it does today**
  - **Given** the owner has a list "Private" with todos that has never been shared
  - **When** the owner views it
  - **Then** its todos carry no assign control and no assignee, as before this story


## Structural Criteria

- **SC01** Persistence adds only the `todo_assignments` table (one row per assigned todo, the assignee user, created time); no existing table or column changes, a database holding only the earlier tables gains it through `create_all` with its rows intact, and an assignment is deleted with its todo, with its list's todos and with its assignee's user row through ORM cascades, since SQLite foreign keys are off.
- **SC02** The assign route decides access through story S01's one access function, with its rule (owner or editor) registered beside the story S02 role rules, and no route compares `TodoList.user_id` or a role string itself (story S01's SC02 and story S02's SC02 hold after this diff).
- **SC03** The route-table completeness checks of story S01's SC05 and story S02's SC01 include the assign route as owner, editor, viewer and no access, and those two entries are this story's only edits to existing tests: `tests/test_todos.py` and `tests/test_todo_lists.py` stay unedited.
- **SC04** `docs/ARCHITECTURE.md` and `docs/UBIQUITOUS_LANGUAGE.md` name the new table, the assign route, the clearing on revoke and the term Assignee.


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – `TodoAssignment` model and cascades from `Todo` and `User`
- `src/app/core/` – the assign rule beside the role rules
- `src/app/routes/todos.py` – the assign route
- `src/app/routes/shares.py` – revoke also clears the revoked person's assignments in that list
- `src/app/templates/partials/todo_item.html` – assignee display and assign control
- `tests/test_assignments.py` (new); the route-table entries in story S01's and story S02's tests
- `docs/ARCHITECTURE.md`, `docs/UBIQUITOUS_LANGUAGE.md`

### What We're NOT Doing
- A column on `todos` – `create_all` does not alter an existing table and the Compatibility NFR forbids a recreated database (Architecture Decision).
- Removing an assignee without replacing or revoking – FR7 gives assign, replace and clear-on-revoke only (decision in Constraints).
- Assigning at quick-add, or from the edit-todo dialog's save – quick-add stays one field and the todo update route keeps its fields (Constraints).
- Notices of assignment – story S05 hooks the assign event.
- An "assigned to me" view, filter or sidebar badge – not in FR7.
- More than one assignee per todo – FR7 says one.
- A new render-budget measurement – story S01's SC04 owns it; the display adds one assignment lookup per todo shown, not per list.


## Architecture Decision

**Approach**: a `todo_assignments` table keyed one row per todo, holding the assignee user, plus an assign route that takes the assignee's email and an owner-or-editor rule beside story S02's role rules. The assignee must be the owner or hold a share on the todo's list, and revoke deletes the revoked person's rows for that list's todos.
**Why this over the floor**: the floor, extending what exists, is a nullable `assignee_id` column on `todos`; the PRD's Data Requirements say new tables only and its Compatibility NFR keeps an existing `todo.db` starting, and `create_all` adds no column to an existing table. The assignee is a user id, not a share id, so the owner, who holds no share, can be assigned.


## Constraints & Gotchas

- **Assignment is its own route; the todo update route does not take an assignee.** If it did, a save that omits the field would clear the assignment, and the existing update tests post no such field (scenario S06).
- **Display and control live in `todo_item.html`**, which the create, get, update, toggle, search and page render sites all include, so an editor's own write returns a fragment that still carries both (the fragment replaces the todo in place, scenario S06). Derive the assignee and the people list from the todo (`todo.todo_list`, its owner and shares) rather than a new context variable at each site; the role the control depends on is the one story S02's TI05 already passes.
- **The control needs the people with access per list** – the owner and every recipient by email – and is offered only on a list that has at least one share, to the owner and editors (scenarios S09 and S11). The edit dialogs live in `app.html`, which sidebar clicks do not re-render, so a dialog-based control needs the todo's list and options supplied each time it opens.
- **Access is decided before the assignee is read**, so a user without access never learns whether an email has an account, and an owner or editor gets one message for "no share", "no account" and "empty" (scenario S07).
- **Status codes follow route kind** (story S01's Constraints): a todo-id route answers 403 for no access and for a viewer, 404 for a missing todo; a refused assignee is a 200 `partials/error.html` fragment like other validation errors.
- **Revoke clears in the same commit as the share delete.** Story S01's revoke route owns the delete; a share already gone (story S01's S09) changes nothing and clears nothing.
- **The two route-table tests fail on a new write route by design**; adding this route's row is the intended edit (SC03), and no other write route changes.
- **Decision**: the route is `PUT /api/todos/{todo_id}/assignee` with the form field `assignee` holding the person's email, and the refusal message is "That person does not have access to this list." – the PRD names no route, field or message; changing any touches only the route, the control and their tests.
- **Decision**: the owner and viewers are valid assignees (FR7 says "a person with access") – restrict to editors only if the PRD says so; it would change only the access check.
- **Decision**: no way to unassign short of replacing the assignee or revoking – FR7 lists none; adding a clear action later is a second route value, not a schema change.
- **Decision**: the assign control is offered only on lists with at least one share, so a user who never shares sees no new control (scenario S11, `docs/PRODUCT.md` principle "personal before collaborative") – dropping the condition changes only the template.


## Implementation Plan

### Implementation Tasks

- **TI01** `TodoAssignment` exists in `src/app/database.py` with one row per todo, its assignee user and created time, and rows die with their todo, their list and their assignee
  - Relationships on `Todo` and `User` carry the cascades, as `ListShare` does (story S01's TI01).
  - **Verify**: `tests/test_assignments.py#TestAssignmentModel` – the unique todo, each cascade through `db_session.delete(...)` (todo, list, assignee user), and a database holding only the earlier tables with rows gains `todo_assignments` through `create_all` with those rows unchanged
  - **SATISFIES**: SC01

- **TI02** The assign route lets an owner or editor assign a todo to the owner or a recipient of its list, replaces an existing assignee, and refuses anyone else's assignee
  - New route in `src/app/routes/todos.py`; the owner-or-editor rule registered beside story S02's role rules (TI01 of story S02); the todo's list resolved through the access function, as the other todo-id routes do.
  - **Verify**: `tests/test_assignments.py#TestAssignRoute` – scenarios S01 to S04, S07 and S08 over the real route, asserting status, message text and the assignment rows read back, including that the refused calls leave the earlier assignee
  - **SATISFIES**: S01, S02, S03, S04, S07, S08, SC02

- **TI03** Revoking a share also deletes that person's assignments on todos of that list and no others
  - Extends the revoke route of `src/app/routes/shares.py` (story S01's TI03).
  - **Verify**: `tests/test_assignments.py#TestRevokeClears` – scenario S10 with two lists, two recipients and the rows read back after the revoke
  - **SATISFIES**: S10

- **TI04** Every todo fragment shows its assignee, and owners and editors of a shared list get an assign control listing the owner and the recipients
  - In `src/app/templates/partials/todo_item.html`, reading from the todo (Constraints); no control for viewers or on a list with no share.
  - **Verify**: `tests/test_assignments.py#TestAssigneeDisplay` – scenarios S05, S06 (the update and toggle responses), S09 and S11 asserting rendered HTML for the owner, editor and viewer pages and fragments
  - **SATISFIES**: S05, S06, S09, S11

- **TI05** The route-table completeness tests of stories S01 and S02 list the assign route as owner, editor, viewer and no access with the expected status
  - Add one row to each table in `tests/test_sharing_enforcement.py` and `tests/test_editor_role.py` and edit nothing else in them.
  - **Verify**: `cmd: uv run pytest tests/test_todos.py tests/test_todo_lists.py tests/test_sharing_enforcement.py tests/test_editor_role.py && test -z "$(git diff --name-only HEAD -- tests/test_todos.py tests/test_todo_lists.py)"` – both completeness tests pass with the new route and the two pre-sharing test files are not in the diff
  - **SATISFIES**: SC03

- **TI06** No route decides access itself
  - **Verify**: `cmd: test -z "$(git grep -nE 'def _verify_list_access|TodoList\.id == list_id, TodoList\.user_id' -- src/app/routes)"` – exits 0 (story S01's TI08 pattern; owner-only collection queries stay)
  - **SATISFIES**: SC02

- **TI07** `docs/ARCHITECTURE.md` states `todo_assignments`, the assign route and the clearing on revoke, and `docs/UBIQUITOUS_LANGUAGE.md` gains an Assignee row in its own Sharing table
  - **Verify**: `cmd: git grep -n "todo_assignments" -- docs/ARCHITECTURE.md && git grep -n "^| Assignee |" -- docs/UBIQUITOUS_LANGUAGE.md` – both match
  - **SATISFIES**: SC04


## Final Validation Checklist

- Run the app (`./run.sh`) and, in a browser as owner and as a second registered user who is an editor, assign a todo, reassign it, complete it, then revoke the editor's share and see the assignment disappear; HTMX swaps, the dialog and `app.js` are unchecked by the suite, which has no browser tests (`docs/ARCHITECTURE.md#testing`).
