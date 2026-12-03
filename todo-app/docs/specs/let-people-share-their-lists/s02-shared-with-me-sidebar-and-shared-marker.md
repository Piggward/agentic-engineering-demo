# Shared with me sidebar and shared marker

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S02

## Feature Overview and Goal

**Intent**: A Recipient has no way to find a list shared with them except its URL, and an Owner cannot tell which of their lists other people can see, so sharing only works once both can find the shared list in the sidebar.

**Expected Outcomes**:

- [OC01] A Recipient finds every list shared with them in a "Shared with me" sidebar section below their own lists, with each list's Owner email and Incomplete count, and opens it from there.
- [OC02] The section and its Incomplete counts stay correct on every response that renders the sidebar or a count, and never change the User's own list order.
- [OC03] `/app` opens a shared list only when the User owns no list.
- [OC04] An Owner sees which of their lists have a Recipient, in the sidebar and the list header, as the shares stand at that render.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr4-shared-with-me-sidebar-section` – the section's contents, order, empty rule, drag rule and auto-select rule.
- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-by-email` – the Owner's "shared" marker criterion.
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – Performance row: one query for own lists, one for shared lists, no per-list query beyond the Incomplete count.
- `docs/adrs/ADR-001-list-share-storage.md#implementation-notes` – the shared-lists query joins `users` for the Owner email.
- `docs/adrs/ADR-002-list-access-helper.md#decision` – own-list queries keep filtering on `TodoList.user_id`; shared lists come from their own query.

Story S01 provides `ListShare` with `TodoList.shares`, `get_accessible_list` in `src/app/core/deps.py`, Recipient access to the list page and every Task action, the Recipient header ("Shared by <Owner email>"), the `partner` and `shared_list` fixtures, and `tests/test_sharing.py`.


## Acceptance Scenarios

- **S01 [OC01] Recipient sees the Shared with me section**
  - **Given** `partner@example.com` owns "Work"; Owner `test@example.com` shares "Groceries" (Tasks "Bread" and "Eggs", "Eggs" completed) with the partner; `third@example.com` shares "chores" (no Tasks) with the partner
  - **When** the partner opens `/app/lists/{id}` of "Work"
  - **Then** the sidebar shows "Work" under My Lists, and below it a "Shared with me" section listing "chores" (Incomplete count 0, `third@example.com`) then "Groceries" (Incomplete count 1, `test@example.com`), each with its list color
  - ASSUMPTION: name order ignores letter case ("chores" before "Groceries") – a requirement for stored-value order would sort on `TodoList.name` alone and swap this scenario's order.

- **S02 [OC01] No section without a share**
  - **Given** the partner owns "Work" and has no share, either never shared or after the Owner deleted the only list shared with them
  - **When** the partner opens `/app/lists/{id}` of "Work", or the Owner opens any of their own lists
  - **Then** the page has no "Shared with me" section

- **S03 [OC01] Recipient opens a shared entry as the Active list**
  - **Given** the setup of scenario S01
  - **When** the partner selects the "Groceries" entry, or opens `/app/lists/{id}` of "Groceries"
  - **Then** "Groceries" loads into the main area at URL `/app/lists/{id}` and its "Shared with me" entry is highlighted as the Active list, "Work" not

- **S04 [OC02] Task actions keep shared counts correct**
  - **Given** the setup of scenario S01, with the partner on the "Groceries" page
  - **When** the partner quick-adds "Milk", then completes "Bread"
  - **Then** each response updates the "Groceries" entry's Incomplete count in the partner's sidebar (2, then 1), and the Owner's next page load shows 1 on their own "Groceries" entry

- **S05 [OC02] Sidebar re-renders keep the section**
  - **Given** the setup of scenario S01, and the partner also owns "Home"
  - **When** the partner reorders their own lists to "Home", "Work", or loads the sidebar fragment through `GET /api/lists`
  - **Then** the response renders "Home" and "Work" in that order and the "Shared with me" section with both entries, their Owner emails and Incomplete counts

