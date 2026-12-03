# Share a list and work it as Recipient

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S01

## Feature Overview and Goal

**Intent**: Household partners keep one Todo List between them instead of relaying it outside the app or keeping drifting copies, so an Owner must be able to grant a partner access and the partner must be able to work its Tasks.

**Expected Outcomes**:

- [OC01] An Owner grants a registered User access to a list by email from one dialog and sees who has access.
- [OC02] A Recipient opens a shared list and runs every Task action the Owner can, and each sees the other's changes on their next page load.
- [OC03] List management stays with the Owner: a Recipient's update, delete or share request is refused and the list is unchanged.
- [OC04] A User who is neither Owner nor Recipient gets today's response on every list and Task route.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-by-email` – error copy, trim and exact-match rules for the share action.
- `docs/specs/let-people-share-their-lists/prd.md#fr2-recipient-access-to-shared-lists` – the Task actions a Recipient gets.
- `docs/specs/let-people-share-their-lists/prd.md#fr3-owner-only-list-management` – what stays Owner-only and the Recipient header.
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – Security rows: a test per route for strangers and for Recipient refusals.
- `docs/adrs/ADR-001-list-share-storage.md#decision` – `ListShare` shape; its Consequences list the delete and duplicate-insert traps.
- `docs/adrs/ADR-002-list-access-helper.md#decision` – `get_accessible_list` contract and which queries keep filtering on `TodoList.user_id`.


## Acceptance Scenarios

- **S01 [OC01] Owner shares a list with a registered User**
  - **Given** Owner `test@example.com` owns "Groceries" and `partner@example.com` is registered
  - **When** the Owner opens "Groceries", opens the Share dialog (one email field, one Share action) and submits `partner@example.com`
  - **Then** a share of "Groceries" with the partner is recorded, the response lists `partner@example.com` among the Recipients, and reloading the list page shows the partner in the Share dialog

- **S02 [OC01] Surrounding whitespace is ignored**
  - **Given** the setup of scenario S01
  - **When** the Owner submits `"  partner@example.com  "`
  - **Then** the share is recorded for `partner@example.com`

- **S03 [OC01] Unknown email is rejected**
  - **Given** no User is registered as `nobody@example.com`, and the partner is registered as `partner@example.com`
  - **When** the Owner submits `nobody@example.com`, or `Partner@Example.com`
  - **Then** each response shows "No user with that email" and no share is recorded

- **S04 [OC01] Owner cannot share with themself**
  - **When** the Owner submits their own email `test@example.com`
  - **Then** the response shows "You already own this list" and no share is recorded

- **S05 [OC01] A second share with the same User is rejected**
  - **Given** "Groceries" is already shared with the partner
  - **When** the Owner submits `partner@example.com` again
  - **Then** the response shows "Already shared with this user", one share remains, and the response is not a server error

- **S06 [OC01] Blank email is rejected**
  - **When** the Owner submits `"   "`
  - **Then** the response shows "Email is required" and no share is recorded

- **S07 [OC02] Recipient opens a shared list**
  - **Given** "Groceries" with Task "Bread" is shared with the partner
  - **When** the partner opens `/app/lists/{id}` of "Groceries", or loads it through `GET /api/lists/{id}`
  - **Then** the list and "Bread" render, the header reads "Shared by test@example.com", and the header has no Edit, Delete or Share button

- **S08 [OC02] Recipient runs every Task action**
  - **Given** "Groceries" with Tasks "Bread" and "Eggs" is shared with the partner
  - **When** the partner quick-adds "Milk", quick-adds a blank title, edits "Bread", completes "Eggs", reorders "Milk" to first, searches "mil", and deletes "Bread"
  - **Then** each gets the response the Owner gets for the same request ("Title is required" for the blank title included), and the stored Tasks reflect every change

- **S09 [OC02] [runtime] Both people work one list (walking skeleton)**
  - **Given** Owner and partner are registered and each logs in through `POST /auth/login`
  - **When** the Owner creates "Groceries" and shares it with the partner, the partner quick-adds "Milk", the Owner opens the list and completes "Milk", and the partner reopens the list
  - **Then** the Owner's page shows "Milk", and the partner's page shows "Milk" completed

- **S10 [OC03] Recipient cannot manage the list**
  - **Given** "Groceries" is shared with the partner, and `third@example.com` is registered
  - **When** the partner sends an update (new name "Mine"), a delete, or a share with `third@example.com` for "Groceries"
  - **Then** each answers 403, and the list's name, its existence and its shares are unchanged

- **S11 [OC03] Deleting a shared list ends its shares**
  - **Given** "Groceries" with one Task is shared with the partner
  - **When** the Owner deletes "Groceries"
  - **Then** the list, its Task and its share are gone, and the partner's `/app/lists/{id}` request redirects to `/app`

