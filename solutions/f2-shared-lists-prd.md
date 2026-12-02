# Product Requirements Document: Shared Lists

> **Source**: inline:sha256:95083c2c0484
> **Context**: Reverses the `docs/PRODUCT.md` Non-Goal "Multi-user sharing of lists" by explicit owner decision during discovery (2026-12-01): the product direction now includes sharing, invitations, roles and notifications as phases; only Phase 1 (view-only sharing) is committed here.
> **Related Assets**: none yet – the access model is left to an ADR (see Open Questions).


## Executive Summary

- **Problem**: A planner who wants another user of the app to see one of their lists has no way to do it; today they copy the list out or send a screenshot that is stale the moment an item changes.
- **Vision**: The person a list is shared with opens it in the app whenever they like and sees its current contents; the owner stays the only one who changes it and can take access back at any time.
- **Target Users**: Individual planners (owners) and the other registered users they share a list with (recipients).
- **Success Metrics**: Owners share lists instead of copying them (baseline 0 shares, target: every pilot user has shared or received at least one list); recipients actually open what is shared to them (target: every share opened at least once).

### Capabilities at a Glance

- **FR1: Share a list with a registered user** _(Must / P0)_ – the owner shares one list, read-only, with another registered user by their email.
- **FR2: Lists shared with me** _(Must / P0)_ – the recipient sees shared lists in their own sidebar section and opens and searches them read-only.
- **FR3: Read-only access for recipients** _(Must / P0)_ – the server refuses every change a recipient attempts, whatever the UI shows.
- **FR4: See and revoke shares** _(Must / P0)_ – the owner sees who a list is shared with and revokes each share; access ends on the recipient's next request.

### Scope Highlights
- **In scope**: Phase 1 only – share by email with an existing user, read-only recipient view, server-enforced read-only access, revoke.
- **Out of scope**: invitations for people without an account (Phase 2), edit rights and roles (Phase 3), notifications (Phase 4), link or public sharing, re-sharing by recipients.
- **MVP boundary**: Phase 1 – an owner shares one list read-only with another registered user and can revoke it.

### Key Constraints, Assumptions & Dependencies
- *Constraint:* Prototype for a handful of users, one SQLite file, no external services (`docs/PRODUCT.md` § Proportionality) – no email is sent in any phase that this PRD sketches.
- *Constraint:* HTML over the wire; no JSON endpoint (`todo-app/CLAUDE.md` Do Not / Never).
- *Open:* How access is modeled (the representation of a share and how every route checks it) is left to an ADR before planning.


## Problem Definition

### Problem Statement
Lists are private to their owner: every list query filters on the session user (`src/app/routes/todo_lists.py`, `src/app/routes/pages.py`; RULE-D02 in `docs/requirements-discovered.md`). A planner who wants a partner, flatmate or colleague who also uses the app to see a list – a shopping list, a trip checklist – has to copy it into a message or take a screenshot. The copy goes stale as soon as an item is added or completed, so the other person acts on old information or asks again.

### Target Users
- **Owner** – an individual planner (`docs/PRODUCT.md` persona) who wants one other person to follow a list without changing it.
- **Recipient** – another registered user of the app who needs to see that list's current contents when they choose.

### Desired Outcome
The recipient opens a shared list in the app and sees its current items, due dates and completion state, with no copies or screenshots. The owner remains the only person who changes the list and can end the recipient's access at any time. What remains of the old way: nothing for registered users; a person without an account still needs a copy until Phase 2 (invitations).

### Evidence & Context
- The request was a one-line idea ("let people share their lists") from the product owner; there is no usage data in a prototype.
- The product so far was explicitly personal (`docs/PRODUCT.md` Product Principles, Non-Goals, Decisions Log row "Lists are private to their owner"); this PRD reverses that: sharing in four phases becomes the product direction, and Phase 1 (view-only) is the committed slice.
- Registration already reveals whether an email has an account ("Email already registered", RULE-D06), which shapes FR1's error for an unknown email.


## Success Metrics

| Metric | Baseline | Target | How observed |
|--------|----------|--------|--------------|
| Lists shared instead of copied | 0 shares (no sharing exists) | Every pilot user has shared or received at least one list within two weeks of release | Count of shares in the database, checked by hand |
| Shared lists actually used by recipients | unknown | Every share opened by its recipient at least once within a week of being created | Asking the handful of pilot users (the app keeps no analytics; no tracking is added for this) |
| Owners keep control | unknown | No pilot user reports a recipient changing a list or keeping access after revoke | Asking the pilot users; FR3/FR4 tests as the standing check |


