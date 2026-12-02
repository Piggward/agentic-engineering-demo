# Invitations

**Plan**: docs/specs/let-people-share-their-lists/plan.json
**Story-ID**: S03

## Feature Overview and Goal

**Intent**: An owner who wants to share a list with someone who has not registered yet stops waiting for them: the owner invites the email in the same dialog, and the access is there the moment that person registers.

**Expected Outcomes** (the mechanics are the scenarios'):

- [OC01] An owner shares to an email with no account, choosing the role, sees the invitation as pending, and can revoke it.
- [OC02] When that email registers, every pending invitation for it becomes a share with the invited role, and the new user finds the lists under "Shared with me".
- [OC03] A pending invitation grants nothing and only the owner manages it, and a converted share is enforced like any other share.


## Required Context

- `docs/specs/let-people-share-their-lists/prd.md#fr6-invitations-for-people-without-an-account` – pending state, the "pending" label, the no-email notice, conversion on registration, revoke, one invitation per email
- `docs/specs/let-people-share-their-lists/prd.md#fr1-share-a-list-with-a-registered-user` – validation messages and order the invitation path sits behind
- `docs/specs/let-people-share-their-lists/prd.md#fr2-see-and-revoke-a-lists-shares` – the shares view, the private line, the vanished-share rule the invitation revoke mirrors
- `docs/specs/let-people-share-their-lists/prd.md#data-requirements` – the invitation is a new table; no change to existing tables
- `docs/specs/let-people-share-their-lists/prd.md#non-functional-requirements` – access decided on the server, non-sharers' answers unchanged, existing `todo.db` keeps working
- `docs/specs/let-people-share-their-lists/s01-view-only-sharing.md` – shares routes, shares view, access function and tests this story extends; its scenario numbers are cited as "story S01's S<NN>"
- `docs/specs/let-people-share-their-lists/s02-editor-role.md` – the role picker, role values, owner-only rules and role matrix test this story reuses; cited as "story S02's S<NN>"
- `docs/adrs/ADR-001-per-list-access-grant.md#decision` – pending invitations get their own table, `list_shares` stays recipient-keyed
- `docs/UBIQUITOUS_LANGUAGE.md#sharing` – invitation, share, owner, recipient, role; no synonyms in code, UI or tests
- `docs/ARCHITECTURE.md#key-constraints` – no migrations, SQLite foreign keys off, HTML over the wire


## Acceptance Scenarios

Names: owner `owner@example.com`; `bob@example.com`, `carol@example.com` and `dave@example.com` are registered; `newbie@example.com` and `late@example.com` have no account yet. "The shares view" is story S01's scenario S07.

- **S01 [OC01] Sharing to an email with no account stores a pending invitation**
  - **Given** owner owns "Groceries" and no user is registered as `newbie@example.com`
  - **When** the owner submits only `newbie@example.com` in the sharing dialog
  - **Then** no share is created, one pending invitation for newbie with the role viewer exists, the shares view lists newbie as pending with the role viewer, and the owner is told that newbie must register with that email because the app sends no email

- **S02 [OC01] An invitation carries the chosen role**
  - **Given** owner owns "Groceries" and no user is registered as `newbie@example.com`
  - **When** the owner submits `newbie@example.com` with the role editor chosen
  - **Then** the pending invitation holds the role editor and the shares view lists newbie as pending with the role editor

- **S03 [OC01] A role other than viewer or editor stores no invitation**
  - **Given** owner owns "Groceries" and no user is registered as `newbie@example.com`
  - **When** the owner submits `newbie@example.com` with the role `admin`
  - **Then** no invitation is stored and the owner sees "Role must be viewer or editor."

- **S04 [OC01] Empty, malformed and own emails store no invitation**
  - **Given** owner owns "Groceries"
  - **When** the owner submits an empty email, `not-an-email`, and `owner@example.com`
  - **Then** no invitation is stored, and the owner sees "Invalid email format" for the first two and "You already own this list." for the third

- **S05 [OC01] Inviting the same email twice keeps one invitation**
  - **Given** "Groceries" holds a pending invitation for `newbie@example.com` with the role viewer
  - **When** the owner submits `newbie@example.com` again with the role editor chosen
  - **Then** exactly one pending invitation remains, its role is still viewer, and the owner sees "Already invited."

- **S06 [OC01] An email with an account is still shared with directly**
  - **Given** owner owns "Groceries" and bob is registered
  - **When** the owner submits `bob@example.com`
  - **Then** bob holds a share and no invitation exists

- **S07 [OC01] A list with only a pending invitation is not shown as private**
  - **Given** "Groceries" has a pending invitation for newbie and no shares
  - **When** the owner opens its sharing dialog
  - **Then** the shares view lists newbie as pending with a revoke control and does not show the line saying the list is private

- **S08 [OC01] Revoking a pending invitation deletes it**
  - **Given** "Groceries" holds pending invitations for newbie and late
  - **When** the owner revokes newbie's invitation, and then newbie registers
  - **Then** the invitation is deleted and gone from the shares view, late's invitation is untouched, and registering newbie creates no share

- **S09 [OC01] Revoking an invitation that is already gone changes nothing**
  - **Given** a revoke request names an invitation that no longer exists on "Groceries" (revoked in another tab, or converted because newbie registered meanwhile)
  - **When** the owner's request arrives
  - **Then** nothing changes, a share the invitation became stays, and the owner sees the up-to-date shares view

- **S10 [OC01,OC03] Only the owner revokes an invitation**
  - **Given** "Groceries" is shared with bob as an editor and with carol as a viewer, holds a pending invitation for newbie, and dave has no share
  - **When** bob, carol and dave each try to revoke newbie's invitation
  - **Then** bob and carol get 403, dave gets the missing-list answer (404), and the invitation remains

- **S11 [OC02] Registering turns the invitation into a share with the invited role**
  - **Given** "Groceries" holds a pending invitation for `newbie@example.com` with the role editor
  - **When** someone registers as `newbie@example.com`, and then the owner opens the shares view
  - **Then** newbie holds a share of "Groceries" with the role editor, the invitation no longer exists, the shares view lists newbie as an editor and not as pending, and newbie, signed in by the registration, sees "Groceries" under "Shared with me" with `owner@example.com`

- **S12 [OC02] One registration converts every invitation for that email and no other**
  - **Given** newbie is invited to "Groceries" by the owner as an editor and to "Trip" by carol as a viewer, and late is invited to "Groceries"
  - **When** newbie registers
  - **Then** newbie holds an editor share of "Groceries" and a viewer share of "Trip", and late's invitation is still pending

- **S13 [OC02,OC03] A converted share enforces its role**
  - **Given** newbie registered with invitations to "Groceries" as an editor and to "Trip" as a viewer, each holding a todo
  - **When** newbie updates the todo in "Groceries" and the todo in "Trip"
  - **Then** the "Groceries" update applies and the "Trip" update answers 403 and changes nothing

- **S14 [OC02] A failed registration converts nothing**
  - **Given** "Groceries" holds a pending invitation for `newbie@example.com`
  - **When** registration is submitted for that email with mismatched passwords, and then with a password under six characters
  - **Then** each attempt is refused with its existing message, newbie has no account, and the invitation is still pending

- **S15 [OC02] Email matching is exact**
  - **Given** "Groceries" holds a pending invitation for `newbie@example.com`
  - **When** someone registers as `Newbie@example.com`
  - **Then** no share is created and the invitation is still pending

- **S16 [OC01] Deleting a list deletes its invitations**
  - **Given** "Groceries" holds a pending invitation for newbie
  - **When** the owner deletes "Groceries", and then newbie registers
  - **Then** the invitation is gone and registering creates no share and no error

- **S17 [OC03] A pending invitation grants no access**
  - **Given** "Groceries" holds a pending invitation for `newbie@example.com`, and dave is registered
  - **When** dave requests "Groceries", one of its todos, and loads the app
  - **Then** the list answers 404, the todo 403, and "Groceries" is absent from dave's sidebar – the answers for no access


## Structural Criteria

- **SC01** Persistence adds only the `list_invitations` table (own id, list, email, role, created time, unique on list and email); no existing table or column changes, and a database holding the tables of stories S01 and S02 with rows gains it through `create_all` with those rows intact.
- **SC02** The invitation routes and the registration conversion decide access through story S01's access function and story S02's role rules, and no route compares `TodoList.user_id` or a role string itself (story S01's SC02 holds after this diff).
- **SC03** Every write route under `/api/lists` and `/api/todos`, the new invitation revoke included, is covered by story S02's role matrix test, and that test still fails when a write route is missing from its table (story S02's SC01).
- **SC04** Existing tests for registration, lists, todos, access and shared views pass; the only edits to earlier tests are the Phase 1 unknown-email test this story supersedes and the new route's row in each route table, story S01's in `tests/test_sharing_enforcement.py` and story S02's role matrix (Constraints).
- **SC05** The architecture document and the glossary describe invitations: `list_invitations` is named and the Invitation row no longer says "(Phase 2)".


## Scope & Boundaries

### Work Areas
- `src/app/database.py` – `ListInvitation` model and its cascade from `TodoList`
- `src/app/core/` – the function that turns an email's invitations into shares
- `src/app/routes/shares.py` – unknown email stores an invitation, invitation revoke, shares view data
- `src/app/routes/auth.py` – registration converts invitations in its commit
- `src/app/templates/` – pending entries with role and revoke control in the shares view, the no-email notice
- `tests/test_invitations.py` (new); `tests/test_shares.py` (superseded unknown-email test); `tests/test_editor_role.py` (matrix rows)
- `docs/ARCHITECTURE.md`, `docs/UBIQUITOUS_LANGUAGE.md`

### What We're NOT Doing
- Email delivery of any kind – the owner is told to pass the word on (PRD Out of Scope, no external services).
- Changing the role of a pending invitation – the owner revokes it and invites again (scenario S05 keeps the first role).
- A notice for the recipient when an invitation becomes a share – story S05 raises "shared with you" from the share the conversion creates.
- Converting on any path but registration – `seed_demo_data` creates a fixed demo user directly and tests build users through `db_session`.
- Case-insensitive email matching – exact, as login (PRD Open Questions; scenario S15).
- Showing the owner's pending invitations to recipients, or letting an editor invite – the shares view and every share action stay owner-only (story S01's S07, story S02's S12).
- A bulk invite or an invitation expiry – one email per submit, and a pending invitation lasts until registered, revoked or its list deleted.


## Architecture Decision

**Approach**: a `list_invitations` table keyed by list and email, plus one function that turns an email's invitations into shares, called by registration in the commit that creates the user. See ADR: `docs/adrs/ADR-001-per-list-access-grant.md`
**Why this over the floor**: the floor, keeping story S01's error for an unknown email, is ruled out by FR6; ADR-001 gives invitations their own table because `list_shares` rows name a recipient user that does not exist yet.


## Constraints & Gotchas

- **This story supersedes story S01's S02.** The PRD's FR1 message "No account with that email. Invitations are not available yet." is the Phase 1 answer; FR6 replaces it. The unknown-email test in `tests/test_shares.py#TestShareRoutes` (found by that message text) is rewritten to assert the invitation instead, and story S02's check that `tests/test_shares.py` is untouched no longer applies to it. No other earlier test changes except the role matrix's new rows.
- **Registration auto-logs in and redirects to `/app`** (`src/app/routes/auth.py#register`), so the conversion must be committed with the user row before the response, or the new user's first page shows no shared lists (scenario S11). A refused registration returns before the user row exists and must leave invitations alone (scenario S14).
- **Order of checks in the share route**: access (owner only) is decided before the email is read, as in story S01's TI03; then email format, own email, role, a registered user (share, as story S01 and story S02), and only then the invitation. A non-owner never learns whether an email has an account or a pending invitation.
- **SQLite foreign keys are off**, so invitations die with their list through ORM `cascade="all, delete-orphan"` on `TodoList`, as story S01's cascades do; the owner user's deletion reaches them through the lists.
- **Refuse by "not allowed", never by "is viewer".** The invitation revoke refuses any role below owner (403) and a user with no access gets 404, per story S02's Constraints.
- **Validation errors are 200 responses** of `partials/error.html` (story S01's Constraints), and the dialog stays open. The pending notice is an outcome, not an error: it must not read as a failure to the owner.
- **Decision**: the owner's notice reads "Invitation pending. The app sends no email, so ask the person to register with that address." and a repeated invitation reads "Already invited." – the PRD fixes the content of the first, not its words, and names no message for the second; changing either touches only the route's text and its tests.
- **Decision**: a repeated invitation keeps the first role and stores nothing (scenario S05), as story S02 does for a repeated share – the PRD says only that one invitation is kept; letting the second submit change the role would change only the share route.
- **Decision**: the invitation revoke is `DELETE /api/lists/{list_id}/invitations/{invitation_id}`, addressing the invitation by its own id, and a vanished invitation answers the up-to-date shares view as a vanished share does (story S01's S09) – the PRD gives the vanished rule only for shares; changing the route shape touches only the route and its tests.
- **Decision**: a share made from an invitation is created at registration time, so "Shared with me" orders it by that moment (story S01's S12) – the PRD orders by share creation; keeping the invitation's time would change only the conversion.
- **Decision**: the line saying the list is private shows only when a list has neither shares nor pending invitations (scenario S07) – FR2 says "private" for a list without recipients and a pending invitation is not a recipient; showing it beside a pending entry would change only the template.


## Implementation Plan

### Implementation Tasks

- **TI01** `ListInvitation` exists in `src/app/database.py` with its own id, list, email, role and created time, unique on (list, email), and invitations are deleted with their list
  - Relationship on `TodoList` carries the cascade, as story S01's TI01 does for `ListShare`.
  - **Verify**: `tests/test_invitations.py#TestInvitationModel` – asserts the unique pair, the cascade through `db_session.delete(...)` of the list and of the owner user, and that a database holding the tables of stories S01 and S02 with rows gains `list_invitations` through `create_all` with those rows unchanged
  - **SATISFIES**: S16, SC01

- **TI02** Sharing to an email with no account stores a pending invitation with the chosen role (`viewer` default); a repeated email keeps the first invitation; format, own-email and role refusals store nothing; an email with an account is shared as before
  - Extends the share route of story S01's TI03 and story S02's TI02, in the check order of Constraints; the dialog still completes in one submit. The Phase 1 unknown-email test is rewritten here.
  - **Verify**: `tests/test_invitations.py#TestInviteRoutes` – S01 to S06 and S17, asserting status, message text and the rows read back; and `tests/test_shares.py#TestShareRoutes` – the rewritten unknown-email test asserts an invitation and no share
  - **SATISFIES**: S01, S02, S03, S04, S05, S06, S17

- **TI03** The owner revokes a pending invitation; a vanished invitation changes nothing and answers the shares view; a non-owner is refused
  - New route in `src/app/routes/shares.py`; access through story S01's function, refusing any role below owner.
  - **Verify**: `tests/test_invitations.py#TestInvitationRevoke` – S08 (the registration half asserts no share is created), S09 over both ways an invitation vanishes, S10 with status and rows read back
  - **SATISFIES**: S08, S09, S10, SC02

- **TI04** The shares view lists each pending invitation as "pending" with its role and a revoke control, and shows the private line only when there are neither shares nor invitations
  - Extends the shares view partial of story S01's TI03 and the role display of story S02's TI05; pending entries carry no role-change control.
  - **Verify**: `tests/test_invitations.py#TestSharesViewPending` – S01 and S02 (view half), S07, S11 (the converted entry reads as its role and not pending), asserting rendered HTML
  - **SATISFIES**: S01, S02, S07, S11

- **TI05** One function turns every invitation for an email into a share with the invited role and deletes the invitation, and registration calls it in the commit that creates the user
  - Function in `src/app/core/`, so story S05 has one place to hook the share an invitation becomes; `src/app/routes/auth.py#register` calls it after the existing checks, matching the email exactly.
  - **Verify**: `tests/test_invitations.py#TestRegistrationConversion` – S11 (shares, the removed invitation, and newbie's `/app` page listing "Groceries" under "Shared with me"), S12, S14, S15, S16's registration half; and `tests/test_invitations.py#TestConvertedShareRole` – S13 over the real todo routes
  - **SATISFIES**: S11, S12, S13, S14, S15, S16

- **TI06** The role matrix covers the new write route
  - Add the invitation revoke to story S02's matrix in `tests/test_editor_role.py#TestRoleMatrix` and to story S01's route table in `tests/test_sharing_enforcement.py`; both still enumerate write routes from the route table.
  - **Verify**: `tests/test_editor_role.py#TestRoleMatrix` – expected status per route and role for owner, editor, viewer and no access; removing the new route's row fails it
  - **SATISFIES**: SC03, S10

- **TI07** Earlier tests still pass and only the named edits touched them
  - **Verify**: `cmd: uv run pytest && test -z "$(git diff --name-only HEAD -- tests/test_auth.py tests/test_todos.py tests/test_todo_lists.py tests/test_integration.py tests/test_access.py tests/test_shared_views.py)"` – the whole suite passes and none of those files is in the diff
  - **SATISFIES**: SC04

- **TI08** No route decides access itself
  - **Verify**: `cmd: test -z "$(git grep -nE 'def _verify_list_access|TodoList\.id == list_id, TodoList\.user_id' -- src/app/routes)"` – exits 0 (story S01's TI08 pattern; owner-only collection queries stay)
  - **SATISFIES**: SC02

- **TI09** `docs/ARCHITECTURE.md` states `list_invitations`, the invitation routes and the conversion on registration, and `docs/UBIQUITOUS_LANGUAGE.md` drops "(Phase 2)" from the Invitation row
  - **Verify**: `cmd: git grep -n "list_invitations" -- docs/ARCHITECTURE.md && test -z "$(git grep -n '^| Invitation |.*Phase 2' -- docs/UBIQUITOUS_LANGUAGE.md)"` – the architecture document names the table and the glossary row no longer carries the phase
  - **SATISFIES**: SC05


## Final Validation Checklist

- Run the app (`./run.sh`) and, in a browser as owner, share a list to an email with no account as an editor, read the pending entry and the notice, then register that email in a second browser session and open the list from "Shared with me"; HTMX swaps, the dialog and `app.js` are unchecked by the suite, which has no browser tests (`docs/ARCHITECTURE.md#testing`).
