# End a share

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S03

## Feature Overview and Goal

**Intent**: A share that cannot be undone keeps a list exposed after a household changes, so either side must be able to end it: the Owner to stop sharing, the Recipient to drop a list that no longer concerns them.

**Expected Outcomes**:

- [OC01] An Owner removes any Recipient from the Share dialog, and the list stops showing as shared once its last Recipient is gone.
- [OC02] A Recipient leaves a shared list after confirming and lands on `/app` without it.
- [OC03] Only the Owner removes Recipients and only a Recipient leaves; every other end-share request changes nothing.
- [OC04] Ending a share keeps every Task in the list and ends the former Recipient's access from their next request.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr5-end-a-share` – remove, leave, 404 on a missing share, Tasks stay.
- `docs/specs/let-people-share-their-lists/prd.md#fr3-owner-only-list-management` – a Recipient's remove-Recipient request answers 403.
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – Security rows: a test per route for strangers and for Recipient refusals.
- `docs/adrs/ADR-001-list-share-storage.md#decision` – the `ListShare` row these routes delete.
- `docs/adrs/ADR-002-list-access-helper.md#decision` – `get_accessible_list` and the Owner check after it.


## Acceptance Scenarios

- **S01 [OC01] Owner removes a Recipient**
  - **Given** Owner `test@example.com`'s "Groceries" is shared with `partner@example.com` and `third@example.com`
  - **When** the Owner opens the Share dialog and chooses Remove next to `partner@example.com`
  - **Then** the dialog's Recipient list shows `third@example.com` and not `partner@example.com`, the partner's share is gone, and the third User's share remains

- **S02 [OC02] Recipient leaves after confirming**
  - **Given** "Groceries" is shared with the partner and with `third@example.com`
  - **When** the partner opens "Groceries", chooses Leave in the list header, and confirms the prompt that names "Groceries"
  - **Then** the partner's share is gone, the response redirects them to `/app` (`HX-Redirect`), the third User's share remains, and the Owner's Share dialog on their next load no longer lists the partner

- **S03 [OC03] Recipient cannot remove Recipients**
  - **Given** "Groceries" is shared with the partner and with `third@example.com`
  - **When** the partner sends the Owner's remove request for `third@example.com`, and for themself
  - **Then** each answers 403 and both shares remain

- **S04 [OC04] Ending a share keeps Tasks and ends access**
  - **Given** the partner quick-added "Milk" to "Groceries" while it was shared with them
  - **When** the share ends, once by the Owner's Remove and once by the partner's Leave
  - **Then** "Milk" stays in "Groceries" for the Owner, the partner's next `/app` load has no "Groceries" entry in story S02's "Shared with me" section, the partner's `/app/lists/{id}` request redirects to `/app`, and their quick-add into "Groceries" answers 404

- **S05 [OC03] A missing share answers 404**
  - **When** the Owner removes a registered User who has no share of "Groceries", or removes their own id, or the Owner sends Leave on "Groceries", or a partner who already left sends Leave again
  - **Then** each answers 404 and the list and its shares are unchanged

- **S06 [OC03] Strangers cannot end shares**
  - **Given** "Groceries" is shared with the partner, and `stranger@example.com` has no share of it
  - **When** the stranger sends the remove request for the partner, and sends Leave on "Groceries"
  - **Then** each answers 404 and the partner's share remains

- **S07 [OC01] The shared marker clears with the last Recipient**
  - **Given** "Groceries" is shared only with the partner
  - **When** the Owner removes the partner, and in a second run the partner leaves
  - **Then** the Owner's next load of `/app/lists/{id}` shows story S02's shared marker neither in the sidebar nor in the list header; while a second Recipient remains, the marker still shows


## Structural Criteria

- **SC01** Every response of the remove and leave routes is HTML or an empty body with HTMX headers, never JSON.
- **SC02** The Remove and Leave controls carry no inline `onclick`.


## Scope & Boundaries

### Work Areas
- `src/app/routes/todo_lists.py` – the remove and leave routes.
- `src/app/templates/partials/share_recipients.html` – a Remove action per Recipient.
- `src/app/templates/partials/todo_list_content.html`, `src/app/static/js/app.js` – the Recipient header's Leave button and its confirm.
- `tests/test_sharing.py`, `tests/test_integration.py`.

### What We're NOT Doing
- A confirm on Remove – FR5 asks for a confirm only on Leave.
- Notifying a removed Recipient, or keeping share history or undo – PRD Out of Scope and Data Requirements.
- Ending shares when a list is deleted – story S01 owns that cascade.
- Building or changing the "Shared with me" section or the shared marker – story S02 derives both from the current shares at render time; this story only proves they follow.
- Touching Tasks or their completer when a share ends – FR5 keeps the Tasks, story S04 owns the completer.


## Architecture Decision

