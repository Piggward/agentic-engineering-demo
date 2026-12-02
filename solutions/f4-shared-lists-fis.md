# View-only list sharing

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: A planner can let another registered user follow one of their lists in the app, instead of sending a copy or screenshot that goes stale, while staying the only person who changes it.

**Expected Outcomes**:

- [OC01] An owner shares one of their lists with another registered user by email and sees who it is shared with.
- [OC02] A recipient finds the lists shared with them and reads and searches their current contents.
- [OC03] Only the owner changes a shared list: a recipient is refused every change, and a stranger learns nothing about it.
- [OC04] The owner ends a share at any time, and the former recipient loses access on their next request.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-with-a-registered-user` – the share form's error messages and exact email matching
- `docs/specs/let-people-share-their-lists/prd.md#fr2-lists-shared-with-me` – what the "Shared with me" section and the recipient's view show
- `docs/specs/let-people-share-their-lists/prd.md#fr3-read-only-access-for-recipients` – the changes a recipient is refused
- `docs/specs/let-people-share-their-lists/prd.md#fr4-see-and-revoke-shares` – the "Shared with" section and revoke
- `docs/specs/let-people-share-their-lists/prd.md#edge-cases` – a recipient with no own lists, a revoked list left open
- `docs/adrs/ADR-001-shared-list-access-model.md#implementation-notes` – the share table, the access function and its cascades
- `docs/adrs/ADR-002-recipient-refusal-status-codes.md#decision` – 403 for a recipient's refused change, 404 for a stranger


## Acceptance Scenarios

- **S01 [OC01] Owner shares a list with a registered user**
  - **Given** `demo@example.com` owns "Groceries", and `bob@example.com` and `carol@example.com` are registered
  - **When** demo submits the share form on "Groceries" with `bob@example.com`, then again with `carol@example.com`
  - **Then** a share exists for each of them, and the "Shared with" section on "Groceries" shows both emails

- **S02 [OC01] A share the app cannot record is refused with its message**
  - **Given** demo owns "Groceries", already shared with bob
  - **When** demo submits the share form with, in turn: `nobody@example.com` (no account), `demo@example.com`, `bob@example.com`, a blank value, `not-an-email`, and `Bob@example.com`
  - **Then** the form shows, in turn: "No account with that email", "You already own this list", "Already shared with bob@example.com", "Invalid email format" twice, and "No account with that email", each as an inline alert while the "Shared with" section still lists bob; the number of shares on "Groceries" stays one

- **S03 [OC02] A recipient finds shared lists under "Shared with me"**
  - **Given** "Groceries" (owner demo, three todos, one completed) and "Trip" (owner carol) are shared with bob, and bob owns "Work"
  - **When** bob loads the app
  - **Then** "Work" is under his own lists, and "Shared with me" lists "Groceries" then "Trip", each with its colour, its owner's email and its incomplete count (2 for "Groceries"); `GET /api/lists` for bob returns only "Work"; a user nothing is shared with sees no "Shared with me" section; a recipient with no own lists sees the empty state with "Shared with me" in the sidebar

- **S04 [OC02] A recipient reads and searches the current contents, with no change controls**
  - **Given** "Groceries" is shared with bob and holds an overdue todo, a todo due today and a completed todo; demo then renames it "Food", recolours it, and adds "Milk"
  - **When** bob opens it, both as the sidebar fragment (`GET /api/lists/{list_id}`) and as the page (`/app/lists/{list_id}`), searches it for "mil", and requests the "Milk" todo singly (`GET /api/todos/{todo_id}`)
  - **Then** he sees the name "Food" in its new colour and every todo, "Milk" included, in demo's order with title, note, due date, priority, completion and the overdue and due-today styling; the search returns only "Milk"; none of these responses shows a quick-add field, completion checkbox, todo edit, delete or drag control, list edit or delete control, the share form, or the "Shared with" section

- **S05 [OC03] Every change a recipient attempts is refused**
  - **Given** "Groceries" is shared with bob and carol
  - **When** bob attempts each change: create, update, toggle, delete and reorder a todo on it; update and delete the list; reorder lists with "Groceries" among the submitted ids; share it with another user; revoke carol's share
  - **Then** each request answers 403 and the list, its todos, all list and todo positions, and its shares are unchanged

- **S06 [OC03] A stranger is answered as for a missing list**
  - **Given** "Groceries" is not shared with `eve@example.com`
  - **When** eve requests "Groceries" or one of its todos through every list and todo route, the share and revoke routes included, or opens `/app/lists/{list_id}`
  - **Then** every API request answers 404, the page redirects to `/app`, and nothing changes; this includes the todo routes that answer 403 today

- **S07 [OC01,OC03] The owner's access is unchanged on a shared list**
  - **Given** "Groceries" is shared with bob, and bob owns "Work" and "Home"
  - **When** demo uses every list and todo action on "Groceries", and bob reorders his own lists from his sidebar
  - **Then** each of demo's actions succeeds and responds as it does on a list shared with no one, change controls included; bob's reorder succeeds and his "Shared with me" section is unchanged

