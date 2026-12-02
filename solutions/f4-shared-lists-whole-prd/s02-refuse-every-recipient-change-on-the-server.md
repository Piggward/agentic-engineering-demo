**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S02

## Feature Overview and Goal

**Intent**: An owner can share a list knowing the recipient only follows it: the server, not hidden controls, keeps every change in the owner's hands and keeps everyone else out.

**Expected Outcomes**:

- [OC01] A recipient searches a shared list and opens a single todo in it, read-only.
- [OC02] Every change a recipient attempts to a shared list or its todos is refused by the server, and the data stays as it was.
- [OC03] A stranger learns nothing about a list or its todos from any list or todo route.
- [OC04] The owner's use of a shared list is unchanged on every route.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr3-read-only-access-for-recipients` – binding constraint: every recipient change refused with data unchanged, strangers answered as a missing list, the single-item read, owner access unchanged
- `docs/specs/let-people-share-their-lists/prd.md#fr2-lists-shared-with-me` – the recipient's search filters by title as for own lists
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – binding constraint: 100 % of mutating list and todo routes refuse a recipient, each covered by a test; same response as a missing list for strangers
- `docs/adrs/ADR-001-shared-list-access-model.md#decision` – the access function this story routes through, and its Implementation Notes on replacing `_verify_list_access` and the route × access-level matrix
- `docs/adrs/ADR-002-recipient-refusal-status-codes.md#decision` – 403 for a recipient's refused change, 404 for no access
- `docs/specs/let-people-share-their-lists/s01-share-a-list-and-read-it-as-its-recipient.md` – story S01's access function contract (its SC01) and its read-only todo rendering for an explicit viewer level (its *Constraints & Gotchas*)


## Acceptance Scenarios