## Scope

### In Scope
- Phase 1: the owner shares a list read-only with another registered user identified by email (FR1).
- Phase 1: recipients see, open and search lists shared with them, read-only, in a separate sidebar section (FR2).
- Phase 1: the server refuses every change by a recipient (FR3).
- Phase 1: the owner sees who each list is shared with and revokes shares (FR4).

### Out of Scope
- **Invitations** for an email with no account (a pending share that activates on registration, in-app only, no email sent) – deferred to Phase 2.
- **Roles / edit rights** (a recipient who can add, edit or complete items) and a recipient leaving a shared list – deferred to Phase 3.
- **Notifications** (in-app notice to a recipient that a list was shared or revoked) – deferred to Phase 4; email notifications are excluded in every phase by the no-external-services fact.
- Link or public sharing, sharing with people who never register, re-sharing by recipients – rejected for this product direction (owner control and revoke depend on named recipients).
- Sharing individual items, or all of a user's lists at once.
- Ordering, colouring or renaming a shared list from the recipient's side.

### MVP Boundary
Phase 1: an owner shares a list, read-only, with another registered user by email; the recipient sees and opens it; the owner revokes it. The MVP ends there.

### Phases
The sharing direction, in the order it is meant to grow. Only Phase 1 is specified in this PRD; each later phase needs its own `clarify` amendment before planning.

| Phase | Intent | Must close before planning |
|-------|--------|----------------------------|
| 1 – View-only sharing (MVP) | Owner shares one list read-only with a registered user; revoke | This PRD |
| 2 – Invitations | Share with an email that has no account; the share waits and activates when that email registers | How a pending share is shown to the owner; whether it expires |
| 3 – Roles | A recipient may be given edit rights; a recipient can leave a shared list | Which actions an editor may take (delete the list? reorder?); who can revoke whom |
| 4 – Notifications | A recipient learns in the app that a list was shared with them or revoked | Where the notice appears; whether it persists after being read |


## Functional Requirements

### User Stories

| ID | Story | Acceptance Criteria | Priority |
|----|-------|---------------------|----------|
| US01 | As an owner, I want to share one of my lists with another user by their email, so that they can see it without me copying it | FR1 | Must / P0 |
| US02 | As a recipient, I want lists shared with me to appear in my app, so that I see their current contents when I choose | FR2 | Must / P0 |
| US03 | As an owner, I want recipients unable to change my list, so that I stay in control of it | FR3 | Must / P0 |
| US04 | As an owner, I want to see who a list is shared with and take access back, so that sharing is never permanent by accident | FR4 | Must / P0 |

### Feature Specifications

#### FR1: Share a list with a registered user
**Description**: From a list they own, the owner opens a share dialog, enters another user's email and confirms. The list becomes visible, read-only, to that user.

**Acceptance Criteria**:
- [ ] While the user owns the list, when they submit the share dialog with the email of another registered user, the app shall record a share for that user and show that email in the list's "Shared with" section.
- [ ] While a list is shared with one user, when the owner shares it with a second registered user, the app shall keep both shares (no limit on recipients per list).
- [ ] If the email has no account, then the app shall show "No account with that email" and record no share.
- [ ] If the email is the owner's own, then the app shall show "You already own this list" and record no share.
- [ ] If the list is already shared with that user, then the app shall show "Already shared with <email>" and record no second share.
- [ ] If the email is blank or not a valid email address, then the app shall show the same "Invalid email format" error the auth forms use and record no share.
- [ ] If the requester has no access to the list, then the app shall refuse the share as if the list did not exist (404) and record no share.
- [ ] If the requester is a recipient of the list, then the app shall refuse the share as FR3 refuses any recipient change, and record no share.

Email matching is exact, the same lookup login uses (RULE-D06); `Bob@example.com` does not match `bob@example.com` (GAP-D07 stays as it is).

**Inputs / Outputs**:
- **Inputs**: list id, recipient email (one form field, submitted with Enter).
- **Outputs**: a share record; the owner's "Shared with" section re-rendered, or an inline error alert.

**Priority**: Must / P0

#### FR2: Lists shared with me
**Description**: A recipient's sidebar has a "Shared with me" section, below their own lists, listing each list shared with them by name with the owner's email. Opening one shows its items read-only.

