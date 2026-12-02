**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: A planner can let another user of the app follow one of their lists in the app, instead of sending a copy that goes stale, while staying the only one who changes it.

**Expected Outcomes**:

- [OC01] An owner shares one of their lists with another registered user by email and sees who it is shared with.
- [OC02] A recipient finds the lists shared with them in their own app and reads each one's current contents, with nothing offered that would change it.
- [OC03] Only the owner can share a list, and a user it is not shared with learns nothing about it.
- [OC04] Nothing in a shared list can run script or restyle anything in the recipient's browser.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-with-a-registered-user` – the share action; this story owns its first, second, seventh and eighth acceptance criteria (see *What We're NOT Doing*)
- `docs/specs/let-people-share-their-lists/prd.md#fr2-lists-shared-with-me` – the recipient's sidebar section and read-only list, literal text, colour validation and its message
- `docs/specs/let-people-share-their-lists/prd.md#fr3-read-only-access-for-recipients` – binding constraint: refusal semantics, `GET /api/lists` stays owner-only, owner access unchanged
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – binding constraint: security and performance thresholds
- `docs/adrs/ADR-001-shared-list-access-model.md#decision` – the share table and the access function this story builds (its Implementation Notes included)
- `docs/adrs/ADR-002-recipient-refusal-status-codes.md#decision` – 403 for a recipient's refused change, 404 / redirect to `/app` for no access
- `docs/requirements-discovered.md#gaps--uncertainties` – GAP-D03 (text interpolated into inline handlers) and GAP-D04 (unvalidated colour in `style`), the defects sharing exposes to a second user


## Acceptance Scenarios

- **S01 [OC01,OC02] [runtime] Walking skeleton: an owner shares a list by email and the recipient reads it**
  - **Given** ann@example.com owns "Groceries" with the todos "Milk" and "Bread", bob@example.com is registered, and each logs in through the login form
  - **When** ann submits Groceries' share dialog with bob@example.com
  - **Then** Groceries' "Shared with" section shows bob@example.com, bob's app shows Groceries under "Shared with me" with ann@example.com, and opening it shows Milk and Bread with no control that changes the list

- **S02 [OC01] A second recipient is kept beside the first**
  - **Given** Groceries is shared with bob
  - **When** ann shares it with carol@example.com
  - **Then** "Shared with" shows both bob@example.com and carol@example.com, and both of them find Groceries under "Shared with me"

- **S03 [OC01] The owner keeps full control of a shared list**
  - **Given** Groceries is shared with bob
  - **When** ann opens Groceries
  - **Then** she sees the quick-add field, completion checkboxes, todo edit, delete and drag controls, list edit and delete controls, the share dialog's trigger and the "Shared with" section, as on an unshared list

- **S04 [OC02] "Shared with me" lists each shared list with its owner and open count, by name**
  - **Given** bob is a recipient of ann's "Zoo trip" (colour #10b981, two incomplete todos and one completed) and of dave@example.com's "Apples"
  - **When** bob loads the app
  - **Then** a "Shared with me" section below his own lists shows "Apples" then "Zoo trip", each with its colour, its owner's email and its incomplete-todo count (2 for Zoo trip)

- **S05 [OC02] The recipient reads every todo detail, read-only, in the owner's order**
  - **Given** Groceries, shared with bob, holds in ann's order a high-priority todo with a note due yesterday, a todo due today, and a completed todo
  - **When** bob opens Groceries from the sidebar (the list fragment) and at its URL (the full page)
  - **Then** both show the three todos in ann's order with title, note, due date, priority, completion state and the overdue and due-today styling, and neither shows a quick-add field, completion checkbox, todo edit, delete or drag control, list edit or delete control, share dialog trigger or "Shared with" section

- **S06 [OC02] The recipient sees the owner's latest changes on the next load**
  - **Given** bob has opened Groceries
  - **When** ann renames it "Weekly shop", recolours it #ef4444 and adds the todo "Eggs"
  - **Then** bob's next app load and next open of the list show "Weekly shop" in #ef4444 with Eggs

- **S07 [OC02] No "Shared with me" section when nothing is shared with the user**
  - **Given** carol owns "Work" and no list is shared with her
  - **When** she loads the app
  - **Then** no "Shared with me" section appears