- **S06 [OC02] Reordering touches only the User's own lists**
  - **Given** the partner owns "Work" (position 0) and "Home" (position 1), and "Groceries" (the Owner's, position 0) is shared with the partner
  - **When** the partner's reorder request lists "Groceries", "Home", "Work"
  - **Then** "Home" sorts before "Work" for the partner, and "Groceries" keeps position 0 and its place in the Owner's sidebar

- **S07 [OC03] /app picks an own list first**
  - **Given** "chores" and "Groceries" are shared with the partner
  - **When** the partner opens `/app` owning no list, then again after creating "Work"
  - **Then** the first request redirects to `/app/lists/{id}` of "chores" (the first "Shared with me" entry), the second to "Work"

- **S08 [OC04] Owner sees the shared marker**
  - **Given** the Owner owns "Groceries", shared with the partner, and "Work", shared with no one
  - **When** the Owner opens `/app/lists/{id}` of "Groceries", then of "Work"
  - **Then** the "Groceries" sidebar entry and the "Groceries" header carry the "shared" marker, the "Work" entry and header do not, and the partner's render of "Groceries" (entry and header) carries no marker

- **S09 [OC04] The marker follows the current shares**
  - **Given** "Work" is shared with no one
  - **When** the Owner shares "Work" with the partner through the share action and reloads, then the share is deleted (as story S03's remove and leave will) and the Owner reloads again
  - **Then** the marker shows on the "Work" entry and header after the first reload and on neither after the second

- **S10 [OC01] [runtime] Partner finds the list after the Owner shares it**
  - **Given** Owner and partner are registered, the partner owns no list, and each logs in through `POST /auth/login`
  - **When** the Owner creates "Groceries" and shares it with the partner through the share action, and the partner opens `/app`
  - **Then** the partner lands on "Groceries" with "Groceries" listed under "Shared with me" with `test@example.com`, and the Owner's next page load shows the marker on "Groceries"


## Structural Criteria

- **SC01** No sidebar render runs a per-list query for the shared marker, the Owner email or the section beyond the existing Incomplete count: adding one own list that has a share, or one shared list, to a User's sidebar raises the SQL statement count of `GET /api/lists` and of `/app/lists/{id}` by at most 1.
- **SC02** Shared entries render outside the `#sidebar-lists` form (the SortableJS container and reorder form) and carry no drag handle, no `list_id` input and no Edit or Delete button.
- **SC03** The own-lists sidebar query lives in one helper: `.order_by(TodoList.position)` on `TodoList` appears nowhere in `src/app/routes/`.


## Scope & Boundaries

### Work Areas
- `src/app/core/deps.py` – `get_own_lists`, `get_shared_lists`.
- `src/app/routes/pages.py` – both pages pass shared lists; `/app` auto-select.
- `src/app/routes/todo_lists.py` – `get_lists` and `reorder_lists` pass shared lists; `update_list`'s unused `lists` query removed.
- `src/app/templates/app.html`, `partials/sidebar_lists.html`, new `partials/shared_lists.html` and `partials/shared_list_item.html` – the section.
- `src/app/templates/partials/todo_list_item.html`, `partials/todo_list_content.html`, `src/app/static/css/styles.css` – the marker and section styles.
- `tests/test_sharing.py`, `tests/test_integration.py`.

### What We're NOT Doing
- Removing a Recipient and Leave – story S03; scenario S09 deletes the `ListShare` row directly to prove the marker is derived.
- Reordering shared entries, or a per-User order for them – PRD Out of Scope.
- A marker on the Recipient's entry or header – PRD Scope: "Shared by <Owner email>" and the section are the Recipient's marker.
- Updating the marker in the Owner's open page right after the share action – the share action returns story S01's Recipient fragment only.
  ASSUMPTION: the marker appears on the Owner's next render of the sidebar or header – a requirement to show it at once would add an out-of-band marker swap to the share action response.
- Changing the "No lists yet" placeholder for a Recipient who owns no list – it describes own lists, and the section sits below it.
  ASSUMPTION: the placeholder stays as is beside a non-empty "Shared with me" section – a design review asking to hide or reword it would change `sidebar_lists.html` and `app.html`.
- Removing the per-list lazy load behind the Incomplete count – the NFR allows it.
- Recording the completer – story S04.


## Architecture Decision

**Approach**: `get_shared_lists(db, user_id)` beside `get_accessible_list` in `core/deps.py` returns the lists shared with the User in one query, joined to `ListShare` (filter on the Recipient) and to the Owner `User` with `contains_eager(TodoList.user)`, ordered by `func.lower(TodoList.name)`; `get_own_lists(db, user_id)` replaces the four copies of the own-lists query and loads `TodoList.shares` with `selectinload`, so the marker reads `list.shares` without a per-list query. The section is `partials/shared_lists.html` (root `id="shared-lists"`), rendered in `app.html` directly after the `#sidebar-lists` form and appended by `sidebar_lists.html` as an out-of-band swap; its entries are `partials/shared_list_item.html`, reusing the `list-item` class, the `list-{id}` and `list-{id}-count` ids and the own entry's `hx-get` / `hx-push-url` load, so the active highlight in `static/js/app.js` and the Task actions' count swaps reach them with no new JS.
**Why this over the floor**: the floor, rendering shared lists through `todo_list_item.html` inside the existing `#sidebar-lists` loop, puts them in the SortableJS container and the reorder form (FR4: "shared entries shall not be draggable") and gives them Edit and Delete (FR3).
ASSUMPTION: `selectinload`'s one batched statement for all own lists counts within the NFR's "one query for own lists", since it adds no per-list query – a strict one-statement reading would need an `exists()` column on the own-lists query instead.
ASSUMPTION: the marker is an element with class `shared-marker` and visible or accessible label "Shared" (for example a `people` icon) – a design contract fixing other copy or form would change only the two templates.


## Constraints & Gotchas

- **Constraint**: an out-of-band swap needs its target in the page – Workaround: `#shared-lists` is always rendered, empty (no heading, no entries) when the User has no share, which is how scenario S02's "no section" reads.
- **Constraint**: an own entry and a shared entry share the `list-{id}` id scheme – Workaround: none needed; a list is never both own and shared for one User, since story S01's share action refuses the Owner's own email.
- **Constraint**: one `TestClient` holds one cookie jar – Workaround: act as the partner by setting `client.cookies` `session_id`, as `tests/test_todos.py#TestTodoAccess` does.


## Implementation Plan

### Implementation Tasks

- **TI01** `get_own_lists` and `get_shared_lists` exist in `core/deps.py`, and every own-lists sidebar query (`app_page`, `app_list_page`, `get_lists`, `reorder_lists`) uses `get_own_lists`
  - `update_list`'s `lists` query is unused; delete it.
  - **Verify**: `cmd: test -z "$(git grep -n -e "order_by(TodoList.position)" -- src/app/routes)" && uv run pytest tests/test_sharing.py::TestSidebarQueries -q` – the query sits only in the helper; tests assert `get_shared_lists` returns only lists shared with that User (not own lists, not another User's shares) in case-insensitive name order, and that reading each result's `user.email` and each `get_own_lists` result's `shares` runs no further statement
  - **SATISFIES**: SC03, SC01

- **TI02** Both pages render the "Shared with me" section below the `#sidebar-lists` form, hidden when empty, with the Active list highlighted
  - Style the heading like `.sidebar-header h2` and the Owner email like `.list-description`, from the `--color-*` properties.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestSharedWithMe -q` – one test per scenario S01–S03: entry names in order, each entry's Owner email, color and `id="list-{id}-count"` Incomplete count; no "Shared with me" text for the partner without shares (deleted list included) or for the Owner; the "Groceries" entry has class `active` on its page, loads `/api/lists/{id}` with push URL `/app/lists/{id}`, and the partner's `GET /api/lists/{id}` answers 200; `id="shared-lists"` comes after the `#sidebar-lists` form's closing tag, and the entry markup has no `drag-handle`, `name="list_id"`, `edit-list-btn` or `delete-list-btn`
  - **SATISFIES**: S01, S02, S03, SC02

- **TI03** A Recipient's Task actions update the shared entry's Incomplete count
  - Depends on TI02.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestSharedCounts -q` – the partner's quick-add and toggle responses carry `id="list-{id}-count"` out-of-band with 2, then 1, the partner's page renders that id inside `#shared-lists`, and the Owner's page shows 1 on "Groceries"
  - **SATISFIES**: S04

- **TI04** `GET /api/lists` and `reorder_lists` render the section through `sidebar_lists.html` as an out-of-band swap of `#shared-lists`, and reorder leaves other Users' lists alone
  - Depends on TI01 and TI02.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestSidebarResponses -q` – both responses hold "Home" before "Work" and `id="shared-lists"` with `hx-swap-oob`, both entries, Owner emails and counts; after a reorder listing "Groceries", "Home", "Work", the partner's "Home" has a lower position than "Work" and "Groceries" keeps position 0
  - **SATISFIES**: S05, S06
  ASSUMPTION: `update_list` keeps returning only the edited `todo_list_item.html`, because editing an own list cannot change the "Shared with me" section or any count in it; create and delete reload the page through `HX-Redirect` – reading FR4 criterion 5 as requiring the section's bytes in every listed response would add the `#shared-lists` out-of-band swap to `update_list` too.

- **TI05** `/app` redirects to the User's first own list, else to the first "Shared with me" entry, else renders the empty state
  - Depends on TI01.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestAutoSelect -q` – the partner owning none redirects to "chores"; after "Work" is created, to "Work"; a User with neither gets 200 with "Select a list to get started"
  - **SATISFIES**: S07

- **TI06** The Owner's sidebar entry (`todo_list_item.html`) and header (`todo_list_content.html`'s Owner branch) carry the `shared-marker` while the list has a share
  - Depends on TI01.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestSharedMarker -q` – `shared-marker` sits in the "Groceries" entry and header and not in "Work"'s, is absent from the partner's render of "Groceries", appears on "Work" after the share action, and is gone after `db_session.delete` of that share and a reload
  - **SATISFIES**: S08, S09

- **TI07** Sidebar renders add no per-list query for the marker, the Owner email or the section
  - Depends on TI02, TI04 and TI06.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestSidebarQueryCount -q` – a `before_cursor_execute` listener on `db_session.get_bind()` counts statements of `GET /api/lists` and the partner's `/app/lists/{id}`; adding one shared own list, or one list shared with the partner, raises each count by at most 1
  - **SATISFIES**: SC01

- **TI08** The journey of scenario S10 passes end to end
  - Depends on TI02, TI05 and TI06.
  - **Verify**: `cmd: uv run pytest tests/test_integration.py::TestUserJourneys::test_recipient_finds_shared_list_in_sidebar -q` – both Users log in through `POST /auth/login`, the share goes through the share action, the partner's `/app` follows to "Groceries" with the section and `test@example.com`, and the Owner's page has `shared-marker`
  - **SATISFIES**: S10


## Implementation Observations

- TI01's sub-bullet ("`update_list`'s `lists` query is unused; delete it") was already true at HEAD 967a3e0: `update_list` held no such query, so nothing was deleted.
- Tidy: `routes/pages.py` no longer imports `TodoList`, unused after `get_own_lists` replaced its two own-lists queries.
- Tests were written test-first, directly to the project's Tests conventions (`CLAUDE.md` Conventions), not through the `andthen:testing` skill. Falsifiability checked by mutation: case-sensitive `order_by(TodoList.name)` fails 4 tests, removing `selectinload(TodoList.shares)` fails 2, removing `contains_eager(TodoList.user)` fails 1, dropping the out-of-band `#shared-lists` from `sidebar_lists.html` fails 4.
- NOTICED BUT NOT TOUCHING (review F1, LOW, Routing: Note): `src/app/core/deps.py` `get_shared_lists` orders on `func.lower(TodoList.name)` with no tiebreak, so two shared lists named "Work" and "work" may swap between renders. Fix: add `TodoList.name, TodoList.id` as secondary keys. The PRD's "sorted by list name" does not settle the tiebreak.
- NOTICED BUT NOT TOUCHING (review F2 and visual P3-2, LOW, Routing: Note): `src/app/static/css/styles.css`. `.sidebar-lists { flex: 1 }` pins `#shared-lists` to the bottom of the sidebar (about 400px gap below one own list at 1280x800), and with more shared entries than fit, `.sidebar { overflow: hidden }` clips them with no scroll. Fixing it means deciding whether the section follows own entries directly, plus a visual recapture. `docs/PRODUCT.md` Proportionality ("a few lists each") keeps it LOW.
- NOTICED BUT NOT TOUCHING (visual P3-1, Routing: Note): the "Shared with me" heading starts at x≈12 and "My Lists" at x≈20. Give `.shared-lists-header` the horizontal padding of `.sidebar-header`.
- NOTICED BUT NOT TOUCHING (visual, existing behavior before S02): in dark theme the active own entry keeps a pale `#dbeafe` background (`.list-item.active`), so its muted description has low contrast.
- Visual validation: pass on 4 screens (partner sidebar, shared entry active, Owner marker on Groceries and not Work, dark theme) at 1280x800 in Edge via Playwright, captured from a throwaway app copy. No P1 or P2. Not judged: other viewports, dark-theme active shared entry.
- Reviewed: fresh reviewer, `andthen:review --quick --fix` (code lens and Critic) against this FIS, plus a fresh `andthen:visual-validation` reviewer. Code review: 0 Fix findings, 2 LOW Notes (F1, F2), nothing applied, `uv run pytest -q` 121 passed. Visual: pass with 2 P3 Notes. Open: F1, F2/P3-2, P3-1, all above.
