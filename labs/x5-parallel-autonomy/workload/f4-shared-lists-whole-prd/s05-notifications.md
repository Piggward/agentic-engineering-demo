# Notifications

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S05

## Feature Overview and Goal

**Intent**: A person whose access or work changes because someone else acted stops checking lists to find out: the app tells them on their next page load, counts what they have not read, and clears the count when they read it.

**Expected Outcomes** (the mechanics are the scenarios'):

- [OC01] A person is told of each of three events that concern them – a list shared with them, their access revoked, a todo assigned to them – and of nothing else.
- [OC02] The unread count shows in the header until the person opens their notices, then clears, and a later event counts again.
- [OC03] A notice waits for a person who is signed out, belongs to them alone, and a user who never has one sees no new control.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr8-notifications` – the three acceptance criteria, the three events that are the only ones raising a notice, the invitation conversion raising the same "shared with you" notice
- `docs/specs/let-people-share-their-lists/prd.md#data-requirements` – notice records are a new table; no change to existing tables
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – access decided on the server, existing `todo.db` keeps starting
- `docs/specs/let-people-share-their-lists/s01-view-only-sharing.md` – the share and revoke routes this story hooks, and the page routes that render `app.html`; cited as "story S01's S<NN>"
- `docs/specs/let-people-share-their-lists/s03-invitations.md` – the function that turns an invitation into a share (its TI05), the one place story S03 left for this hook; cited as "story S03's S<NN>"
- `docs/specs/let-people-share-their-lists/s04-todo-assignment.md` – the assign route this story hooks; cited as "story S04's S<NN>"
- `docs/adrs/ADR-001-per-list-access-grant.md#implementation-notes` – cascades run through the ORM because SQLite foreign keys are off
- `docs/UBIQUITOUS_LANGUAGE.md#sharing` – owner, recipient, share, revoke; no synonyms in code, UI or tests
- `docs/PRODUCT.md#product-principles` – personal before collaborative: a user who never shares sees no new control
- `docs/ARCHITECTURE.md#key-constraints` – no migrations, no realtime, HTML over the wire


## Acceptance Scenarios

Names: owner `owner@example.com`; `bob@example.com`, `carol@example.com` and `dave@example.com` are registered; `newbie@example.com` has no account yet. "Groceries" is the owner's list holding the todos "Milk" and "Eggs". "Loading the app" is a full page load of `/app` or a list page, which renders the header.

- **S01 [OC01] Sharing a list tells the recipient**
  - **Given** the owner owns "Groceries" and bob has no share
  - **When** the owner shares "Groceries" with bob, and bob then loads the app
  - **Then** bob's header shows 1 unread notice and opening the notices shows `owner@example.com shared "Groceries" with you.`, and the owner's header shows none

- **S02 [OC01] A share an invitation becomes tells the new user**
  - **Given** "Groceries" and the owner's list "Trip" each hold a pending invitation for `newbie@example.com`
  - **When** newbie registers
  - **Then** newbie's first page, the one registration redirects to, shows 2 unread notices, one `owner@example.com shared "Groceries" with you.` and one for "Trip"

- **S03 [OC01] Revoking a share tells the former recipient**
  - **Given** "Groceries" is shared with bob and carol
  - **When** the owner revokes bob's share, and bob then loads the app
  - **Then** bob's header shows 1 unread notice reading `owner@example.com revoked your access to "Groceries".`, "Groceries" is absent from his sidebar, and carol has no notice

- **S04 [OC01] A notice outlives its list and its todo**
  - **Given** bob holds an unread revoke notice for "Groceries" and an unread assign notice for "Milk"
  - **When** the owner deletes "Groceries", and bob loads the app and opens the notices
  - **Then** both notices still read as they did, naming "Groceries" and "Milk"

- **S05 [OC01] Assigning a todo tells the assignee**
  - **Given** "Groceries" is shared with bob as an editor
  - **When** the owner assigns "Milk" to bob, and bob assigns "Eggs" to the owner
  - **Then** bob has a notice reading `owner@example.com assigned you "Milk" in "Groceries".` and the owner has one reading `bob@example.com assigned you "Eggs" in "Groceries".`

- **S06 [OC01] Assigning to yourself or to the same person again tells no one**
  - **Given** "Milk" is assigned to bob, and bob is an editor
  - **When** the owner assigns "Milk" to bob again, and bob assigns "Eggs" to himself
  - **Then** bob has no new notice and the owner has none

- **S07 [OC01] Nothing else raises a notice**
  - **Given** "Groceries" is shared with bob as an editor and with carol as a viewer, and both have read their notices
  - **When** the owner renames the list, reorders lists and todos, changes bob's role, and bob updates, toggles and deletes todos
  - **Then** neither bob nor carol nor the owner has a new notice, and deleting "Groceries" afterwards raises none for bob or carol either

- **S08 [OC01] A refused or empty event raises no notice**
  - **Given** "Groceries" is shared with bob as a viewer, holds a pending invitation for `newbie@example.com`, and dave has no share
  - **When** the owner shares with bob again, with the owner's own email and with `not-an-email`, invites `newbie@example.com`, revokes a share and an invitation that no longer exist, assigns "Milk" to dave; and bob tries to share and assign, and dave tries to revoke
  - **Then** no notice is created for any user

- **S09 [OC03] A notice waits for a person who is signed out**
  - **Given** bob has no session when the owner shares "Groceries" with him and assigns him "Milk"
  - **When** bob signs in with his password and loads the app
  - **Then** bob's header shows 2 unread notices

- **S10 [OC02] Opening the notices shows them and clears the count**
  - **Given** bob has 2 unread notices
  - **When** bob opens the notices, and then loads the app again
  - **Then** the opened notices list both, newest first, the response clears the unread count in the header, and the reloaded header shows no unread count while the notices are still there to open, now marked read

- **S11 [OC02] A later event counts again**
  - **Given** bob has opened his notices and has none unread
  - **When** the owner assigns "Eggs" to bob, and bob loads the app
  - **Then** bob's header shows 1 unread notice, and opening the notices lists the new one above the two he read

- **S12 [OC03] Notices belong to their recipient alone**
  - **Given** bob has an unread notice and carol has none
  - **When** carol opens her notices, and a request to open notices arrives with no session
  - **Then** carol's notices hold nothing of bob's and bob's count stays unread, and the sessionless request gets the answer any protected API route gives today (401)

- **S13 [OC03] A user who never has a notice sees no new control**
  - **Given** dave has never been shared with, assigned or revoked
  - **When** dave loads the app
  - **Then** the header shows no notices control; the owner's header gains one after the first notice reaches the owner


## Structural Criteria

- **SC01** Persistence adds only the `notices` table (own id, recipient user, kind, the snapshots its text needs, read flag, created time); no existing table or column changes, a database holding the tables of stories S01 to S04 with rows gains it through `create_all` with those rows intact, and a notice is deleted with its recipient's user row through an ORM cascade, since SQLite foreign keys are off.
- **SC02** One function in `src/app/core/` creates a notice, and the four event sites call it before the commit that makes the event (the share route, story S03's conversion function, the revoke route, the assign route), so an event that is refused or rolled back leaves no notice and an event that commits always leaves one; no route or template builds notice rows elsewhere.
- **SC03** Pre-sharing tests pass unedited: `tests/test_auth.py`, `tests/test_todos.py`, `tests/test_todo_lists.py` and `tests/test_integration.py` are not in this story's diff.
- **SC04** `docs/ARCHITECTURE.md` and `docs/UBIQUITOUS_LANGUAGE.md` name the `notices` table, the notice routes, the four hook sites and the terms Notice and Unread.


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – `Notice` model and its cascade from `User`
- `src/app/core/` – the function that creates a notice, and the notice text
- `src/app/routes/shares.py`, `todos.py`, `auth.py` and the conversion function of story S03 – the four hook sites
- `src/app/routes/notices.py` (new, included in `src/app/main.py`) – open the notices
- `src/app/templates/app.html` and a notices partial – header control with count, notices dialog
- `tests/test_notices.py` (new)
- `docs/ARCHITECTURE.md`, `docs/UBIQUITOUS_LANGUAGE.md`

### What We're NOT Doing
- Email, push, polling or any live update – the count changes on the next full page load or when the notices are opened (PRD FR8, `docs/PRODUCT.md` standing non-goals).
- Notices for edits, completions, role changes, list renames or deletion, invitations created or revoked, assignments moved away from someone, or the owner's own actions – FR8 names three events as the only ones; scenarios S06 to S08 fence them.
- A link from a notice to its list, or a per-notice read, delete or dismiss – the notice is text, and opening marks all read (FR8 says opening marks them read).
- Pagination, filters or a retention limit – a handful of users (`docs/PRODUCT.md` Proportionality); the notices list shows all.
- A new render-budget measurement – story S01's SC04 owns it; the header adds one count lookup per page load.


## Architecture Decision

**Approach**: a `notices` table with one row per notice for one recipient, holding the kind and a snapshot of the names the text needs (actor email, list name, todo title); one function creates a row and each of the four event sites calls it inside its own transaction; a notices control in the header of `app.html`, and one route that returns the user's notices and marks them read.
**Why this over the floor**: the floor, deriving notices from existing rows, cannot show a revoke (the share row is deleted), a deleted list or todo, or "read", and a column on `users` breaks "new tables only" (PRD Data Requirements). Explicit calls beat an ORM insert/delete event on `ListShare`: such an event fires on the cascade that deletes a list's shares and would raise a revoke notice FR8 does not name (scenario S07).


## Constraints & Gotchas

- **The header lives in `app.html`**, which both page routes render (`/app` including its empty state, and `/app/lists/{list_id}`); sidebar clicks swap only `#main-content`, so the count is current on a page load, as the PRD says. Derive the count and the "has any notice" test from `user` (a relationship on `User`, which the cascade needs anyway) rather than a new context variable at each render site (scenarios S01, S13).
- **The notices dialog also lives in `app.html`** and its content is requested when it opens; the response lists the notices as they were before marking and clears the header count with an out-of-band swap, so the count and the list agree (scenario S10). The dialog is not added to the close-on-success list in `app.html`.
- **Opening is a state change, so it is not a `GET`.** The route marks the user's unread notices read and returns the fragment in the same request, scoped to the session user with no id in the path, so there is nothing to forge (scenario S12).
- **Hook before the commit, not after.** Story S01's revoke route, story S03's registration conversion and story S04's assign route each commit once; the notice is added to that session so both land together or neither does (SC02). A revoke of a share already gone, a refused assignee and a refused share reach no hook (scenario S08).
- **The notice text is built from the snapshot at render time**, never by joining to the list or todo, because the revoke notice names a list the person can no longer open and the list or todo may be deleted later (scenario S04).
- **Registration commits the notices with the user row**, in story S03's conversion, because the redirect to `/app` renders the header at once (scenario S02).
- **Decision**: the route is `POST /api/notices/read` and the three texts are `{actor} shared "{list}" with you.`, `{actor} revoked your access to "{list}".` and `{actor} assigned you "{todo}" in "{list}".` – the PRD names no route or wording; changing any touches only the route, the text function and their tests.
- **Decision**: assigning a todo to yourself, or to the person it is already assigned to, raises no notice (scenario S06) – the PRD says "a todo was assigned to you" and an action on yourself or a no-op tells you nothing; raising one would change only the assign route's call.
- **Decision**: deleting a list raises no notice to its recipients (scenario S07) – FR8 names revoke, and deletion removes shares through a cascade, not a revoke; raising one would add a call in the list delete route.
- **Decision**: the header control appears only for a user who has at least one notice, read or not (scenario S13), so a user who never shares sees no new control (`docs/PRODUCT.md` principle "personal before collaborative") – an always-visible bell would change only the template.
- **Decision**: the notices list is newest first and shows every notice (scenarios S10, S11) – the PRD fixes no order or limit; a cap would change only the route's query.


## Implementation Plan

### Implementation Tasks

- **TI01** `Notice` exists in `src/app/database.py` with its own id, recipient, kind, snapshots, read flag and created time, and notices are deleted with their recipient
  - Relationship on `User` carries the cascade, as `ListShare` does (story S01's TI01).
  - **Verify**: `tests/test_notices.py#TestNoticeModel` – the cascade through `db_session.delete(...)` of the recipient user, and that a database holding the tables of stories S01 to S04 with rows gains `notices` through `create_all` with those rows unchanged
  - **SATISFIES**: SC01

- **TI02** One function in `src/app/core/` adds a notice for a recipient to the caller's session and returns nothing to commit separately, and one function renders a notice's text from its kind and snapshots
  - The texts of Constraints; the function adds, never commits (SC02).
  - **Verify**: `tests/test_notices.py#TestNoticeText` – one assertion per kind on the exact text, and that a notice added to a session which is rolled back does not exist afterwards
  - **SATISFIES**: SC02, S04

- **TI03** Sharing a list with a registered user and converting an invitation on registration each raise a "shared with you" notice for the recipient, in the commit that creates the share
  - Hooks the share route of `src/app/routes/shares.py` (story S01's TI03, story S02's TI02) and story S03's conversion function (its TI05); one notice per share the conversion creates.
  - **Verify**: `tests/test_notices.py#TestShareNotices` – scenarios S01 and S02 over the real routes, asserting the recipient's notice rows and the text, and the owner's none
  - **SATISFIES**: S01, S02, SC02

- **TI04** Revoking a share raises a "revoked" notice for the former recipient in the commit that deletes the share, and a revoke that finds no share raises none
  - Hooks the revoke route of `src/app/routes/shares.py` (story S01's TI03).
  - **Verify**: `tests/test_notices.py#TestRevokeNotices` – scenarios S03 and S04's revoke half, asserting rows and text and that the other recipient has none
  - **SATISFIES**: S03, S04, SC02

- **TI05** Assigning a todo to another person raises an "assigned" notice for the assignee in the commit that stores the assignment; self-assignment, an unchanged assignee and a refused assignee raise none
  - Hooks the assign route of `src/app/routes/todos.py` (story S04's TI02).
  - **Verify**: `tests/test_notices.py#TestAssignNotices` – scenarios S04's assign half, S05 and S06 over the real route, asserting rows and text
  - **SATISFIES**: S04, S05, S06, SC02

- **TI06** Nothing outside the three events, and no refused or empty event, raises a notice
  - **Verify**: `tests/test_notices.py#TestNoNotice` – scenarios S07 and S08 over the real routes, asserting the notices table holds no new row after each action
  - **SATISFIES**: S07, S08

- **TI07** `POST /api/notices/read` returns the signed-in user's notices newest first, marks them read, and clears the header count in the same response; a request with no session gets the 401 behavior
  - New `src/app/routes/notices.py`, included in `src/app/main.py`; the user comes from the session dependency of `src/app/core/deps.py`, never from the request.
  - **Verify**: `tests/test_notices.py#TestOpenNotices` – scenarios S10, S11 and S12 over the real route, asserting the fragment's notices and order, the cleared count in the response, the read flags afterwards, and the status without a session
  - **SATISFIES**: S10, S11, S12

- **TI08** The header shows the notices control with the unread count on both page routes for a user who has a notice, none for a user who has not, and the control opens the notices dialog
  - In `src/app/templates/app.html` plus a notices partial, reading from `user` (Constraints); the signed-out wait of scenario S09 rests on the stored row.
  - **Verify**: `tests/test_notices.py#TestHeaderCount` – scenarios S01 (header half), S09 (sign in through the login route, then load `/app`) and S13 asserting rendered HTML on `/app` and `/app/lists/{id}`, and the count absent after S10's reload
  - **SATISFIES**: S01, S09, S10, S13

- **TI09** Earlier tests still pass and the pre-sharing test files are untouched
  - **Verify**: `cmd: uv run pytest && test -z "$(git diff --name-only HEAD -- tests/test_auth.py tests/test_todos.py tests/test_todo_lists.py tests/test_integration.py)"` – the whole suite passes and none of those files is in the diff
  - **SATISFIES**: SC03

- **TI10** Only the notice function creates notice rows
  - **Verify**: `cmd: test -z "$(git grep -nE 'Notice\(' -- src/app/routes src/app/templates)"` – exits 0
  - **SATISFIES**: SC02

- **TI11** `docs/ARCHITECTURE.md` states `notices`, the notice routes and the four hook sites, and `docs/UBIQUITOUS_LANGUAGE.md` gains Notice and Unread rows in its Sharing table
  - **Verify**: `cmd: git grep -n "notices" -- docs/ARCHITECTURE.md && git grep -n "^| Notice |" -- docs/UBIQUITOUS_LANGUAGE.md && git grep -n "^| Unread |" -- docs/UBIQUITOUS_LANGUAGE.md` – all three match
  - **SATISFIES**: SC04


## Final Validation Checklist

- Run the app (`./run.sh`) and, in two browser sessions (owner and a second registered user), share a list, assign a todo, revoke, then reload as the second user, read the count, open the notices and reload again; HTMX swaps, the dialog and `app.js` are unchecked by the suite, which has no browser tests (`docs/ARCHITECTURE.md#testing`).