- **S08 [OC02] A recipient with no lists of their own**
  - **Given** bob owns no lists and Groceries is shared with him
  - **When** bob loads `/app`
  - **Then** he gets the existing empty state, not a redirect to the shared list, with Groceries under "Shared with me"

- **S09 [OC02] The sidebar list endpoint stays owner-only**
  - **Given** bob owns "Bob's list" and Groceries is shared with him
  - **When** bob requests `GET /api/lists`
  - **Then** the response holds "Bob's list" and not Groceries

- **S10 [OC03] A stranger can neither see nor share the list**
  - **Given** eve@example.com is registered and Groceries is not shared with her
  - **When** eve requests Groceries' list fragment and its page URL, and submits a share for Groceries with carol@example.com
  - **Then** the fragment and the share answer 404 as a missing list does, the page redirects to `/app`, and no share is recorded

- **S11 [OC03] A recipient cannot share the list onward**
  - **Given** Groceries is shared with bob
  - **When** bob submits a share for Groceries with carol@example.com
  - **Then** the share is refused with 403 and carol gets no share

- **S12 [OC04] Shared list text shows as literal text to the recipient**
  - **Given** ann's list shared with bob is named `<script>alert(1)</script>`, described `"><img src=x onerror=alert(1)>`, and holds a todo titled `'); alert(1); //` with the note `<b>bold</b>`
  - **When** bob loads the app and opens the list as fragment and as page
  - **Then** the sidebar and the list view show each string as literal text: HTML-escaped, and inside no event-handler attribute, script element or `style` attribute

- **S13 [OC04] A list colour that is not `#RRGGBB` is refused on create and on edit**
  - **Given** ann owns "Groceries" coloured #3b82f6
  - **When** she creates a list, or edits Groceries, with the colour `red;background:url(x)`, `#12345` or `#gggggg`
  - **Then** the app shows "Color must be a hex value like #3b82f6" the way it shows list name errors, no list is created and Groceries keeps #3b82f6, while a colour such as #A1b2C3 is accepted

- **S14 [OC02] [runtime] The list page stays fast with shared lists**
  - **Given** bob owns 20 lists and 20 lists of other owners are shared with him, each with a few todos
  - **When** he loads `/app/lists/{list_id}` for one of his own lists, locally
  - **Then** the page renders in under 300 ms


## Structural Criteria

- **SC01** The access function's contract, which stories S02 and S03 consume: given one list id, a user and a required level of owner or viewer (no default), it returns the list and the level held (owner or viewer); a recipient where owner is required is refused with 403, a stranger or an unknown list id with 404; a refusal is one custom exception that an app-level handler renders as `partials/error.html` with that status for `/api/` requests and as a redirect to `/app` for page routes. ASSUMPTION: the refusal carries its kind (no access or view only), its status is derived from the kind in one place, and a consumer may raise the no-access kind itself (story S02's unknown todo id and its list reorder, which tells the two kinds apart per id) – story S02 needing another shape would change it.
- **SC02** The list fragment, the list page and the share action take every access decision for their list from the access function: none filters a single list on the owner column or sets a refusal status itself.
- **SC03** At most one share exists per (list, recipient), and deleting a list or a user through the ORM deletes its shares.


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – the share record
- A new access module under `src/app/core/` and its refusal handler in `src/app/main.py`
- `src/app/routes/todo_lists.py` – list fragment, share action, colour checks on create and update
- `src/app/routes/pages.py` – `/app` and `/app/lists/{list_id}`
- `src/app/templates/app.html`, `partials/todo_list_content.html`, `partials/todo_item.html`, and new partials for "Shared with" and "Shared with me"
- `tests/test_models.py`, `tests/test_access.py` (new), `tests/test_sharing.py` (new), `tests/test_todo_lists.py`
- `tests/conftest.py` – helpers that create a user by email, switch the logged-in user and record a share. ASSUMPTION: this story owns these shared test helpers, and stories S02 and S03 consume them without editing `tests/conftest.py` – keeping each story's fixtures in its own test module instead would change it.
- `docs/ARCHITECTURE.md` – the rows this story makes stale (handlers, ORM models, the share record, the access module). ASSUMPTION: this story updates them, story S02 edits only the two lines naming `_verify_list_access`, and story S03 leaves the file alone – story S03 documenting revoke there would need an edge to story S02.