- **S12 [OC04] Strangers get today's responses on every route**
  - **Given** "Groceries" with one Task belongs to the Owner, and `stranger@example.com` has no share of it
  - **When** the stranger requests the list page, `GET`, `PUT` or `DELETE /api/lists/{id}`, the share action, Task search, quick-add into the list, and `GET`, `PUT`, toggle, `DELETE` or reorder of its Task
  - **Then** the list page redirects to `/app`, list routes and the share action answer 404, quick-add and search answer 404, the Task routes answer 403, and nothing is stored


## Structural Criteria

- **SC01** Every lookup of a list by id in `src/app/routes/` goes through `get_accessible_list`, except `reorder_lists`' update of the User's own positions, and `_verify_list_access` is gone.
- **SC02** `list_shares` enforces one share per (list, User) and is indexed on `user_id`, as ADR-001 fixes for the first release.
- **SC03** Every response of the share action is HTML (`text/html`), never JSON.
- **SC04** The Share button carries no inline `onclick`; `static/js/app.js` binds it, like `.edit-list-header-btn`.


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – `ListShare` and its relationships.
- `src/app/core/deps.py` – `get_accessible_list`.
- `src/app/routes/pages.py`, `routes/todo_lists.py`, `routes/todos.py` – access through the helper, Owner checks, the share action.
- `src/app/templates/partials/todo_list_content.html`, new `partials/share_recipients.html`, `static/js/app.js` – Owner and Recipient headers, Share dialog.
- `tests/conftest.py`, new `tests/test_sharing.py`, `tests/test_integration.py`.

### What We're NOT Doing
- The "Shared with me" sidebar section, `/app` auto-selecting a shared list, and the Owner's "shared" marker – story S02.
- Removing a Recipient, Leave, and a Remove action in the Recipient list – story S03, which adds them to this story's fragment.
- Recording the completer on toggle – story S04.
- Case-insensitive email matching – the PRD keeps RULE-D06's exact match.
- A seeded demo share – the PRD's Open Questions assumption keeps `seed_demo_data` unchanged.


## Architecture Decision

**Approach**: `ListShare` per ADR-001 and `get_accessible_list` per ADR-002. The share action is `POST /api/lists/{list_id}/shares` (form field `email`) in `routes/todo_lists.py`, returning `partials/share_recipients.html` (root `id="share-recipients"`), the one Recipient list fragment the plan's shared decision names; on a validation failure it renders the same fragment with `partials/error.html` above the Recipients, status 200. The Share dialog sits in `todo_list_content.html`'s Owner-only branch and includes that fragment, so it opens with the current Recipients from both the page and the `GET /api/lists/{id}` load.
**Why this over the floor**: the floor, an Edit-List-style dialog in `app.html` filled by JS from `data-*`, cannot show the current Recipients (FR1: the dialog shows "the current Recipients") without a new read route; ADR-002 settles the access floor.
ASSUMPTION: a validation error renders inside the Recipient list fragment rather than replacing it, and the dialog lives in the list content rather than `app.html` – story S03 or a design review preferring a separate error slot or a fetch-on-open route would change both.


## Constraints & Gotchas

- **Constraint**: one `TestClient` holds one cookie jar – Workaround: act as a second User by swapping `client.cookies` `session_id`, as `tests/test_todos.py#TestTodoAccess` does.
- **Constraint**: Task actions answer with out-of-band swaps of `list-{id}-count`, which a Recipient's sidebar lacks until story S02 – Workaround: none needed; the main swap still applies.
  ASSUMPTION: htmx 2.0.4 drops a missing out-of-band target and fires `htmx:oobErrorNoTarget` plus `htmx:error` (htmx 2.0.4 `dist/htmx.js` lines 1498-1500, 2980-2982), never `htmx:responseError`, which fires only on an error status and is the only event `app.js` toasts on, so the main swap applies and no toast shows – a toast seen on a Recipient's Task action in a browser would need the count partials guarded until story S02.


## Implementation Plan

### Implementation Tasks

- **TI01** `ListShare` exists with `TodoList.shares` and `User.shares` cascades per ADR-001
  - Fixtures `partner` (a second registered User) and `shared_list` (`test_list` shared with `partner`) land in `tests/conftest.py` for TI03–TI07.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestListShare -q` – a duplicate (list, User) insert raises `IntegrityError`, `get_indexes("list_shares")` lists `user_id`, and `db.delete` of the list or of the Recipient removes the share row
  - **SATISFIES**: SC02

- **TI02** `get_accessible_list` in `core/deps.py` returns the list for its Owner or a Recipient, else `None`, and every by-id lookup in the three route modules uses it (`reorder_lists`' active-list highlight included)
  - **Verify**: `cmd: test -z "$(git grep -n -e _verify_list_access -- src tests)" && test -z "$(git grep -n -e "TodoList.id ==" --and --not -e "TodoList.id == lid" -- src/app/routes)"` – no retired helper and no inline by-id filter remain
  - **SATISFIES**: SC01

- **TI03** A Recipient gets the list page, the list load and every Task action on a shared list
  - Depends on TI02.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestRecipientAccess -q` – one test per Task action plus page and list load, each asserting the Owner's status and body markers and the stored Task state, the blank-title "Title is required" included
  - **SATISFIES**: S07, S08