**Approach**: Two handlers in `routes/todo_lists.py` beside story S01's share action. `remove_recipient` at `DELETE /api/lists/{list_id}/shares/{user_id}`: `get_accessible_list` (404 when `None`), Owner check (403), share of (`list_id`, `user_id`) (404 when missing), `db.delete`, then `partials/share_recipients.html` with the remaining Recipients. `leave_list` at `DELETE /api/lists/{list_id}/shares`: the session User's share of the list (404 when missing, which also covers the Owner and strangers), `db.delete`, empty 200 with `HX-Redirect: /app` like `delete_list`. Denials are bare `Response(status_code=403/404)`, as `delete_list` does.
**Why this over the floor**: the floor, one remove route a Recipient also calls on their own id, contradicts FR3's 403 for a Recipient's remove-Recipient request, and FR5 gives leave a different response (`HX-Redirect`) from remove (the updated fragment).
ASSUMPTION: the Owner names the Recipient by User id in the path, Leave is a `DELETE` on the share collection, and denials carry no body – a reviewer preferring share ids in the path or an error partial on denial would change TI01 and TI03 only.


## Constraints & Gotchas

- **Constraint**: one `TestClient` holds one cookie jar – Workaround: act as another User by swapping `client.cookies` `session_id`, as story S01's `tests/test_sharing.py` and `tests/test_todos.py#TestTodoAccess` do.
- **Constraint**: the marker and section these proofs read are story S02's markup – Workaround: select on the hooks the plan's shared decision "Shared with me section and shared marker hooks" fixes: the section root `#shared-lists` (always rendered, empty with no share, so assert on the entry or the "Shared with me" heading, never on the root's presence) and class `shared-marker`.
  ASSUMPTION: story S02 renders both from current shares on every page and list load, as its brief states, so S03 adds no code for them and they clear on the next render, not in the remove response – a requirement to clear the marker in place would add out-of-band swaps of the sidebar entry and header to TI01's response.


## Implementation Plan

### Implementation Tasks

- **TI01** `remove_recipient` deletes a Recipient's share for the Owner and returns the Recipient list fragment, per the Architecture Decision's check order
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestRemoveRecipient -q` – one test each for scenarios S01, S03, S06 and S05's three remove cases, each asserting status, the stored shares, and for S01 the remaining and removed emails in the body with a `text/html` content type
  - **SATISFIES**: S01, S03, S05, S06, SC01

- **TI02** Each Recipient row in `partials/share_recipients.html` has a Remove control that sends TI01's request and swaps the fragment's root `#share-recipients`
  - Use `hx-delete` on the control; the Share dialog already stays open after a request (story S01).
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestShareDialogRemove -q` – the Owner's page renders, per Recipient, a control with `hx-delete="/api/lists/{id}/shares/{recipient id}"` targeting `#share-recipients` and no `onclick` in its tag
  - **SATISFIES**: S01, SC02

- **TI03** `leave_list` deletes the session User's share of the list and redirects to `/app`
  - **Verify**: `cmd: uv run pytest tests/test_sharing.py::TestLeaveList -q` – scenario S02's leave answers 200 with `HX-Redirect: /app` and an empty body, removes only the partner's share, and the Owner's page then omits the partner's email; S05's two leave cases and S06's leave answer 404 with shares unchanged
  - **SATISFIES**: S02, S05, S06, SC01

- **TI04** A Recipient's list header shows a Leave button that opens the existing confirm dialog naming the list and, on confirm, sends TI03's request; the Owner's header has none
  - Follow `static/js/app.js#confirmDeleteList` and the `.delete-list-header-btn` binding in `initButtonHandlers`, reading `data-list-id` and `data-list-name` from `#list-content`; the confirm button reads "Leave" for a leave and "Delete" for the other confirms.
  - Trap: the `delete-confirm-btn` handler sends `DELETE /api/todos/{id}` for every type but `list` (`app.js` around lines 166-173), so a leave type falls into it. Add an explicit `leave` branch sending `DELETE /api/lists/{id}/shares` (htmx follows the `HX-Redirect`), and have `confirmDeleteList` and `confirmDeleteTodo` set the button text back to "Delete", because the label is fixed in `app.html` and a cancelled Leave would otherwise leave "Leave" on the next delete.
  - **Verify**: `cmd: git grep -q leave-list-header-btn -- src/app/static/js/app.js && git grep -q "'leave'" -- src/app/static/js/app.js && git grep -q '/shares`' -- src/app/static/js/app.js && uv run pytest tests/test_sharing.py::TestLeaveButton -q` – app.js binds the button and sends the leave request; the Recipient's page and `GET /api/lists/{id}` render `leave-list-header-btn` with no `onclick` in its tag, and the Owner's render lacks it
  - **SATISFIES**: S02, SC02

- **TI05** After a share ends by either path, the Tasks stay, the former Recipient loses the list and its access, and the Owner's marker follows the remaining shares
  - Depends on TI01, TI03 and story S02.
  - **Verify**: `cmd: uv run pytest tests/test_integration.py::TestUserJourneys::test_share_ends_by_remove_keeps_tasks tests/test_integration.py::TestUserJourneys::test_share_ends_by_leave_keeps_tasks -q` – each journey logs both Users in through `POST /auth/login`, shares through story S01's share action, has the partner quick-add "Milk", ends the share through TI01 or TI03, then asserts "Milk" on the Owner's list page, no "Groceries" entry in the partner's "Shared with me" section, 302 to `/app` on the partner's list page, 404 on their quick-add, and story S02's marker absent from the Owner's sidebar and header; the remove journey first removes one of two Recipients and asserts the marker still shows
  - **Verify**: `[runtime]` with the dev server running (`uv run uvicorn app.main:app --reload`), drive the browser as two registered Users: share from the Share dialog (it stays open listing the partner), Remove the partner (the row leaves `#share-recipients`), share again, then as the partner Leave "Groceries" and confirm (lands on `/app`, entry gone); screenshot each step and check the browser console holds no error
  - **SATISFIES**: S04, S07


## Implementation Observations

- ASSUMPTION: the remove route's path parameter is named `recipient_id` (`DELETE /api/lists/{list_id}/shares/{recipient_id}`), because `user_id` is already the session User's dependency in every handler – a reviewer wanting the FIS's literal name would rename the parameter only.
- ASSUMPTION: S05's "three remove cases" are an unshared registered User, the Owner's own id, and a Recipient already removed (second remove of the same id) – the scenario text lists two; the third is the "missing share" of FR5 reached through the Owner's own remove.
- ASSUMPTION: the confirm dialog's title follows its button, "Confirm Leave" for a leave and "Confirm Delete" otherwise, set in `setConfirmLabels` (`static/js/app.js`) – TI04 names only the button; the runtime check showed "Confirm Delete" above a Leave prompt.
- The Remove and Leave controls are text `sl-button size="small"`, not icon buttons: FR5 names them by verb and the Recipient header had no action row; a `.share-recipient` flex rule in `styles.css` puts Remove beside each email.
- Runtime check (TI05 `[runtime]`, dev server on port 8001 as 8000 was taken): demo Owner shared "S03 Groceries" from the dialog (stayed open listing the partner), Remove dropped the row ("Not shared with anyone yet."), re-shared; as partner the header showed "Shared by demo@example.com" and Leave; the confirm named the list, confirming landed on `/app` with no entry in `#shared-lists`; a cancelled Leave followed by a todo delete showed "Confirm Delete" / "Delete". Console held no error. Test data left in the git-ignored `todo.db`: user `s03-partner@example.com` (no delete-user route); the list was deleted.
- NOTICED BUT NOT TOUCHING: `initButtonHandlers` in `static/js/app.js` re-binds every button class on each `htmx:afterSwap`, so a button gets one more click listener per swap (the Leave button included, which reopens the same confirm and is harmless); fixing it changes every button's binding and needs its own test.
- Tidy: `docs/KEY_DEVELOPMENT_COMMANDS.md` full-tier row said 63 tests; now 136, verified 2026-12-03.
- Chain Attestation:
  - OC01 – S01 and S07 are carried by TI01 (`remove_recipient` returns `share_recipients.html` without the removed User), TI02 (Remove control per Recipient, `hx-delete` into `#share-recipients`) and TI05 (marker present with one Recipient left, absent after the last), proved by `TestRemoveRecipient::test_owner_removes_recipient`, `TestShareDialogRemove` and both journeys.
  - OC02 – S02 is carried by TI03 (`leave_list` deletes the session User's share, empty 200 with `HX-Redirect: /app`) and TI04 (Leave button, confirm naming the list, `leave` branch sending `DELETE /api/lists/{id}/shares`), proved by `TestLeaveList::test_recipient_leaves`, `TestLeaveButton` and the runtime check.
  - OC03 – S03, S05 and S06 are carried by TI01's check order (access 404, Owner 403, share 404) and TI03's share lookup (404 for Owner, stranger, repeat), proved by the remaining `TestRemoveRecipient` and `TestLeaveList` tests; the Owner-check mutation made `test_recipient_remove_forbidden` fail.
  - OC04 – S04 is carried by TI01 and TI03 deleting only the `ListShare` row and TI05's journeys asserting Milk stays, no "Groceries" in the partner's `#shared-lists`, 302 to `/app` on the list page and 404 on quick-add.
- Review note (Routing: Note), `src/app/templates/partials/share_recipients.html` `remove-recipient-btn`: every Remove button's accessible name is "Remove", so with several Recipients a screen reader does not say which email it acts on; `sl-button` renders its `<button>` in shadow DOM, so a host `aria-label` may not reach it and the fix needs checking in the accessibility tree.
- Review note (Routing: Note, `spec-stale`), `remove_recipient` in `src/app/routes/todo_lists.py`: removing the last Recipient leaves the sidebar and header marker on screen until the next load, as the FIS's Constraints ASSUMPTION accepts.
- Reviewed: a fresh reviewer subagent ran `andthen:review --quick --fix` over the story's changed paths against this FIS; it confirmed OC01–OC04, SC01 and SC02 and the three ASSUMPTION lines, found 2 LOW Note findings (Remove buttons lack a per-Recipient accessible name; the marker clears on the next load, not in place), applied no fixes, and its re-run of `uv run pytest -q` gave 136 passed. Both notes stay open.