**Acceptance Criteria**:
- [ ] While a list is shared with the user, when they load the app, the app shall show that list in the "Shared with me" section with its name, colour, the owner's email and its incomplete-item count, ordered by list name.
- [ ] While a list is shared with the user, when they open it, the app shall show its items with title, note, due date, priority, completion, and the overdue and due-today styling, in the owner's order.
- [ ] While viewing a shared list, the app shall show no quick-add field, completion checkbox, edit, delete or drag controls, and no list edit or delete controls.
- [ ] While viewing a shared list, when the recipient searches it, the app shall filter its items by title as search does for own lists.
- [ ] While the owner changes a shared list (items, name, colour), when the recipient next loads or opens it, the app shall show the changed contents.
- [ ] If no list is shared with the user, then the app shall not show the "Shared with me" section.

**Inputs / Outputs**:
- **Inputs**: the session user; a shared list's id.
- **Outputs**: the sidebar section; the read-only list, both as the fragment the sidebar loads (`GET /api/lists/{list_id}`) and as the full page at `/app/lists/{list_id}`.

**Priority**: Must / P0

#### FR3: Read-only access for recipients
**Description**: A recipient's access is enforced on the server, not only by hidden controls.

**Acceptance Criteria**:
- [ ] If a recipient sends any change to a shared list or its items (create, update, toggle, delete or reorder an item; update, delete or reorder the list; share or revoke it), then the app shall refuse it and leave the data unchanged.
- [ ] If a user who is neither the owner nor a recipient requests a list or its items, then the app shall answer as today: the list as missing (404, page route redirects to `/app`).
- [ ] While a list is shared with the user, when they request one of its items singly (`GET /api/todos/{todo_id}`), the app shall return that item row read-only, without edit, delete, completion or drag controls.
- [ ] While a list is shared with the user, `GET /api/lists` shall keep returning only the lists the user owns.
- [ ] While a list is shared, the owner's own access shall be unchanged in every route.

**Inputs / Outputs**:
- **Inputs**: any list or todo request from a recipient.
- **Outputs**: a refusal with no data change.

**Priority**: Must / P0

#### FR4: See and revoke shares
**Description**: On a list they own, the owner sees a "Shared with" section listing each recipient's email with a revoke control.

**Acceptance Criteria**:
- [ ] While the owner views a list they own, the app shall show the email of every user it is shared with, or nothing when it is shared with no one.
- [ ] While a list is shared with a user, when the owner revokes that share, the app shall remove the share and that email from the "Shared with" section.
- [ ] While a share has been revoked, when the former recipient next loads the app or opens the list's URL, the app shall no longer show the list and shall treat its URL as a missing list (redirect to `/app`; 404 for list or item requests).
- [ ] While a list is shared, when the owner deletes the list, the app shall remove its shares with it, and former recipients shall see it disappear on their next load.
- [ ] If the share no longer exists when the owner revokes it (already revoked in another tab), then the app shall re-render the "Shared with" section without error.

**Inputs / Outputs**:
- **Inputs**: list id, recipient.
- **Outputs**: the "Shared with" section re-rendered; recipient access ended.

**Priority**: Must / P0

### User Flows
1. **Share**: owner opens a list → "Share" → enters a registered user's email → Enter → the email appears under "Shared with".
2. **Read**: recipient loads the app → "Shared with me" shows the list → opens it → reads and searches items, no edit controls.
3. **Revoke**: owner opens the list → "Shared with" → revoke beside an email → the email disappears; the recipient's next load no longer shows the list.
4. **Error**: owner enters an email with no account, their own email, or an email already shared with → inline error, nothing changes.
5. **Stale page**: recipient has a shared list open when access is revoked → their next request for it fails like a missing list and the existing error toast shows.

### UI Wireframes _(if applicable)_
- None. Design does not run before planning (Decisions Log); the share dialog and sidebar section follow the existing Shoelace dialogs and sidebar patterns.

### Data Requirements _(if applicable)_
- A share relates one list to one recipient user; at most one share per (list, recipient); removed with its list. How it is represented and checked is the open access-model decision.
- Schema changes need the database file recreated (`create_all`, no migrations – `docs/ARCHITECTURE.md` Key Constraints).


## Non-Functional Requirements

| Category | Requirement | Threshold / Target |
|----------|-------------|--------------------|
| Security | Recipients cannot change shared data | 100 % of mutating list and todo routes refuse a recipient, each covered by a test |
| Security | Revoke takes effect at once | 0 requests by the former recipient succeed after the revoke response |
| Security | No access for non-recipients | A user with no share gets the same response as for a missing list in every list and todo route |
| Usability | Sharing stays a quick action | One dialog, one email field, submitted with Enter |
| Performance | Sidebar with shared lists stays fast at prototype scale | `/app/lists/{id}` renders in under 300 ms locally with 20 own and 20 shared lists |