- **S08 [OC04] Revoke ends access on the former recipient's next request**
  - **Given** "Groceries" is shared with bob and carol, and bob has it open
  - **When** demo revokes bob's share
  - **Then** "Shared with" shows only carol; bob's next app load has no "Groceries" under "Shared with me"; bob's next list or todo request on it answers 404 and `/app/lists/{list_id}` redirects him to `/app`; demo revoking bob's share again (a second tab) re-renders "Shared with" without an error

- **S09 [OC04] Deleting a shared list removes its shares**
  - **Given** "Groceries" is shared with bob
  - **When** demo deletes "Groceries"
  - **Then** no share for it remains, and bob's next app load shows no "Groceries"

- **S10 [OC02] [runtime] The page stays fast with shared lists**
  - **Given** bob owns 20 lists and 20 lists are shared with him
  - **When** bob loads `/app/lists/{list_id}` locally
  - **Then** the page renders in under 300 ms


## Structural Criteria

- **SC01** Single-list access is decided in one place: every list, todo and page route on a single list calls the access function with an explicit level, and `_verify_list_access` is gone.
- **SC02** A share leaves with its recipient when that user is deleted.


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – the share model and its cascades
- The access function and its refusal, in a module the routes import (beside `src/app/core/deps.py`), with the refusal's HTML handler registered in `src/app/main.py`, which imports the routes and so cannot be imported by them
- `src/app/routes/todo_lists.py`, `todos.py`, `pages.py` – single-list access, the share and revoke actions, the "Shared with me" query
- `src/app/templates/` – the read-only list view, the "Shared with me" section, the share form and the "Shared with" section
- `tests/` – the sharing tests, and the two stranger tests in `test_todos.py` that move from 403 to 404

### What We're NOT Doing
- Invitations for unregistered emails, edit rights and roles, leaving a shared list, notifications, link sharing, re-sharing – later phases or rejected (`prd.md` § Out of Scope).
- Case-insensitive email matching – FR1 keeps login's exact match (GAP-D07 stays).
- Server-side colour validation (GAP-D04) and the inline `onclick` escaping in the owner's existing views (GAP-D03) – what those handlers interpolate stays the owner's own data, because no handler this story adds interpolates another user's data (Constraints).
- A confirmation step before revoke – sharing again undoes it, and FR4 asks for none.
- A "shared" marker in the owner's sidebar – not in the PRD; the "Shared with" section on the list carries it.


## Architecture Decision

**Approach**: A `list_shares` table beside `TodoList.user_id`, and one access function that every single-list request calls with the level it needs, owner or viewer, refusing per ADR-002. See ADR: `docs/adrs/ADR-001-shared-list-access-model.md`
**Why this over the floor**: The floor, the share table with each route's inline filter edited in place, is rejected in ADR-001 (alternative 5): FR3 needs every recipient change refused, and about nine copied owner / recipient / none branches, plus the trap that widening `_verify_list_access` opens all five todo writes to recipients, make one checked place the safer contract.


## Constraints & Gotchas

- **Constraint**: Paths here start at the project root (`src/…`, `tests/…`, `docs/…`), and every `Verify` target runs from there, as `docs/KEY_DEVELOPMENT_COMMANDS.md` requires.
- **Constraint**: HTMX swaps only 2xx responses; anything else shows the generic error toast (`src/app/static/js/app.js`, `htmx:responseError`). Workaround: the share form's validation errors (scenario S02) return 200, as `create_list`'s "Name is required" does, but render `partials/error.html` together with the unchanged "Shared with" section rather than alone; only refusals (scenarios S05, S06) use 403 and 404.
- **Constraint**: The read-only state must reach every template that renders a todo or the list header – `partials/todo_list_content.html`, `partials/todos_list.html` (the search response) and `partials/todo_item.html` (the single-todo response) – because search and the single-todo route render the same partials as the page. Workaround: pass the access level from the access function into each of those responses; a template given no level renders the owner's view, because the owner's create, toggle and update responses (`todo_item_with_oob.html`, `todo_item.html`) pass none today.
- **Constraint**: Another user's data now reaches a page – the owner's list name and colour on the recipient's, a recipient's email on the owner's "Shared with" section – and inline `onclick` string literals carry such values unsafely today (GAP-D03; registration accepts `o'brien@example.com`). Workaround: the "Shared with me" item, the recipient's list view and the "Shared with" section's revoke control use no inline handler that interpolates such a value; colour stays inside an autoescaped attribute.
- **Constraint**: Own lists render inside the reorder form `#sidebar-lists` (`src/app/templates/app.html`), and each `partials/todo_list_item.html` posts a hidden `list_id`. Workaround: the "Shared with me" section sits outside that form and its items carry no `list_id` input, or a recipient's own reorder submits shared ids and is refused whole (scenario S07).
- **Constraint**: FastAPI answers 422 when a required form field arrives empty, before the route runs. Workaround: the share form's email parameter takes a default of `""`, so a blank value reaches validation and gets "Invalid email format" (scenario S02).
- **Constraint**: `create_all` adds `list_shares` to an existing `todo.db` (ADR-001 Consequences); no database recreate is needed.


