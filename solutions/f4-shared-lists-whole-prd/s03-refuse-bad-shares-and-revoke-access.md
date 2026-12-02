**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S03

## Feature Overview and Goal

**Intent**: The owner stays in control of who sees a list: a share never goes to the wrong person by accident, and no share is permanent.

**Expected Outcomes**:

- [OC01] An owner who shares with an email that cannot be shared with is told why in the list's "Shared with" section, and nothing is shared.
- [OC02] An owner ends a recipient's access, by revoking that share or by deleting the list, and it ends on that recipient's next request.
- [OC03] Only the owner can revoke a share: a recipient is refused, and a stranger learns nothing about the list.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-with-a-registered-user` – this story owns the third to sixth acceptance criteria (the refusal messages) and the exact-match rule
- `docs/specs/let-people-share-their-lists/prd.md#fr4-see-and-revoke-shares` – revoke, the empty "Shared with" state, list deletion removing shares
- `docs/specs/let-people-share-their-lists/prd.md#fr3-read-only-access-for-recipients` – binding constraint: a recipient's revoke attempt is refused like any recipient change
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – binding constraint: revoke takes effect at once; no access for non-recipients
- `docs/specs/let-people-share-their-lists/prd.md#edge-cases` – stale page after revoke or delete; many recipients revoked independently
- `docs/adrs/ADR-002-recipient-refusal-status-codes.md#decision` – 403 for a recipient's revoke, 404 for a stranger's
- `docs/specs/let-people-share-their-lists/s01-share-a-list-and-read-it-as-its-recipient.md#structural-criteria` – SC01 is the contract of story S01's access function, which the revoke action consumes


## Acceptance Scenarios

- **S01 [OC01] An email with no account is refused**
  - **Given** ann@example.com owns "Groceries" shared with bob@example.com, and no account exists for zed@example.com
  - **When** ann submits Groceries' share dialog with zed@example.com, or with `Bob@example.com`
  - **Then** the "Shared with" section shows "No account with that email", "Shared with" still lists only bob@example.com, and no share is recorded

- **S02 [OC01] The owner's own email is refused**
  - **Given** ann owns Groceries
  - **When** she submits its share dialog with ann@example.com
  - **Then** the "Shared with" section shows "You already own this list" and no share is recorded

- **S03 [OC01] A second share with the same recipient is refused**
  - **Given** Groceries is shared with bob
  - **When** ann submits its share dialog with bob@example.com
  - **Then** the "Shared with" section shows "Already shared with bob@example.com", "Shared with" lists bob@example.com once, and bob still holds exactly one share

- **S04 [OC01] A blank or malformed email is refused like the auth forms refuse it**
  - **Given** ann owns Groceries
  - **When** she submits its share dialog with an empty email, or with `bob-at-example`
  - **Then** the "Shared with" section shows "Invalid email format" and no share is recorded

- **S05 [OC02] The owner revokes one recipient, whose access ends on their next request**
  - **Given** Groceries is shared with bob and carol@example.com, and bob has it open
  - **When** ann uses the revoke control beside bob@example.com in "Shared with"
  - **Then** "Shared with" lists only carol@example.com; bob's next request for Groceries' list fragment answers 404, its page URL redirects to `/app`, and his next app load shows no Groceries under "Shared with me"; carol still opens it

- **S06 [OC02] A list shared with no one shows nothing under "Shared with"**
  - **Given** ann owns "Work", never shared, and Groceries, shared only with bob
  - **When** ann opens Work, and when she revokes bob from Groceries
  - **Then** neither shows a "Shared with" heading or any recipient email, and both still offer the share dialog

- **S07 [OC02] Revoking a share that is already gone re-renders without error**
  - **Given** ann has Groceries open in two tabs, shared with bob and carol, and has revoked bob in one tab
  - **When** she revokes bob again from the other tab
  - **Then** the answer is a success that shows "Shared with" listing only carol@example.com and no error alert

- **S08 [OC03] A recipient cannot revoke and a stranger cannot find the list**
  - **Given** Groceries is shared with bob and carol, and eve@example.com is registered with no share
  - **When** bob revokes his own share and carol's, and eve revokes bob's share
  - **Then** bob's attempts are refused with 403, eve's with 404 as a missing list, and both shares remain

- **S09 [OC02] Deleting a shared list removes its shares**
  - **Given** Groceries is shared with bob and carol
  - **When** ann deletes Groceries
  - **Then** no share of Groceries remains, and bob's next app load shows no Groceries under "Shared with me" and its page URL redirects to `/app`


## Structural Criteria

- **SC01** The revoke action takes its access decision from story S01's access function at owner level: it filters on no owner column and sets no refusal status itself (plan `sharedDecisions`).


## Scope & Boundaries

### Work Areas
- `src/app/routes/todo_lists.py` – the share action's refusals and the new revoke action
- Story S01's "Shared with" partial – a revoke control per recipient, the error alert, the empty state
- `tests/test_share_refusals_and_revoke.py` (new)