## Edge Cases

| Scenario | Expected Behavior | Recovery Path |
|----------|-------------------|---------------|
| Recipient has no own lists, only shared ones | `/app` shows the existing empty state with "Shared with me" in the sidebar | Recipient opens a shared list from the sidebar |
| Recipient has a shared list open when it is revoked or deleted | The next request for it fails as a missing list; the generic error toast shows | Reloading the app drops the list from the sidebar |
| Owner renames or recolours a shared list | Recipient sees the new name and colour on next load | None needed |
| Recipient's session expires while viewing | Same as today: redirect to login with `next` | Log in again |
| Same list shared with many users | All shares listed under "Shared with"; each revoked independently | None needed |


## Constraints & Assumptions

### Constraints
- Prototype, a handful of users, one SQLite file, no external services (`docs/PRODUCT.md` § Proportionality): no email is sent, no third-party identity or sharing service.
- Every route returns HTML fragments or `HX-*` headers, never JSON (`todo-app/CLAUDE.md`).
- No migrations: the share data requires recreating `todo.db` (`docs/ARCHITECTURE.md` Key Constraints).

### Assumptions
- Recipients are people the owner knows; with a handful of users, revealing that an email has no account is acceptable (registration already reveals it, RULE-D06).
- Owners share with a few people per list; no recipient limit is needed.
- Recipients are content with the owner's ordering of items and do not need to hide a shared list in Phase 1.

### Dependencies

| Dependency | Why It Matters |
|------------|----------------|
| ADR on the access model | Every route's ownership check (RULE-D02, RULE-D03) changes; planning needs the chosen model first |
| Existing auth and session handling | Shares are tied to registered accounts and the session user |


## Open Questions

- How is access to a list modeled and checked in every route – a share table beside `user_id` ownership, a membership table that also holds the owner, or a role column ready for Phase 3 – given that today every route filters on `TodoList.user_id`? (For `decide`.)
- Should a recipient's refused change – to an item, to the list, or a share or revoke attempt – answer 404 (like a missing list) or 403 (like today's foreign todo, GAP-D08)? A user with no access always gets 404. (For `decide` with the access model, or `plan`.)
- Area to revisit: Phase 2 invitations – whether a pending share expires, and how the owner sees it; sharpened by Phase 1 use.
- Area to revisit: Phase 3 roles – the action set of an editor; sharpened once view-only sharing is in use.


## Decisions Log

| Decision | Rationale | Alternatives Considered |
|----------|-----------|-------------------------|
| Reverse the Product Non-Goal "Multi-user sharing of lists": sharing, invitations, roles and notifications are the product direction (in phases); keep rejecting link/public sharing and re-sharing | Explicit owner decision in discovery; the product direction now includes sharing | Keep the Non-Goal and stop; drop the Non-Goal entirely |
| Cover the whole sharing direction in phases (sharing, invitations, roles, notifications); specify only Phase 1 | Owner wants the direction visible; detail for later phases would be guesses before Phase 1 is used | MVP only with everything else out; full FRs for every phase |
| MVP boundary: view-only sharing between registered users, with revoke | Smallest slice that removes copying for users who already have accounts | MVP plus edit rights; share by link |
| Only the owner shares a list; recipients cannot re-share | "Anyone can share" was probed: it meant any user can share their own lists; re-sharing would undercut owner control and revoke | Recipients re-share; anyone with a link |
| Unknown email gets an explicit "No account with that email" | Registration already reveals whether an email has an account (RULE-D06); a neutral message protects nothing and confuses a handful of users who know each other | Neutral "If an account exists, it has been shared" message (recommended, rejected by the owner) |
| Email matching is exact, as login does | One lookup rule across the app; GAP-D07 is a separate question | Case-insensitive matching for sharing only |
| Shared lists sit in their own "Shared with me" sidebar section, by list name | Keeps the owner's own order (`position`) untouched and makes ownership visible | Mixed into the user's own lists |
| Access model left open | Binds every route and Phase 3; costly to reverse; owner wants it decided separately | Decide it inside this PRD |
| Design does not run before planning | Owner's call for this lab; the new UI reuses existing dialog and sidebar patterns | Wireframes first (catalog exercise X2) |
