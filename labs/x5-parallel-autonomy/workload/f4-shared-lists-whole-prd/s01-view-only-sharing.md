# View-only sharing

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: A planner who shares a list with one other person stops forwarding screenshots: the owner gives a registered user read access in one dialog and takes it back in one click, and the server guarantees the recipient can change nothing.

**Expected Outcomes** (the mechanics are the scenarios'):

- [OC01] An owner shares a list with a registered user by email, sees who has access, and revokes one person.
- [OC02] A recipient finds the lists shared with them, opens one, and sees the owner's current todos.
- [OC03] A recipient's every write is refused by the server, and people who never share see exactly what they see today.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-with-a-registered-user` – messages, status codes and the "only the owner shares" rule the scenarios cite
- `docs/specs/let-people-share-their-lists/prd.md#fr2-see-and-revoke-a-lists-shares` – shares view, revoke, vanished share
- `docs/specs/let-people-share-their-lists/prd.md#fr3-shared-with-me-lists` – sidebar section, ordering, empty state
- `docs/specs/let-people-share-their-lists/prd.md#fr4-view-only-enforcement` – refusals and hidden controls
- `docs/specs/let-people-share-their-lists/prd.md#data-requirements` – new table only, one share per (list, recipient), cascades
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – route-level access, unchanged answers, 500 ms, existing `todo.db` keeps working
- `docs/adrs/ADR-001-per-list-access-grant.md#implementation-notes` – the access function, owner-only collection queries, ORM cascades
- `docs/UBIQUITOUS_LANGUAGE.md#sharing` – owner, recipient, share, viewer, revoke, Shared with me; no synonyms in code, UI or tests
- `docs/ARCHITECTURE.md#key-constraints` – no migrations, FKs not enforced by SQLite, HTML over the wire


## Acceptance Scenarios

Names: owner `owner@example.com`, recipient `bob@example.com`, a third user `carol@example.com`.

- **S01 [OC01] Owner shares a list with a registered user**
  - **Given** owner owns "Groceries" and bob is registered
  - **When** the owner submits only `bob@example.com` in the sharing dialog
  - **Then** a view-only share of "Groceries" for bob exists and bob appears in the list's shares

- **S02 [OC01] Unknown email creates nothing**
  - **Given** no user is registered as `nobody@example.com`
  - **When** the owner shares "Groceries" with that email
  - **Then** no share is created and the owner sees "No account with that email. Invitations are not available yet."

- **S03 [OC01] Sharing with yourself creates nothing**
  - **Given** owner owns "Groceries"
  - **When** the owner shares it with `owner@example.com`
  - **Then** no share is created and the owner sees "You already own this list."

- **S04 [OC01] Sharing twice creates one share**
  - **Given** "Groceries" is already shared with bob
  - **When** the owner shares it with `bob@example.com` again
  - **Then** bob still holds exactly one share and the owner sees "Already shared with this person."

- **S05 [OC01] Empty or malformed email creates nothing**
  - **Given** owner owns "Groceries"
  - **When** the owner submits an empty email, or `not-an-email`
  - **Then** no share is created and the owner sees "Invalid email format", the message the login form shows

- **S06 [OC01,OC03] Only the owner can share**
  - **Given** "Groceries" is shared with bob, and carol has no share
  - **When** bob tries to share it with carol, then carol tries to share it with herself
  - **Then** bob gets 403 and carol gets the answer the list routes give for a list that does not exist (404); no share is created either time

- **S07 [OC01] The sharing dialog shows who has access**
  - **Given** owner owns "Groceries" shared with bob, and "Errands" shared with nobody
  - **When** the owner opens the sharing dialog of each
  - **Then** "Groceries" shows `bob@example.com` with a revoke control, and "Errands" shows a line saying the list is private
  - **Decision**: the shares view is owner-only, so a recipient's request for it answers 403 and a user with no access gets the missing-list answer – the PRD names refusals for share and revoke but not for viewing the shares; relax only if the PRD later lets recipients see co-recipients.

- **S08 [OC01] Revoking removes one person**
  - **Given** "Groceries" is shared with bob and carol
  - **When** the owner revokes bob's share
  - **Then** bob's share is deleted and bob leaves the shares view, and carol's share is untouched

- **S09 [OC01] Revoking a share that is already gone changes nothing**
  - **Given** a revoke request names a share that no longer exists on "Groceries" (revoked in another tab)
  - **When** the owner's request arrives
  - **Then** nothing changes and the owner sees the up-to-date shares view

- **S10 [OC01,OC03] Only the owner can revoke**
  - **Given** "Groceries" is shared with bob and carol, and a third user dave has no share
  - **When** bob tries to revoke carol's share, then dave tries the same
  - **Then** bob gets 403, dave gets the missing-list answer (404), and carol's share remains

- **S11 [OC03] A revoked recipient gets today's answers**
  - **Given** bob had "Groceries" shared and the owner revoked it
  - **When** bob requests the list, one of its todos, the list's page, and loads the app
  - **Then** the list request answers 404, the todo request 403, the page redirects to `/app`, and "Groceries" is absent from bob's sidebar

- **S12 [OC02] Shared lists appear under "Shared with me"**
  - **Given** two lists are shared with bob: "Trip" shared first by `owner@example.com`, then "Garden" by `carol@example.com`; bob also owns "Mine"
  - **When** bob loads the app
  - **Then** a "Shared with me" section, apart from "Mine", shows "Trip" then "Garden" (oldest share first), each with its owner's email

- **S13 [OC02] No shared lists, no section**
  - **Given** nothing is shared with bob
  - **When** bob loads the app
  - **Then** no "Shared with me" section is rendered

- **S14 [OC02] A recipient reads the shared list**
  - **Given** "Groceries" holds todos "Milk" (done, high, note "2 litres", due 2026-12-01) at position 0 and "Eggs" at position 1, shared with bob
  - **When** bob opens "Groceries"
  - **Then** bob sees "Milk" then "Eggs" in the owner's order, each with title, note, due date, priority and completion, and sees `owner@example.com` as the owner

- **S15 [OC02] A recipient searches a shared list**
  - **Given** "Groceries" holds "Milk" and "Eggs", shared with bob
  - **When** bob searches it for "milk"
  - **Then** only "Milk" is returned, as for an own list

- **S16 [OC02] Only shared lists: empty state beside the section**
  - **Given** bob owns no list and one list is shared with him
  - **When** bob opens `/app`
  - **Then** he sees the existing empty state together with the "Shared with me" section, and the shared list is not opened automatically

- **S17 [OC02] Deleting a shared list removes its shares**
  - **Given** "Groceries" is shared with bob
  - **When** the owner deletes "Groceries"
  - **Then** its shares are deleted, "Groceries" is gone from bob's sidebar, and a request for it answers 404

- **S18 [OC03] A viewer cannot write todos**
  - **Given** "Groceries" is shared view-only with bob
  - **When** bob creates, updates, toggles, deletes or reorders a todo in it
  - **Then** each request answers 403 and no todo changes

- **S19 [OC03] A viewer cannot write the list**
  - **Given** "Groceries" is shared view-only with bob
  - **When** bob renames, recolors or deletes it (sharing and revoking are scenarios S06 and S10)
  - **Then** each request answers 403 and the list is unchanged

- **S20 [OC03] Sidebar reorder ignores shared lists**
  - **Given** bob owns "Mine" and "Other" and "Groceries" is shared with him
  - **When** his reorder request names the id of "Groceries" among them
  - **Then** "Groceries" keeps its owner's position and bob's own lists are ordered as requested

- **S21 [OC03] A viewer's page offers no write controls**
  - **Given** "Groceries" is shared with bob and owned by the owner
  - **When** bob views it, and the owner views it
  - **Then** bob's view has no add, edit, delete, toggle, drag-handle or share control, and the owner's view keeps all of them plus a share control

- **S22 [OC03] No share, no change for anyone**
  - **Given** carol has no share on the owner's "Groceries" and its todo "Milk"
  - **When** carol requests the list, the page, the todo, or searches the list
  - **Then** the list answers 404, the page redirects to `/app`, the todo answers 403, the search answers 404 – as today


## Structural Criteria

- **SC01** Persistence adds only the `list_shares` table (one row per list and recipient, created time, role column `viewer`); no existing table or column changes, and a database holding only the pre-sharing tables gains it through `create_all` with its rows intact.
- **SC02** One function resolves owner, viewer or none for a list; every single-list list, todo and page route calls it, and none decides access by comparing `TodoList.user_id` itself (`_verify_list_access` is retired). Collection queries stay owner-only.
- **SC03** Existing `TestTodoAccess` and `tests/test_todo_lists.py` pass without edits, because people who never share must see no change.
- **SC04 [runtime]** With 20 own and 20 shared lists, the list page renders with p95 under 500 ms.
- **SC05** Every write route under `/api/lists` and `/api/todos` is exercised as a viewer by a test that fails when a new write route is missing from its table.


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – `ListShare` model and cascades
- `src/app/core/` – the access function
- `src/app/routes/shares.py` (new, included in `src/app/main.py`) – shares view, share, revoke
- `src/app/routes/todo_lists.py`, `todos.py`, `pages.py` – access function, 403 for viewer writes, shared-list queries
- `src/app/templates/` – read-only mode, "Shared with me" section, sharing dialog and control
- `tests/` – new files per area
- `docs/ARCHITECTURE.md` – access rule and new table

### What We're NOT Doing
- Editor role, invitations, assignment, notices – stories S02 to S05; `role` is only ever written as `viewer`, and unknown emails stay an error.
- A recipient leaving a shared list from their own sidebar – the PRD's open question, and revoke is the owner's.
- Case-insensitive email matching – Phase 1 matches exactly as login does (PRD Open Questions).
- Making the todo 403 and list 404 uniform (GAP-D08) – non-sharers keep today's answers.
- A browser test suite – the suite has none; see the Final Validation Checklist.
- Hooks in the UI promising Phase 2 or 3 (PRD MVP Boundary): no role picker, no "pending".


## Architecture Decision

**Approach**: `ListShare` table plus one access function, as ADR-001 decides. See ADR: `docs/adrs/ADR-001-per-list-access-grant.md`
**Why this over the floor**: the floor, extending what exists, is the owner-only filter in each route; it cannot show several recipients or revoke one, which FR2 requires, and a column on `todo_lists` breaks the new-tables-only constraint (ADR-001 Alternatives, item 3).


## Constraints & Gotchas

- **SQLite foreign keys are off**, so shares die through ORM `cascade="all, delete-orphan"` on the `TodoList` and `User` relationships; the schema's `ondelete` alone deletes nothing (`docs/ARCHITECTURE.md#key-constraints`). A recipient user row removed must also remove their shares.
- **Status codes differ by route kind and stay that way**: list-scoped routes answer 404 for no access, todo-id routes 403 (a missing todo stays 404), and a viewer's write is 403 on both. A todo write that creates (`POST /api/todos`) is list-scoped, so no access there is 404.
- **Validation errors are 200 responses** of `partials/error.html` (as in `src/app/routes/auth.py#login`); the share form's HTMX target must show them (`HX-Retarget`/`HX-Reswap` or a combined fragment), and the dialog stays open after a share or revoke, so the new dialog is not added to the close-on-success list in `src/app/templates/app.html`.
- **Dialogs live in `app.html`, which sidebar clicks do not re-render**; only `partials/todo_list_content.html` is swapped into `#main-content`. The sharing dialog therefore needs the list id supplied each time it opens.
- **Read-only mode reaches four render sites**: `GET /api/lists/{id}` (context `list`), the page route (context `active_list`), search, and `GET /api/todos/{id}`. `todo_list_content.html` reads either name, so each site must pass the viewer role, or controls leak.
- **The "Shared with me" section sits outside `#sidebar-lists`**, the form that Sortable and the reorder request swap and submit, so shared lists are neither draggable nor re-rendered by `reorder_lists`.
- **`reorder_lists` resolves its active list from the `Referer` without an owner filter**; it only drives the highlight and stays as is.
- **Existing tests build lists directly through `db_session`**; new tests do the same and live in new files so SC03's files stay untouched.
- **Decision**: the revoke control addresses the share by its own id (the share row gets a UUID key like other models), not by the recipient's user id – the PRD's "share (recipient) id" is ambiguous; switching to the recipient id changes only the route and the model key.
- **Decision**: a shared list's sidebar entry shows the incomplete-todo count and owner email but no edit, delete or drag actions, and `GET /api/todos/{id}` by a viewer answers with the read-only todo fragment – the PRD fixes only the list view; a count-free entry would change only the template.


## Implementation Plan

### Implementation Tasks

- **TI01** `ListShare` exists in `src/app/database.py` with its own id, list, recipient, role (`viewer`) and created time, unique on (list, recipient), and shares are deleted with their list, their list's owner and their recipient
  - Relationships on `TodoList` and `User` carry the cascades (ADR-001 Implementation Notes).
  - **Verify**: `tests/test_shares.py#TestShareModel` – asserts the unique pair, each of the three cascades through `db_session.delete(...)`, and that a database holding only `users`, `todo_lists` and `todos` with rows gains `list_shares` through `create_all` with those rows unchanged
  - **SATISFIES**: S17, SC01

- **TI02** One function returns owner, viewer or none for a user and a list id (a missing list is none)
  - Lives in `src/app/core/`; later stories extend its roles and never re-check ownership inline (plan `sharedDecisions`).
  - **Verify**: `tests/test_access.py#TestListRole` – owner, viewer, no share, unknown list id
  - **SATISFIES**: SC02

- **TI03** Share routes under `/api/lists/{list_id}/shares` show the shares view, create a share and revoke one, with the messages and codes of scenarios S01 to S10
  - New `src/app/routes/shares.py` with a partial for the shares view; email checked as `src/app/routes/auth.py#login` checks it, recipient matched by exact email.
  - Access is decided before the email is read, so a non-owner never learns whether an email has an account.
  - **Verify**: `tests/test_shares.py#TestShareRoutes` – one test per scenario S01 to S10, each asserting status, message text and the share rows read back; S01 posts the `email` field alone
  - **SATISFIES**: S01, S02, S03, S04, S05, S06, S07, S08, S09, S10

- **TI04** Every single-list list and todo route resolves access through the function: viewers read, viewers' writes answer 403, no-access answers are unchanged
  - Covers `src/app/routes/todo_lists.py` (get, update, delete), `src/app/routes/todos.py` (search, create, get, update, toggle, delete, reorder; `_verify_list_access` retired) and the viewer read-only render of `GET /api/todos/{id}`. `reorder_lists` stays owner-only.
  - **Verify**: `tests/test_sharing_enforcement.py#TestViewerWrites` – S11, S15, S18, S19, S20, S22 over the real routes, plus the route-table completeness check of SC05; and `cmd: uv run pytest tests/test_todos.py tests/test_todo_lists.py && test -z "$(git diff --name-only HEAD -- tests/test_todos.py tests/test_todo_lists.py)"` – SC03: both pass and neither file is in the diff
  - **SATISFIES**: S11, S15, S18, S19, S20, S22, SC02, SC03, SC05

- **TI05** The page routes let a viewer open a shared list, and pass the user's shared lists (oldest share first, with owner email) to the template
  - `src/app/routes/pages.py`: `/app` redirects to the first own list as today and renders the empty state with the shared section when there is no own list; no access still redirects to `/app`.
  - **Verify**: `tests/test_shared_views.py#TestSharedPages` – S11 (page and sidebar), S12, S13, S14, S16, S17 asserting rendered HTML and status
  - **SATISFIES**: S11, S12, S13, S14, S16, S17

- **TI06** Templates render the "Shared with me" section, the read-only list and todo views, and the owner's share control and dialog
  - New shared-list sidebar partial; a read-only flag on `todo_list_content.html`, `todo_item.html` and `todos_list.html`; owner share control in the list header opening the dialog of TI03.
  - **Verify**: `tests/test_shared_views.py#TestReadOnlyControls` – the viewer's HTML lacks the quick-add form, edit and delete buttons, drag handles, toggle request attributes and the share control; the owner's HTML keeps them and has the share control
  - **SATISFIES**: S07, S21

- **TI07** The list page renders within the PRD threshold with 20 own and 20 shared lists
  - **Verify**: `tests/test_shared_views.py#TestRenderBudget` – seeds the lists, loads the page 20 times, asserts the 19th-fastest time is under 0.5 s
  - **SATISFIES**: SC04

- **TI08** `docs/ARCHITECTURE.md` states the access function, `list_shares` with its cascades, and the share routes, and no longer says ownership is checked per route by `TodoList.user_id`
  - **Verify**: `cmd: git grep -n "list_shares" -- docs/ARCHITECTURE.md && test -z "$(git grep -nE 'enforced per route by filtering on .TodoList.user_id|authorized through their parent list \(._verify_list_access' -- docs/ARCHITECTURE.md)"` – the document names the table and the retired per-route rule is gone; and `cmd: test -z "$(git grep -nE 'def _verify_list_access|TodoList\.id == list_id, TodoList\.user_id' -- src/app/routes)"` for SC02
  - **SATISFIES**: SC02


## Final Validation Checklist

- Run the app (`./run.sh`) and, in a browser as owner and as a second registered user, open the sharing dialog, share and revoke, view "Shared with me" and the read-only list; the suite has no browser tests, so HTMX swaps, the dialog and `app.js` are otherwise unchecked (`docs/ARCHITECTURE.md#testing`).
