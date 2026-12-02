# Editor role

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S02

## Feature Overview and Goal

**Intent**: A list kept by two people stops being one person's list with a read-only copy: the owner lets a trusted person change its todos, and keeps the arrangement and management of the list to themselves.

**Expected Outcomes** (the mechanics are the scenarios'):

- [OC01] An owner chooses viewer or editor when sharing and can change a recipient's role later.
- [OC02] An editor creates, edits, completes and deletes todos in the shared list, the owner sees the result, and a role change takes effect from the next request.
- [OC03] An editor cannot reorder todos or manage the list, and a viewer stays read-only.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr5-editor-role` – what an editor may and may not do, role change from the next request, later write wins
- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-with-a-registered-user` – the duplicate-share message and the owner-only rule the role choice rides on
- `docs/specs/let-people-share-their-lists/prd.md#fr4-view-only-enforcement` – refusals and hidden controls that stay true for viewers
- `docs/specs/let-people-share-their-lists/prd.md#data-requirements` – the role lives on the share; new tables only
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – access decided on the server, non-sharers' answers unchanged
- `docs/specs/let-people-share-their-lists/s01-view-only-sharing.md` – the access function, shares routes, read-only templates and tests this story extends; its scenario numbers are cited as "story S01's S<NN>"
- `docs/adrs/ADR-001-per-list-access-grant.md#implementation-notes` – `role` column exists from the start; status codes stay per route kind
- `docs/UBIQUITOUS_LANGUAGE.md#sharing` – owner, recipient, share, role, viewer; no synonyms in code, UI or tests


## Acceptance Scenarios

Names: owner `owner@example.com`; recipients `bob@example.com` and `carol@example.com`; `dave@example.com` has no share. "The shares view" is story S01's scenario S07.

- **S01 [OC01] Owner shares as editor**
  - **Given** owner owns "Groceries" and bob is registered
  - **When** the owner submits `bob@example.com` in the sharing dialog with the role editor chosen
  - **Then** a share of "Groceries" for bob exists with the role editor, and the shares view lists bob as an editor

- **S02 [OC01] Omitting the role means viewer**
  - **Given** owner owns "Groceries" and bob is registered
  - **When** the owner submits only `bob@example.com`, as in story S01's S01
  - **Then** bob holds a viewer share and the shares view lists him as a viewer

- **S03 [OC01] Sharing again leaves the role alone**
  - **Given** "Groceries" is shared with bob as a viewer
  - **When** the owner shares it with `bob@example.com` again with the role editor chosen
  - **Then** the owner sees "Already shared with this person." and bob's share is still one viewer share

- **S04 [OC01] A role other than viewer or editor changes nothing**
  - **Given** "Groceries" is shared with bob as a viewer
  - **When** the owner shares it with carol with the role `admin`, then changes bob's role to `admin`
  - **Then** carol has no share, bob is still a viewer, and each time the owner sees "Role must be viewer or editor."

- **S05 [OC01] The owner changes a role later**
  - **Given** "Groceries" is shared with bob as a viewer and with carol as an editor
  - **When** the owner changes bob to editor, then changes bob back to viewer
  - **Then** each time the shares view shows bob's new role and carol's share is untouched

- **S06 [OC01] Changing the role of a share that is already gone changes nothing**
  - **Given** a role-change request names a share that no longer exists on "Groceries" (revoked in another tab)
  - **When** the owner's request arrives
  - **Then** nothing changes and the owner sees the up-to-date shares view

- **S07 [OC01,OC03] Only the owner changes roles**
  - **Given** "Groceries" is shared with bob as an editor and with carol as a viewer; dave has no share
  - **When** bob changes carol to editor, carol changes herself to editor, and dave changes carol to editor
  - **Then** bob and carol get 403, dave gets the missing-list answer (404), and carol is still a viewer

- **S08 [OC02] A role change applies from the next request**
  - **Given** "Groceries" is shared with bob as a viewer and holds the todo "Milk"
  - **When** bob renames "Milk" (refused), the owner changes bob to editor, bob renames it again, the owner changes bob back to viewer, and bob renames it a third time
  - **Then** the first and third renames answer 403 and leave "Milk" as it was, and the second applies

- **S09 [OC02] An editor changes todos**
  - **Given** "Groceries" is shared with bob as an editor and holds the todo "Milk"
  - **When** bob creates "Bread", updates "Milk" (title, note, due date, priority), toggles "Milk" complete, and deletes "Bread"
  - **Then** each request applies and bob sees the result

- **S10 [OC02] The owner sees the editor's changes on the next load**
  - **Given** bob, an editor of "Groceries", created "Bread" and completed "Milk"
  - **When** the owner loads "Groceries"
  - **Then** the owner sees "Bread" after the existing todos and "Milk" completed

- **S11 [OC02] The later write wins**
  - **Given** bob is an editor of "Groceries", which holds "Milk"
  - **When** the owner retitles "Milk" to "Milk 2L" and bob then retitles it to "Milk 1L", and afterwards the owner retitles it to "Milk 3L"
  - **Then** each write replaces the previous one and the title ends as "Milk 3L"

- **S12 [OC03] An editor cannot reorder todos or manage the list**
  - **Given** "Groceries" is shared with bob as an editor and with carol, and holds "Milk" at position 0 and "Eggs" at 1
  - **When** bob reorders "Eggs" to position 0, renames, recolors and deletes the list, opens its shares view, shares it with dave, and revokes carol's share
  - **Then** each request answers 403 and nothing changes: todo order, list, shares

- **S13 [OC03] Sidebar reorder ignores a list the user edits**
  - **Given** bob owns "Mine" and "Other", and is an editor of "Groceries"
  - **When** his list reorder request names the id of "Groceries" among them
  - **Then** "Groceries" keeps its owner's position and bob's own lists are ordered as requested

- **S14 [OC03] An editor's page keeps todo controls and drops list controls**
  - **Given** "Groceries" is owned by the owner and shared with bob as an editor
  - **When** bob views it, then toggles and edits a todo, and the owner views it
  - **Then** bob's page has the quick-add, toggle, edit and delete controls and no drag handle, no list edit or delete control and no share control; the todo bob gets back after each write has no drag handle either; and the owner's page keeps every control

- **S15 [OC03] A role belongs to one share**
  - **Given** bob is an editor of the owner's "Groceries" and a viewer of carol's "Trip"; the owner's "Errands" is not shared with bob
  - **When** bob updates a todo in "Groceries", updates a todo in "Trip", updates a todo in "Errands", and adds a todo to "Errands"
  - **Then** the "Groceries" update applies, the "Trip" update answers 403, the "Errands" update answers 403 and the add answers 404 (the answers for no access)

- **S16 [OC02,OC03] A revoked editor is a stranger**
  - **Given** bob was an editor of "Groceries" and the owner revoked the share
  - **When** bob updates, toggles and deletes a todo in it, adds a todo to it, and requests the list
  - **Then** the todo requests answer 403, the add and the list request answer 404, and nothing changes


## Structural Criteria

- **SC01** Every write route under `/api/lists` and `/api/todos` is exercised as owner, editor, viewer and a user with no access, with the expected status per role, by a test that fails when a new write route is missing from its table (extends story S01's SC05 to the third role).
- **SC02** Roles extend story S01's one access function, and no route compares `TodoList.user_id` or a role string to decide access itself (story S01's SC02 holds after this diff).
- **SC03** Story S01's tests pass, edited only by this story's new write route as a row in the route table of `tests/test_sharing_enforcement.py`, and `tests/test_todos.py`, `tests/test_todo_lists.py` pass without edits: viewers and non-sharers see no change.
- **SC04** The architecture document and the glossary describe the editor role: the Editor row exists beside Viewer and the Role row no longer says "Phase 2".


## Scope & Boundaries

### Work Areas
- `src/app/core/` – the access function and the role rules
- `src/app/routes/shares.py` – role on share, role change
- `src/app/routes/todos.py`, `todo_lists.py` – roles per route kind, role passed to every render site
- `src/app/templates/` – role picker, role display and change in the shares view, todo controls split from list controls
- `src/app/templates/partials/` shared-list sidebar entry – count id
- `tests/test_editor_role.py` (new)
- `docs/ARCHITECTURE.md`, `docs/UBIQUITOUS_LANGUAGE.md`

### What We're NOT Doing
- Schema changes – `list_shares.role` exists from story S01 (ADR-001) and holds `editor`; an unknown value is refused by the app, not by a constraint.
- Invitations carrying a role – story S03 consumes this story's role picker and values.
- Assignment – story S04 lets an editor assign; this story adds no assign control.
- A role label or badge in "Shared with me" – the PRD does not ask; controls show what the user may do.
- Editors reordering todos, or managing the list – FR5 gives that to the owner only.
- Changing a recipient's role by sharing again – the role change is its own action (scenario S03).
- Notices of role changes – story S05's three events do not include them.


## Architecture Decision

**Approach**: extend story S01's access function to return `editor`, and give each route kind the lowest role it accepts: todo create, update, toggle and delete take owner or editor; every other write and the shares view take owner only. Both live with the function. See ADR: `docs/adrs/ADR-001-per-list-access-grant.md`


## Constraints & Gotchas

- **Refuse by "not allowed", never by "is viewer".** If story S01's routes answer 403 only when the role is `viewer`, an editor slips through every owner-only route. Each owner-only route refuses any role below owner, and a no-access answer stays 404 (list-scoped) or 403 (todo-id), as in story S01's Constraints.
- **An editor's own writes render todo fragments**: `todo_item.html` and `todo_item_with_oob.html` (create, update, toggle, get) and `todos_list.html` (search) need the role, or the fragment an editor gets back carries the drag handle story S01's read-only flag hides for viewers.
- **The OOB count span is `list-{id}-count`** (`todo_item_with_oob.html`, `todo_deleted_oob.html`). The "Shared with me" entry from story S01 must use that id, or an editor's create, toggle and delete leave the sidebar count stale without an error.
- **Validation errors are 200 responses** of `partials/error.html`, as in story S01's Constraints; the role-change control must show them in the shares view.
- **Role is read per request** from `list_shares`; nothing caches it (scenarios S08 and S16).
- **Decision**: the role values are `viewer` and `editor`, the form field is `role`, the invalid-role message is "Role must be viewer or editor.", and a role change is `PUT /api/lists/{list_id}/shares/{share_id}` addressing the share by its own id (story S01's assumption) – the PRD names no message or route; changing any of them touches only the route, the message and their tests.
- **Decision**: sharing again with a different role leaves the role as it is (scenario S03) – FR1 forbids a second share and FR5 gives the change its own action; letting a second submit change the role would change only the share route.
- **Decision**: the shares view and the role control stay owner-only, so an editor gets 403 for the view (scenario S12), by story S01's assumption on its scenario S07 – relax only if the PRD lets recipients see co-recipients.


## Implementation Plan

### Implementation Tasks

- **TI01** The access function returns `editor` for a user holding an editor share, read from the database on each call, and the role rules (which roles each route kind accepts) are defined beside it
  - Extends story S01's TI02; no inline checks in routes (plan `sharedDecisions`).
  - **Verify**: `tests/test_editor_role.py#TestEditorAccess` – editor share resolves to editor; a different list resolves to none; a role changed or share deleted between two calls shows in the second
  - **SATISFIES**: S08, S16, SC02

- **TI02** Share creation takes an optional role (`viewer` default, `editor`, anything else refused) and a repeated share leaves the role as it is
  - Extends `src/app/routes/shares.py` from story S01's TI03; the dialog still completes in one submit.
  - **Verify**: `tests/test_editor_role.py#TestShareWithRole` – S01 to S03 and the share half of S04, asserting the stored role, the message text and the rows read back
  - **SATISFIES**: S01, S02, S03, S04

- **TI03** The owner changes a recipient's role; a vanished share and a non-owner are handled as in story S01's TI03
  - New route in `src/app/routes/shares.py`; answers with the shares view.
  - **Verify**: `tests/test_editor_role.py#TestChangeRole` – S04 (change half), S05, S06, S07, and S08's promote-then-demote sequence over the real todo route
  - **SATISFIES**: S04, S05, S06, S07, S08

- **TI04** Todo create, update, toggle, delete and get accept an editor; todo reorder, every list write, the shares routes and the list reorder stay owner-only, and no-access answers are unchanged
  - Covers `src/app/routes/todos.py` and `todo_lists.py`; applies the rules of TI01.
  - **Verify**: `tests/test_editor_role.py#TestEditorTodoWrites` – S09, S10, S11, S15, S16 over the real routes, asserting status and database state; and `tests/test_editor_role.py#TestEditorManagement` – S12, S13
  - **SATISFIES**: S09, S10, S11, S12, S13, S15, S16

- **TI05** Templates split todo controls (quick-add, toggle, edit, delete) from owner-only ones (drag handle, list edit and delete, share control), every render site passes the viewer's role, and the shares view shows each recipient's role with the picker and change control
  - Builds on story S01's read-only flag in `todo_list_content.html`, `todo_item.html`, `todos_list.html` and its shared-list sidebar entry; the role reaches the fragments of an editor's own writes (Constraints).
  - **Verify**: `tests/test_editor_role.py#TestEditorControls` – S14 over the page, the list fragment, and the create, toggle and update responses, plus the `list-{id}-count` id on the shared entry; and the shares view HTML names each role after S01 and S05
  - **SATISFIES**: S01, S05, S14

- **TI06** Every write route is exercised as owner, editor, viewer and no access, and the test fails when a route is missing
  - Enumerate write routes from the app's route table as story S01's SC05 check does.
  - **Verify**: `tests/test_editor_role.py#TestRoleMatrix` – expected status per route and role; adding an unlisted write route fails it
  - **SATISFIES**: SC01

- **TI07** Story S01's tests and the pre-sharing access tests still pass; the only edit to them is the role-change route's row in story S01's route table
  - Add the role-change route to the route table in `tests/test_sharing_enforcement.py`, as story S01's SC05 requires of a new write route.
  - **Verify**: `cmd: uv run pytest tests/test_todos.py tests/test_todo_lists.py tests/test_shares.py tests/test_access.py tests/test_sharing_enforcement.py tests/test_shared_views.py && test -z "$(git diff --name-only HEAD -- tests/test_todos.py tests/test_todo_lists.py tests/test_shares.py tests/test_access.py tests/test_shared_views.py)"` – tests pass and none of those files is in the diff
  - **SATISFIES**: SC03

- **TI08** No route decides access itself
  - **Verify**: `cmd: test -z "$(git grep -nE 'def _verify_list_access|TodoList\.id == list_id, TodoList\.user_id' -- src/app/routes)"` – exits 0 (story S01's TI08 pattern; owner-only collection queries stay)
  - **SATISFIES**: SC02

- **TI09** `docs/ARCHITECTURE.md` states the editor role, its route rules and the role-change route, and `docs/UBIQUITOUS_LANGUAGE.md` gains an Editor row beside Viewer and drops "Phase 2" from the Role row
  - **Verify**: `cmd: git grep -n "^| Editor |" -- docs/UBIQUITOUS_LANGUAGE.md && git grep -n -i "editor" -- docs/ARCHITECTURE.md && test -z "$(git grep -n '^| Role |.*Phase 2' -- docs/UBIQUITOUS_LANGUAGE.md)"` – the glossary has its own Editor row and a Role row without the phase, and the architecture document mentions the role
  - **SATISFIES**: SC04


## Final Validation Checklist

- Run the app (`./run.sh`) and, in a browser as owner and as a second registered user, share as editor, change the role from the shares view, and edit, complete and delete a todo as the editor; HTMX swaps, the dialog and `app.js` are unchecked by the suite, which has no browser tests (`docs/ARCHITECTURE.md#testing`).