- **TI04** A stranger gets today's response on every by-id list and Task route and on the share action
  - Depends on TI02 and TI06.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestStrangerAccess -q` – one test per route of scenario S12, each asserting its status and that the list, Task and shares are unchanged
  - **SATISFIES**: S12

- **TI05** `update_list` and `delete_list` answer a Recipient 403 (error partial "Not authorized" on update, bare `Response` on delete), and deleting a shared list removes its shares
  - Depends on TI02.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestOwnerOnly -q` – Recipient update and delete leave the list unchanged; Owner delete removes the list, its Task and its share, and the partner's page request then answers 302 to `/app`
  - **SATISFIES**: S10, S11

- **TI06** `POST /api/lists/{list_id}/shares` records a share and returns `partials/share_recipients.html` with every Recipient's email, or one of FR1's errors, or 403 to a Recipient
  - Depends on TI01 and TI02.
  - Check order: access (404 stranger, 403 Recipient), blank, unknown email, own email, existing share; the existing-share check runs before insert (ADR-001's `IntegrityError` trap).
  - The 404 and 403 render `partials/error.html` with that status ("List not found", "Not authorized"), as `update_list` does.
  ASSUMPTION: the share action's denials are error partials with their status, matching the rendering-route convention – a preference for bare `Response` denials like `delete_list` would change only this task's assertions.
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestShareList -q` – one test per scenario S01–S06 and the Recipient share of S10, each asserting the copy or Recipient email in the body, `text/html` content type, and the stored share count
  - **SATISFIES**: S01, S02, S03, S04, S05, S06, S10, SC03

- **TI07** The Owner's list header shows a Share button opening the Share dialog with the current Recipients; a Recipient's header shows "Shared by <Owner email>" and no Edit, Delete or Share button
  - Depends on TI02 and TI06.
  - Leave the Share dialog out of the `htmx:afterRequest` close list in `app.html`, so it stays open showing the updated Recipients after a share.
  - **Verify**: `cmd: git grep -q share-list-header-btn -- src/app/static/js/app.js && uv run pytest tests/test_sharing.py::TestListHeader -q` – app.js binds the button; the Owner's page and `GET /api/lists/{id}` render the Share button with no `onclick` in its tag and the dialog with a shared Recipient's email; the Recipient's render has "Shared by test@example.com" and none of `edit-list-header-btn`, `delete-list-header-btn`, `share-list-header-btn`
  - **SATISFIES**: S01, S07, SC04

- **TI08** The two-User journey of scenario S09 passes end to end
  - Depends on TI03, TI06 and TI07.
  - **Verify**: `cmd: uv run pytest tests/test_integration.py::TestUserJourneys::test_owner_shares_list_and_recipient_works_it -q` – both Users log in through `POST /auth/login`, the share goes through the share action, and each page body shows the other's change
  - **SATISFIES**: S09


## Implementation Observations

- ASSUMPTION: the Share dialog's email field keeps its value after a submit, success or error, so a rejected email can be corrected in place – a request to clear the field after a successful share would add a reset on the form that skips error responses.
- ASSUMPTION: `todo_list_content.html` decides the Owner and Recipient headers from an `is_owner` flag that both rendering routes (`app_list_page`, `get_list`) pass; an undefined flag renders the Recipient header, which shows no management buttons – a third route rendering this partial must pass it too.
- The FIS's htmx out-of-band assumption held in the browser: a Recipient's quick-add on a list absent from their sidebar applied the main swap with no toast and no console error (Shoelace 2 / htmx 2.0.4, 2026-12-03).
- Boy Scout tidy: `update_list` ran an unused sidebar query after the update; removed (`src/app/routes/todo_lists.py`).
- Boy Scout tidy: `reorder_lists` loaded the referer's active list with no access filter, so it rendered any id as active; it now goes through `get_accessible_list` (TI02).
- NOTICED BUT NOT TOUCHING: a Recipient's Task actions send out-of-band `list-{id}-count` swaps that their sidebar has no target for until story S02 (declared Constraint above; S02 renders the shared entry with that id).
- Reviewed: fresh reviewer, `andthen:review --quick --fix` (code lens with Critic pass, no separate security lens) over the S01 paths against this FIS. Found 3: F1 (MEDIUM, Recipient header test lacks a Share-button absence check) was false, because the assertion already existed, and its applied fix duplicated it, so the duplicate was removed. F2 (LOW, 110-char line in the integration journey) was fixed by wrapping it. F3 (LOW, out-of-band count target missing for Recipients until S02) is open as the note above. Full tier after the repair round: 104 passed.