### What We're NOT Doing
- Routing list update, delete and reorder, and the todo routes, through the access function – story S02 owns it; this story leaves those route handlers untouched, so scenario S09 rests on the ORM cascade story S01 built (its SC03) and the existing `db.delete`.
- Proving that a former recipient's single-item read (`GET /api/todos/{todo_id}`) answers 404 – a former recipient is a stranger, and story S02's route matrix proves strangers get 404 on todo routes. ASSUMPTION: scenarios S05 and S09 prove access ended through the list fragment, the list page and the sidebar only – the plan requiring story S03 to run after story S02 would change it (then add the item read to S05).
- A browser check of the error toast on a stale page – `src/app/static/js/app.js` already toasts every non-2xx HTMX response; the 404 in S05 and S09 is what this story adds. ASSUMPTION: the existing toast needs no new test – a requirement for a browser-level test of the stale page would change it.
- A recipient leaving a shared list – PRD Phase 3; S08 refuses a recipient's revoke of their own share.
- Turning a concurrent double submit's unique-constraint error into the "Already shared" message – a handful of users at prototype stage (`docs/PRODUCT.md` § Proportionality); S03 covers the sequential case.
- Case-insensitive matching – FR1 keeps login's exact lookup (GAP-D07 stays).
- Editing `docs/ARCHITECTURE.md` – story S01 documents the share record and access module, story S02 the todo routes. ASSUMPTION: revoke needs no row of its own there – a parallel edit next to story S02's row would need an edge to story S02.


## Architecture Decision

**Approach**: Extend story S01's share action and "Shared with" partial. A refused share answers 200 with the "Shared with" section re-rendered, its recipients unchanged and the error alert (`partials/error.html`) inside it, so the share form's existing swap (story S01's TI04) shows the message on the list view without losing the list, and the share dialog closes as on any successful request. Revoke is a new action on the list's URL that names the recipient by user id (for example `DELETE /api/lists/{list_id}/shares/{user_id}`): the access function checks the list first, deleting no row is a success, and it answers with the re-rendered section. ASSUMPTION: revoke names the list id plus the recipient's user id – a requirement that revoke address a share by its own id would change it.
**Why this over the floor**: the floor – extending what exists – is the approach; a share-id URL was not taken because a gone share would then have no list to check, and FR4 requires a re-render, not a 404, for a share already revoked.


## Constraints & Gotchas

- **Constraint**: HTMX swaps only 2xx responses by default; a 4xx shows only the generic toast (`src/app/static/js/app.js`, `htmx:responseError`) – Workaround: the email refusals of scenarios S01–S04 answer 200 with the alert, as the auth forms do (`src/app/routes/auth.py#login`); only access refusals (S08) answer 403 or 404, through the access function's exception.
- **Constraint**: one `TestClient` holds one cookie jar – Workaround: switch users by setting `session_id` (`tests/test_todos.py#TestTodoAccess`), so bob's request in S05 is the first one after ann's revoke response. ASSUMPTION: this story's fixtures live in `tests/test_share_refusals_and_revoke.py` and use story S01's helpers in `tests/conftest.py`, which this story does not edit, because story S02 runs in parallel – story S01 not providing those helpers would change it.
- **Constraint**: the "ann" in these scenarios is a seeded user per test, not `tests/conftest.py#test_user` (`test@example.com`) – Workaround: use the emails as written, since S01 and S03 assert them literally.


## Implementation Plan

### Implementation Tasks

- **TI01** The share action refuses a blank or malformed email, an email with no account (exact match), the owner's own email and an already shared recipient's email with the PRD's message, records no share, and keeps the section's recipients.
  - Pattern: `src/app/routes/auth.py#login` for the format check and exact lookup; the access check stays first, so a stranger or recipient gets story S01's 404 or 403 before any email check.
  - **Verify**: `tests/test_share_refusals_and_revoke.py#TestShareRefusals` – each email of S01–S04 answers 200 with its literal message in the returned section, the share count unchanged, and bob@example.com still in the section where Groceries was shared with him (S01, S03).
  - **SATISFIES**: S01, S02, S03, S04

- **TI02** The owner's "Shared with" section carries a revoke control beside each recipient email; the revoke action checks owner level through the access function, deletes that recipient's share when it exists, and returns the re-rendered section.
  - **Verify**: `tests/test_share_refusals_and_revoke.py#TestRevoke` – the test reads the method and URL from the control beside bob@example.com on ann's list page and sends it; S05's section, bob's fragment 404, page redirect and sidebar, and carol's fragment 200; S07's second revoke answers 200 with carol only and no `sl-alert`; S08's 403 twice for bob and 404 for eve with both shares counted after; with the access function patched to refuse every call, ann's revoke is refused and the share remains (SC01).
  - **SATISFIES**: S05, S07, S08, SC01

- **TI03** An unshared list's "Shared with" section renders no heading and no email.
  - Depends on TI02.
  - ASSUMPTION: the section's root element stays rendered with no recipients (story S01's TI04), so the next share still has a target; this task's Verify also asserts that Work's page and the last-revoke response contain the element the share form targets – story S01 rendering nothing for an unshared list would change it.
  - **Verify**: `tests/test_share_refusals_and_revoke.py#test_shared_with_empty_state` – S06: Work's list page and the revoke response for Groceries' last recipient contain no "Shared with" heading and no recipient email, and Work's page still holds the share form.
  - **SATISFIES**: S06

- **TI04** Deleting a shared list through the list delete route leaves no share of it, and its former recipients lose it.
  - **Verify**: `tests/test_share_refusals_and_revoke.py#test_delete_shared_list_removes_shares` – ann's `DELETE /api/lists/{list_id}` succeeds; no share row with that list id remains; bob's next `/app` has no Groceries under "Shared with me" and `/app/lists/{list_id}` redirects to `/app`.
  - **SATISFIES**: S09