### What We're NOT Doing
- Refusing an unknown, own, already shared, blank or invalid email with the PRD's messages, revoke, the empty "Shared with" state, and list deletion removing shares as a route behaviour – story S03 owns them. ASSUMPTION: this story's share action records a share only for another registered user's exact email and records nothing for any other email, whatever it shows – story S03 landing first, or the plan moving those refusals here, would change it.
- Routing item changes, the single-item read, search, and list update, delete and reorder through the access function, replacing `_verify_list_access`, and the todo routes' 403-to-404 change for strangers (`tests/test_todos.py#TestTodoAccess`) – story S02. ASSUMPTION: the recipient's list view renders the search box, which answers recipients only once story S02 routes search through the access function – the plan requiring each story to ship alone would change it (then route search here).
- Removing the inline `onclick` handlers on the owner's own controls (GAP-D03 for self-only data) – FR2 requires literal text on what a recipient sees, and a viewer's pages render none of those controls.
- A render-time guard for colours saved before this change. ASSUMPTION: no stored list holds a colour other than `#RRGGBB` (the seed's are valid) – a pilot `todo.db` holding one would change it.
- Showing recipients who else a list is shared with. ASSUMPTION: the "Shared with" section and the share trigger render for the owner only, as FR4 describes them "on a list they own" – a requirement that recipients see co-recipients would change it.
- Case-insensitive email matching – FR1 keeps the exact lookup login uses (GAP-D07 stays).
- Changing the empty-list copy "No todos yet. Add your first task above!" (`src/app/templates/partials/todos_list.html`) that a recipient sees on an empty shared list. ASSUMPTION: the copy stays as it is – a requirement for viewer-specific copy would change it.
- Recreating `todo.db`. ASSUMPTION: ADR-001 governs – `create_all` adds the share table to an existing database, and the PRD's "requires recreating `todo.db`" is stricter than needed – a failing start on an existing `todo.db` would change it.
- A browser check by a person inside the run. ASSUMPTION: no acceptance criterion assigns a person a check; Enter-submit, dialog and alert visibility, the swap target and "Shared with me" staying out of the Sortable form close on markup evidence, and a visual look happens after the run, in review – a requirement for a browser check would change it.


## Architecture Decision

**Approach**: ADR-001's share table and single access function, with ADR-002's refusals raised as its custom exception; the list fragment and list page pass the level held to the existing templates, which omit every change control for a viewer, and "Shared with me" is its own query rendered as a new sidebar section. See ADR: `docs/adrs/ADR-001-shared-list-access-model.md`
**Why this over the floor**: the floor – each route's inline owner filter widened in place – is ADR-001's rejected alternative 5; the plan's shared decision requires one place that decides owner, viewer or none.


## Constraints & Gotchas

- **Constraint**: `#sidebar-lists` is the Sortable reorder form; `POST /api/lists/reorder` and `GET /api/lists` replace its contents with `partials/sidebar_lists.html` – Workaround: render "Shared with me" outside that form, so its entries are never posted in a reorder, made draggable, or wiped by the first reorder.
- **Constraint**: the todo routes render `partials/todo_item.html` and `todo_item_with_oob.html` with no access level in context until story S02 rewires them – Workaround: an absent access level renders the owner's controls; only an explicit viewer level hides them.
- **Constraint**: one `TestClient` holds one cookie jar – Workaround: switch users by logging in again or setting `session_id` (`tests/test_todos.py#TestTodoAccess`); scenario S01's test logs both users in through `/auth/login`.


## Implementation Plan

### Implementation Tasks

- **TI01** The share record exists as ADR-001's Implementation Notes specify.
  - Pattern: `src/app/database.py#TodoList` (relationship cascades).
  - **Verify**: `tests/test_models.py#TestListShare` – a second share for the same (list, recipient) raises an integrity error; deleting the list, and separately the recipient user, through the session leaves no share row.
  - **SATISFIES**: SC03

- **TI02** One access function decides owner, viewer or none for a single list, and an app-level handler renders its refusal.
  - Pattern: `src/app/main.py#unauthorized_handler` for branching on `/api/` versus page paths.
  - **Verify**: `tests/test_access.py#TestAccessFunction` – every row of SC01: owner, recipient, stranger and unknown id against required owner and required viewer, asserting the list and level returned or the refusal's status; the handler answers an `/api/` path with the error partial and that status, and a page path with a redirect to `/app`.
  - **SATISFIES**: SC01

- **TI03** The list fragment (`GET /api/lists/{list_id}`) and the list page (`GET /app/lists/{list_id}`) admit owner and recipient through the access function at viewer level, and render read-only for a viewer and unchanged for the owner.
  - Depends on TI01, TI02.
  - ASSUMPTION: the recipient's view keeps the search input (FR2's search), and this task's Verify also asserts it present for bob – a requirement to hide search from recipients would change it.
  - **Verify**: `tests/test_sharing.py#TestRecipientView` – S05 on both entry points, each absent control checked by its markup (the quick-add form, `sl-checkbox`, todo edit, delete and drag classes, list edit and delete, share trigger, "Shared with"); S03's controls present for ann on the same shared list; S06's new name, colour and todo on bob's next fragment and page; S10's fragment 404 and page redirect for eve.
  - **SATISFIES**: S03, S05, S06, S10