Shared fixture for every scenario: ann@example.com owns "Groceries" (colour #3b82f6) holding, in this order, "Milk", "Bread" and "Oat milk", shared with bob@example.com; bob owns "Bob A" (position 0) and "Bob B" (position 1); eve@example.com is a stranger to Groceries and owns "Eve A" and "Eve B".

- **S01 [OC01] A recipient searches a shared list**
  - **Given** the shared fixture
  - **When** bob searches Groceries for "milk"
  - **Then** he gets Milk and Oat milk in ann's order, without Bread, and neither row has a completion checkbox, edit, delete or drag control

- **S02 [OC01] A recipient reads one todo of a shared list**
  - **Given** the shared fixture
  - **When** bob requests Milk singly (`GET /api/todos/{todo_id}`)
  - **Then** he gets Milk's row with its title, note, due date, priority and completion state, and no completion checkbox, edit, delete or drag control

- **S03 [OC02] Every todo change by a recipient is refused and changes nothing**
  - **Given** the shared fixture
  - **When** bob adds "Eggs" to Groceries, renames Milk "Hacked", toggles Milk, deletes Bread, and moves Oat milk to the top, each as its own request
  - **Then** each answers 403, and Groceries still holds Milk, Bread and Oat milk in that order with their titles and completion states unchanged

- **S04 [OC02] Every list change by a recipient is refused and changes nothing**
  - **Given** the shared fixture
  - **When** bob renames Groceries "Mine" with colour #ef4444, and separately deletes it
  - **Then** each answers 403, and Groceries keeps its name, colour, todos and share with bob

- **S05 [OC02] A list reorder carrying a shared list's id is refused**
  - **Given** the shared fixture
  - **When** bob posts a list reorder of Bob B, Groceries, Bob A
  - **Then** it answers 403, Bob A and Bob B keep positions 0 and 1, and Groceries keeps its position

- **S06 [OC02,OC03] A refused request is refused before its input is checked**
  - **Given** the shared fixture
  - **When** bob adds a todo with a blank title to Groceries and renames Groceries with the colour `red`, and eve sends the same two requests
  - **Then** bob gets 403 and eve gets 404 on both, never the "Title is required" or colour message, and nothing changes

- **S07 [OC03] A stranger gets a missing list on every list and todo route**
  - **Given** the shared fixture
  - **When** eve sends each of S03's and S04's changes, searches Groceries, and requests Milk singly
  - **Then** each answers 404 exactly as the same request does for an unknown list id or an unknown todo id (same status and body), and Groceries and its todos are unchanged

- **S08 [OC03] A stranger's list reorder skips the foreign id as today**
  - **Given** the shared fixture
  - **When** eve posts a list reorder of Eve B, Groceries, Eve A
  - **Then** it answers 200, Eve B and Eve A take positions 0 and 2 (each id's index in the request, Eve B first), and Groceries keeps its position, as for an id that does not exist

- **S09 [OC04] The owner's access to a shared list is unchanged on every route**
  - **Given** the shared fixture
  - **When** ann searches Groceries, requests Milk singly, adds "Eggs", renames Milk, toggles Milk, deletes Bread, moves Oat milk to the top, edits Groceries, reorders her lists, and deletes Groceries
  - **Then** each succeeds with the same response and effect as on an unshared list, and her single-todo and search rows keep their completion, edit, delete and drag controls


## Structural Criteria

- **SC01** Search, the single-todo read, the five todo changes, list update, list delete and list reorder take every access decision for their list from story S01's access function: none filters a single list on the owner column or sets a refusal status itself, and `_verify_list_access` no longer exists.


## Scope & Boundaries

### Work Areas
- `src/app/routes/todos.py` – search, single read, create, update, toggle, delete, reorder
- `src/app/routes/todo_lists.py` – list update, delete, reorder
- `docs/ARCHITECTURE.md` – the two lines naming `_verify_list_access`: the ownership line in § Key Constraints and the todo-routes row
- `tests/test_route_access.py` (new) – the route × access-level matrix
- `tests/test_todos.py#TestTodoAccess` – stranger answers move from 403 to 404 (ADR-002)

### What We're NOT Doing
- The list fragment, the list page and the share action – story S01 routes them and tests them; revoke and its refusals – story S03. The matrix covers this story's ten routes only. ASSUMPTION: the plan's "route by access-level test matrix for those routes" means this story's ten routes, with the routes stories S01 and S03 own proved in their own tests – a plan note asking for one matrix over every list and todo route would change it.
- Refusing a list reorder for an id the requester has no access to – ASSUMPTION: only a list the requester views refuses a reorder (the plan's answer); unknown and strangers' ids keep being skipped (RULE-D05 in `docs/requirements-discovered.md`), which is how reorder answers a missing list today and is what a stale sidebar after a deletion sends – a requirement that any foreign id refuses the whole reorder would change it.
- Changing `GET /api/lists` or creating a list – neither acts on one existing list; `GET /api/lists` stays owner-only per story S01's scenario S09.
- The `Referer`-derived active list in `reorder_lists` (GAP-D09) – it only highlights a sidebar entry; refusing on it would fail a valid reorder.
- An app-route enumeration that fails when a new list or todo route is missing from the matrix – story S03 adds revoke in parallel, so such a check would fail whichever story lands second.


## Architecture Decision

**Approach**: Each of the ten routes resolves its list (todo routes through the todo's `list_id`) and calls story S01's access function first – viewer level for search and the single read, owner level for every change – and passes the level held to the todo templates; list reorder checks each id at owner level before writing anything. See ADR: `docs/adrs/ADR-001-shared-list-access-model.md`
**Why this over the floor**: the floor – leaving the routes on their owner filters – already refuses recipients, but answers them as strangers (404 on list routes) and leaves strangers' todo 403 that reveals ids, against ADR-002, and cannot serve FR3's read-only single read and FR2's recipient search; the plan's shared decision rules out widening the filters in place.


## Constraints & Gotchas

- **Constraint**: an unknown todo id today answers 404 "Todo not found" from the route itself, while a stranger's todo will answer through the access function's refusal – Workaround: refuse an unknown todo id through the same no-access refusal, so S07's bodies match and no route sets a refusal status itself. ASSUMPTION: the five todo routes resolve a todo to its list in one helper, not five copies, and raise story S01's no-access refusal for an unknown todo id; if that helper lives in the access module, that module is a work area of this story – story S01's refusal not exposing its kind would change it. ASSUMPTION: the NFR's "same response as for a missing list" means the same status and body as an unknown id, so a todo id's existence is not readable from the error text – a ruling that only the status must match would change it.
- **Constraint**: create, update and list update validate their form before any write – Workaround: call the access function before the first validation in each route (S06). ASSUMPTION: a refused requester gets the refusal, never the route's own validation message (title, name, colour), since FR3 refuses "any change" and a validation alert would answer 200 – a requirement to validate first would change it. ASSUMPTION: FastAPI's 422 for a missing or mistyped form field, which runs before any route body for every id and reveals nothing about the list, stays as it is – a requirement to refuse those as well would change it.
- **Constraint**: one `TestClient` holds one cookie jar – Workaround: switch users by setting `session_id` from `create_session` (`tests/test_todos.py#TestTodoAccess`); build the shared fixture once as a test fixture with story S01's share record. ASSUMPTION: the fixture lives in `tests/test_route_access.py` and uses story S01's helpers in `tests/conftest.py`, which this story does not edit, because story S03 runs in parallel – story S01 not providing those helpers would change it.


## Implementation Plan

### Implementation Tasks

- **TI01** Search and the single-todo read admit owner and recipient at viewer level through the access function, and render rows read-only for a viewer.
  - Pass the level held to `partials/todos_list.html` / `partials/todo_item.html` the way story S01's list fragment does.
  - **Verify**: `tests/test_route_access.py#TestReadMatrix` – parametrized over the two routes × ann, bob, eve: S01's filtered rows and S02's row for bob, each absent control checked by its markup (`sl-checkbox`, `edit-todo-btn`, `delete-todo-btn`, `todo-drag-handle`); S09's controls present for ann; eve's 404 compared against an unknown list id (search) and an unknown todo id (single read).
  - **SATISFIES**: S01, S02, S07, S09

- **TI02** Todo create, update, toggle, delete and reorder require owner level through the access function before any validation, an unknown todo id is refused like a stranger's, and `_verify_list_access` is retired.
  - **Verify**: `cmd: uv run pytest tests/test_route_access.py::TestTodoWriteMatrix tests/test_todos.py::TestTodoAccess` – the matrix runs the five routes × ann, bob, eve on Groceries: S03's 403 for bob and S07's 404 for eve, each followed by a database check that titles, completion, positions and the todo count are unchanged, eve's status and body equal to the same request on an unknown todo id (create: unknown list id); S06's blank title for bob and eve; S09's effect for ann; `TestTodoAccess` asserts 404 for the stranger.
  - **SATISFIES**: S03, S06, S07, S09

- **TI03** List update and delete require owner level through the access function before any validation.
  - **Verify**: `tests/test_route_access.py#TestListWriteMatrix` – the two routes × ann, bob, eve: S04's 403 for bob with name, colour, todos and share unchanged in the database; S07's 404 for eve with the body of the same request on an unknown list id; S06's colour `red` for bob and eve; S09's rename and delete for ann.
  - **SATISFIES**: S04, S06, S07, S09

- **TI04** List reorder refuses with 403, before writing any position, a request carrying a list the requester only views, and skips ids they have no access to as today.
  - **Verify**: `tests/test_route_access.py#TestListReorder` – S05's 403 with every position unchanged; S08's 200 with eve's lists reordered and Groceries' position unchanged; S09's reorder for ann with Groceries among her ids; `tests/test_todo_lists.py#TestTodoLists::test_reorder_lists` still passes.
  - **SATISFIES**: S05, S08, S09

- **TI05** All ten routes take their access decision from the access function, and `docs/ARCHITECTURE.md` names it in place of `_verify_list_access` (§ Key Constraints and the todo-routes row).
  - Depends on TI01–TI04. Patch the function where each route module looks it up, not only where it is defined.
  - **Verify**: `cmd: uv run pytest tests/test_route_access.py::test_routes_take_access_from_access_function && test -z "$(git grep -n _verify_list_access -- src docs/ARCHITECTURE.md)"` – with the access function patched to refuse every call, each of the ten routes refuses ann on her own unshared list; no source file or the architecture doc names `_verify_list_access`.
  - **SATISFIES**: SC01