## Implementation Plan

### Implementation Tasks

- **TI01** Shares are stored one per (list, recipient) and leave with their list and with their recipient
  - ORM cascades only, because `PRAGMA foreign_keys` is off (ADR-001 Consequences)
  - **Verify**: `tests/test_sharing.py#TestShareModel` – a second share for the same pair is rejected; deleting the list, and deleting the recipient user, each leave no share behind
  - **SATISFIES**: S09, SC02

- **TI02** One access function returns a list with the access level held, or refuses: 404 to a stranger, 403 to a viewer when owner is required; page routes turn a refusal into a redirect to `/app`
  - Refusal is a custom exception with an HTML handler that branches like `src/app/main.py#unauthorized_handler`; the level argument has no default
  - **Verify**: `tests/test_sharing.py#TestListAccess` – for owner, viewer and stranger, each required level gives the list with its level, a 403 refusal, or a 404 refusal as ADR-002 states
  - **SATISFIES**: SC01

- **TI03** Every list, todo and page route on a single list goes through the access function; listing queries stay owner-only; a list reorder that names a list shared with the user is refused whole
  - Depends on TI02. Ids the user has no access to stay ignored in a list reorder, as today
  - **Verify**: `tests/test_sharing.py#TestAccessMatrix` – every list and todo route against owner, viewer and stranger: viewer changes answer 403 with the list, todos, positions and shares unchanged; stranger requests answer 404 (page: redirect to `/app`); owner requests succeed as on an unshared list, with the owner's change controls in the create, toggle and update responses; the recipient's reorder of his own lists succeeds
  - **Verify**: `tests/test_todos.py#TestTodoAccess` – both stranger tests expect 404
  - **Verify**: `cmd: test -z "$(git grep -n _verify_list_access -- src)"` – the old check is gone
  - **SATISFIES**: S05, S06, S07, SC01

- **TI04** A recipient's list fragment, list page, search results and single todo render read-only
  - Depends on TI03
  - **Verify**: `tests/test_sharing.py#TestRecipientView` – scenario S04's readings: owner's rename and recolour visible, todos in owner's order with overdue and due-today styling, search filters by title, and none of the listed controls, the share form or "Shared with" in any of the four responses
  - **SATISFIES**: S04

- **TI05** The sidebar has a "Shared with me" section below the user's own lists, shown only when something is shared with them
  - Find the lists shared with the user with `TodoList.shares.any(...)`, not an outer join, which duplicates rows (ADR-001 Implementation Notes)
  - **Verify**: `tests/test_sharing.py#TestSharedWithMe` – scenario S03's readings on `/app/lists/{list_id}` and `/app`, and `GET /api/lists` returning only own lists
  - **SATISFIES**: S03

- **TI06** The owner shares a list by email, and the "Shared with" section re-renders, or the form shows FR1's error and nothing is recorded
  - Email validation reuses the auth forms' check in `src/app/routes/auth.py#register`
  - **Verify**: `tests/test_sharing.py#TestShare` – scenario S01's two shares appear in the re-rendered section; each scenario S02 response carries its message and still lists `bob@example.com`, so swapping it into its target leaves the recipient list on screen, and leaves one share; a recipient's share attempt answers 403 and a stranger's 404, each recording no share
  - **SATISFIES**: S01, S02, S05, S06

- **TI07** The owner revokes a share; the former recipient's next request treats the list as missing; revoking a share that is already gone re-renders the section
  - **Verify**: `tests/test_sharing.py#TestRevoke` – scenario S08's readings, and scenario S09's former recipient seeing no "Groceries" after the list is deleted; a recipient's revoke attempt answers 403 and a stranger's 404, each leaving the shares unchanged
  - **SATISFIES**: S05, S06, S08, S09

- **TI08** The owner's list view has a Share control opening a dialog with one email field submitted with Enter, and a "Shared with" section listing each recipient's email with a revoke control
  - Follow the existing `<sl-dialog>` pattern in `src/app/templates/app.html`
  - **Verify**: `tests/test_sharing.py#TestOwnerShareUI` – the owner's list page holds the share form posting to the share route and, once shared, each recipient's email with a revoke control targeting the revoke route; with no shares, the section lists no email
  - **SATISFIES**: S01, S08

- **TI09** The list page renders in under 300 ms for a user with 20 own and 20 shared lists
  - **Verify**: `tests/test_sharing.py#test_list_page_renders_fast_with_shared_lists` – seeds 20 own and 20 shared lists and times `GET /app/lists/{list_id}` under 300 ms
  - **SATISFIES**: S10