- **TI04** The owner's list view carries a share dialog with one email field, submitted with Enter, and a "Shared with" section listing each recipient's email; the share form targets that section's root element and the share dialog closes on every successful response, as the add-list and edit dialogs do; the share action checks owner level through the access function, records the share, and returns the re-rendered section.
  - Patterns: the add-list dialog in `src/app/templates/app.html`; the quick-add form in `src/app/templates/partials/todo_list_content.html` for Enter submission.
  - ASSUMPTION: the "Shared with" section's root element, which the share form targets, is always rendered for the owner, also with no recipients; only its heading and rows are conditional – story S03 needing another target would change it.
  - **Verify**: `tests/test_sharing.py#TestShareAction` – S02's two emails in the returned section and Groceries in both recipients' "Shared with me"; S10's share 404 for eve and S11's 403 for bob, each with the share count unchanged; ann's page holds one share form with a single email field and bob's view of the list none; with the access function patched to refuse every call, the list fragment, the list page and the share action refuse ann too (SC02).
  - **SATISFIES**: S02, S10, S11, SC02

- **TI05** `/app` and `/app/lists/{list_id}` render a "Shared with me" section below the user's own lists, from its own query, ordered by list name, each entry showing name, colour, owner email and incomplete-todo count and opening the list's fragment and URL; it is absent when nothing is shared, and `/app` with only shared lists shows the empty state.
  - Depends on TI01.
  - ASSUMPTION: "ordered by list name" is a plain `ORDER BY name` (SQLite's binary collation, so capitals sort first) – a requirement for case-insensitive order would change it.
  - **Verify**: `tests/test_sharing.py#TestSharedWithMe` – S04's order and fields, S07's absence, S08's empty state with no redirect, S09's `GET /api/lists` body; the section sits outside `#sidebar-lists` in the page markup.
  - **SATISFIES**: S04, S07, S08, S09

- **TI06** Every page and fragment a recipient sees renders shared list and todo text only as escaped text.
  - Depends on TI03, TI05.
  - **Verify**: `tests/test_sharing.py#test_shared_text_is_literal_for_recipient` – with S12's payloads, bob's app page, list fragment and list page each contain every payload only HTML-escaped, and no event-handler attribute, `<script>` element or `style` attribute in them contains any part of a payload.
  - **SATISFIES**: S12

- **TI07** Creating and editing a list refuse a colour that is not `#RRGGBB`.
  - Pattern: the name checks in `src/app/routes/todo_lists.py#create_list`; the message is the PRD's literal.
  - **Verify**: `tests/test_todo_lists.py#TestListColorValidation` – each of S13's three bad colours on create (message shown, no list created) and on edit (message shown, colour unchanged in the database), and #A1b2C3 saved on both.
  - **SATISFIES**: S13

- **TI08** The share-then-read path works end to end with no test double.
  - Depends on TI03, TI04, TI05.
  - **Verify**: `tests/test_sharing.py#test_share_then_read_end_to_end` – both users log in through `POST /auth/login`; ann's list page renders the share form whose target the test then posts bob's email to; S01's "Shared with", "Shared with me" and read-only list are asserted from the real responses.
  - **SATISFIES**: S01

- **TI09** The list page with 20 own and 20 shared lists renders within the PRD's performance threshold.
  - Depends on TI05.
  - **Verify**: `tests/test_sharing.py#test_list_page_fast_with_shared_lists` – S14's data seeded, `GET /app/lists/{list_id}` timed in process and asserted under 300 ms.
  - **SATISFIES**: S14
