# Product Requirements Document: Shared Lists

> **Source**: inline:sha256:95083c2c0484
> **Context**: Course foundation lab, feature `let people share their lists`. Overturns the sharing Non-Goal in `docs/PRODUCT.md` on purpose (see Decisions Log).
> **Related Assets**: `docs/PRODUCT.md` (Non-Goals, Proportionality), `docs/ARCHITECTURE.md` (ownership checks, no migrations). No ADR and no wireframes yet.


## Executive Summary

> **Human review entry point**: this section alone must convey *what is being built, for whom, why, and what is explicitly not in scope*, in ≤1 rendered page.

- **Problem**: A list can be seen by its owner only, so a planner who shares a household or a small group of people with someone else forwards screenshots or retypes tasks, and the copy goes stale at once.
- **Vision**: An owner can give another registered person read access to a list, see who has it, and take it back, while every list stays private by default.
- **Target Users**: Individual planners who keep a list that one other person needs to see (the owner who shares, the recipient who views).
- **Success Metrics**: At least 2 of the registered users have shared a list within 2 weeks of release; 0 successful writes by a view-only recipient; 100% of revoked shares answer "not found" on the next request.

### Capabilities at a Glance

- **FR1: Share a list with a registered user** _(Must / P0)_ – the owner enters an email and the recipient gets view-only access.
- **FR2: See and revoke a list's shares** _(Must / P0)_ – the owner sees who has access and removes it.
- **FR3: Shared-with-me lists** _(Must / P0)_ – the recipient finds and opens shared lists, read-only.
- **FR4: View-only enforcement** _(Must / P0)_ – a recipient can read a shared list and change nothing in it.
- **FR5: Editor role** _(Should / P1, Phase 2)_ – the owner can share with edit rights on todos.
- **FR6: Invitations for people without an account** _(Should / P1, Phase 2)_ – a share to an unknown email waits until that email registers.
- **FR7: Todo assignment** _(Could / P2, Phase 3)_ – an owner or editor assigns a todo to a person with access.
- **FR8: Notifications** _(Could / P2, Phase 3)_ – in-app notice of shares and changes, shown on the next page load.

### Scope Highlights
- **In scope**: the whole sharing direction in three phases (Phase 1 = MVP: FR1–FR4; Phase 2: editor role, invitations; Phase 3: assignment, notifications).
- **Out of scope**: public or link-based sharing, realtime updates, email delivery, teams or workspaces, workflows and reporting.
- **MVP boundary**: Phase 1 only: view-only sharing between registered users, plus revoke.

### Key Constraints, Assumptions & Dependencies
- *Constraint:* no schema migrations, so persistence is a new table that `create_all` adds and no existing column changes (`docs/PRODUCT.md`, `docs/ARCHITECTURE.md`).
- *Constraint:* no realtime and no external services, so there is no email delivery and no live updates (`docs/PRODUCT.md`).
- *Assumption:* the only way to name a person is the email they registered with (login matches it exactly today).


## Problem Definition

### Problem Statement
Lists belong to one owner and no other user can see them (`docs/ARCHITECTURE.md`, RULE-D02 in `docs/requirements-discovered.md`). A planner who shares a household, a trip or a small project with someone has no way to show that person a list, so the list is copied by hand or described in a message. The copy is out of date the moment a todo is completed. If nothing changes, the planner keeps a second, stale copy or stops using the app for anything shared.

### Target Users
- **Owner**: an individual planner who keeps a list that one other person also needs to see.
- **Recipient**: a registered user who needs to look at someone else's list without being able to change it.

### Desired Outcome
An owner gives a registered person read access to a list in one dialog and takes it back in one click. The recipient sees the current state of the list whenever they open it, with no copy to maintain. Lists stay private until the owner shares them, so the personal-first behavior of the app is unchanged for everyone who never shares.

### Evidence & Context
- Sharing is today an explicit Non-Goal and a Decisions Log entry in `docs/PRODUCT.md`. The requester overturns it for this direction (Decisions Log below).
- The app is a learning prototype for a handful of users on one SQLite file (`docs/PRODUCT.md`, Proportionality), so every capability is sized for that.
- Ownership is checked per route by filtering on `TodoList.user_id`, and todos are authorized through their parent list (`docs/ARCHITECTURE.md`). Sharing adds a second way to be allowed, so it touches every list and todo route.


## Success Metrics

| Metric | Baseline | Target | How observed |
|--------|----------|--------|--------------|
| Registered users who have shared at least one list | 0 (sharing impossible) | at least 2 users within 2 weeks of release | count of distinct owners in the shares table |
| Successful writes by a view-only recipient to a shared list | not applicable | 0 | automated tests over every list and todo write route |
| Requests to a revoked list answered as "not found" | not applicable | 100% from the next request | automated test: revoke, then request the list as the former recipient |


## Scope

### In Scope
- Phase 1 (MVP): owner shares a list with a registered user by email, view-only; owner sees the shares and revokes them; recipient finds and opens shared lists read-only; the server enforces view-only.
- Phase 2: an editor role (recipient can change todos); invitations for emails with no account yet.
- Phase 3: assignment of a todo to a person with access; in-app notifications.

### Out of Scope
- Public or link-based sharing of a list (anyone with the URL).
- Realtime updates between users and live presence (no websockets, `docs/PRODUCT.md`).
- Sending email of any kind, including invitation emails (no external services, `docs/PRODUCT.md`).
- Teams, workspaces and organizations as owners of lists.
- Workflows and reporting (stay Non-Goals under "Team or project management features").
- Re-sharing by a recipient, and transfer of ownership.
- Deferred past the MVP, kept in this PRD as later scope: FR5 to FR8.

### MVP Boundary
Phase 1: view-only sharing between registered users, plus revoke (FR1 to FR4). Nothing in Phase 2 or 3 ships with it, and Phase 1 leaves no hook in the UI that promises them.


## Functional Requirements

### User Stories

| ID | Story | Acceptance Criteria | Priority |
|----|-------|---------------------|----------|
| US01 | As an owner, I want to share a list with another registered person, so that they can see it without a copy from me. | FR1 criteria | Must / P0 |
| US02 | As an owner, I want to see who can see my list and take access away, so that a list is private again when I decide. | FR2 criteria | Must / P0 |
| US03 | As a recipient, I want to find the lists shared with me and open one, so that I see the owner's current todos. | FR3 and FR4 criteria | Must / P0 |
| US04 | As an owner, I want a recipient to be unable to change my list, so that sharing it is safe. | FR4 criteria | Must / P0 |
| US05 | As an owner, I want to let a trusted person edit todos in a shared list, so that we can keep it together. | FR5 criteria | Should / P1 |
| US06 | As an owner, I want to share with someone who has not registered yet, so that I do not have to wait for them. | FR6 criteria | Should / P1 |
| US07 | As an owner or editor, I want to assign a todo to a person with access, so that it is clear who does it. | FR7 criteria | Could / P2 |
| US08 | As a recipient, I want to be told when a list is shared with me or changes, so that I do not have to check. | FR8 criteria | Could / P2 |

### Feature Specifications

#### FR1: Share a list with a registered user
**Description**: The owner of a list shares it with one registered user, identified by email, with view-only access. Only the owner can share. A recipient cannot share the list onward.

**Acceptance Criteria**:
- [ ] While the user owns the list, when they submit the email of a registered user other than themselves, the system shall create a view-only share of that list for that user and show the user in the list's shares.
- [ ] If the email matches no registered user, then the system shall create no share and show the message "No account with that email. Invitations are not available yet."
- [ ] If the email belongs to the owner, then the system shall create no share and show the message "You already own this list."
- [ ] If the list is already shared with that user, then the system shall create no second share and show the message "Already shared with this person."
- [ ] If the email is empty or not a valid email, then the system shall create no share and show the same "Invalid email format" error the login form uses.
- [ ] If the requester is a recipient of the list, then the system shall create no share and answer 403. If the requester has no access to the list, then the system shall create no share and answer as for a missing list.

**Inputs / Outputs**:
- **Inputs**: list id, recipient email.
- **Outputs**: a share record (list, recipient, created time); updated shares view or an error message in the existing alert fragment.

**Priority**: Must / P0

#### FR2: See and revoke a list's shares
**Description**: The owner sees every user a list is shared with and can revoke each share. Revoking takes effect immediately.

**Acceptance Criteria**:
- [ ] While the user owns the list, when they open its sharing dialog, the system shall show the email of every recipient with a revoke control, or a line saying the list is private.
- [ ] When the owner revokes a share, the system shall delete it and remove that user from the shares view.
- [ ] While a share is revoked, when the former recipient requests the list or one of its todos, the system shall give the answer they get today for a list or todo that is not theirs (404 for the list, 403 for a todo).
- [ ] While a share is revoked, when the former recipient loads the app, the system shall not list that list in their sidebar.
- [ ] If the share to revoke does not exist (already revoked in another tab), then the system shall change nothing and show the up-to-date shares view.
- [ ] If the requester is a recipient of the list, then the system shall revoke nothing and answer 403. If the requester has no access to the list, then the system shall revoke nothing and answer as for a missing list.

**Inputs / Outputs**:
- **Inputs**: list id, share (recipient) id.
- **Outputs**: updated shares view; the share record deleted.

**Priority**: Must / P0

#### FR3: Shared-with-me lists
**Description**: A recipient finds lists shared with them in a separate sidebar section, opens one, and sees its todos and the owner's email.

**Acceptance Criteria**:
- [ ] While at least one list is shared with the user, when they load the app, the system shall show those lists in a "Shared with me" sidebar section, apart from their own lists, each with the owner's email.
- [ ] When the recipient opens a shared list, the system shall show its todos in the owner's order with title, note, due date, priority and completion, and the owner's email.
- [ ] While the recipient views a shared list, when they search it, the system shall return matching todos as for an own list.
- [ ] While no list is shared with the user, the system shall show no "Shared with me" section.
- [ ] While several lists are shared with the user, the system shall order them by the time the share was created, oldest first.
- [ ] While the user has no own list and at least one shared list, when they open `/app`, the system shall show the existing empty state together with the "Shared with me" section, and shall not open a shared list automatically.
- [ ] When the owner deletes a shared list, the system shall remove its shares, so the list disappears from the recipient's sidebar and a request for it is answered as for a missing list.

**Inputs / Outputs**:
- **Inputs**: session user, list id.
- **Outputs**: sidebar section, read-only list page, search results.

**Priority**: Must / P0

#### FR4: View-only enforcement
**Description**: The server, not only the UI, makes a view-only recipient unable to change anything in a shared list.

**Acceptance Criteria**:
- [ ] While a list is shared view-only with the user, when they send any request that creates, updates, toggles, deletes or reorders a todo in it, the system shall answer 403 and change nothing.
- [ ] While a list is shared view-only with the user, when they send any request that renames, recolors or deletes the list, or shares or revokes it, the system shall answer 403 and change nothing.
- [ ] While the user's sidebar reorder request names the id of a list shared with them, the system shall ignore that id as it ignores any list the user does not own, and shall not reorder the list.
- [ ] While the user views a shared list, the system shall show no add, edit, delete, toggle, drag handle or share controls for it.
- [ ] If the user has no share on a list they do not own, then the system shall keep today's answers: 404 (or a redirect to `/app` on the page route) for the list, and 403 for a todo in it.

**Inputs / Outputs**:
- **Inputs**: any list or todo request from a user who is not the owner.
- **Outputs**: 403 for a recipient's write, today's answers for a user with no access (unchanged for people who never share), no database change in both cases.

**Priority**: Must / P0

#### FR5: Editor role
**Description**: Phase 2. The owner chooses viewer or editor when sharing, and can change the role afterwards. An editor can create, edit, toggle and delete todos in the list, and cannot reorder todos, rename, delete, reorder or share the list. Only the owner reorders.

**Acceptance Criteria**:
- [ ] While the user is an editor of a list, when they create, update, toggle or delete a todo in it, the system shall apply the change and show it to the owner on their next load.
- [ ] While the user is an editor, when they try to reorder todos, or rename, delete, reorder or share the list, the system shall answer 403.
- [ ] When the owner changes a recipient's role, the system shall apply it from the next request.
- [ ] If two users change the same todo, then the system shall keep the later write, as todos already behave with one user in two tabs.

**Inputs / Outputs**:
- **Inputs**: role choice per share.
- **Outputs**: role on the share record; permitted writes.

**Priority**: Should / P1

#### FR6: Invitations for people without an account
**Description**: Phase 2. Sharing to an email with no account stores a pending invitation that becomes a share when someone registers with that email. No email is sent.

**Acceptance Criteria**:
- [ ] When the owner shares with an email that has no account, the system shall store a pending invitation, list it as "pending" in the shares view and tell the owner that the person must register with that email, because the app sends no email.
- [ ] When a user registers with an email that has a pending invitation, the system shall turn it into a share with the invited role.
- [ ] When the owner revokes a pending invitation, the system shall delete it.
- [ ] If the same email is invited twice to the same list, then the system shall keep one pending invitation.

**Inputs / Outputs**:
- **Inputs**: email, role.
- **Outputs**: pending invitation record; share on registration.

**Priority**: Should / P1

#### FR7: Todo assignment
**Description**: Phase 3. An owner or editor assigns a todo to one person with access to its list, and the assignee is shown on the todo. Replaces the "assignment" part of the existing Non-Goal for team features.

**Acceptance Criteria**:
- [ ] When an owner or editor assigns a todo to a person with access, the system shall show the assignee on the todo.
- [ ] When a share is revoked, the system shall clear that person's assignments in the list.
- [ ] If the chosen person has no access to the list, then the system shall refuse the assignment.

**Inputs / Outputs**:
- **Inputs**: todo id, assignee.
- **Outputs**: assignee on the todo.

**Priority**: Could / P2

#### FR8: Notifications
**Description**: Phase 3. In-app notices, shown on the next page load: a list was shared with you, shared access was revoked, a todo was assigned to you. No email and no live push.

**Acceptance Criteria**:
- [ ] When something that concerns the user happens, the system shall show a notice on their next page load and count it as unread.
- [ ] When the user opens the notices, the system shall mark them read.
- [ ] If the user is not signed in when it happens, then the system shall keep the notice until their next sign-in.

**Inputs / Outputs**:
- **Inputs**: share, revoke and assignment events.
- **Outputs**: notice records; unread count in the header.

**Priority**: Could / P2

### User Flows
1. **Share (primary)**: the owner opens a list's sharing dialog, enters an email, submits. The recipient is added to the shares view. The recipient loads the app and finds the list under "Shared with me".
2. **Revoke**: the owner clicks revoke next to a recipient. The recipient's next request for the list is answered as "not found" and the list is gone from their sidebar.
3. **Awkward edges**: unknown email, own email, a second share to the same person and a bad email each end in a message and no change (FR1).
4. **Write attempt by a recipient**: a recipient sends a write to a shared list by hand. The system answers 403 and changes nothing (FR4).

### UI Wireframes
None. Design does not run before planning (Decisions Log). The new screens are a sharing dialog on the list header, a "Shared with me" sidebar section and a read-only list view, built from the existing Shoelace dialog, sidebar and list components.

### Data Requirements
- A share links one list to one recipient user, with a created time; one share per (list, recipient).
- Phase 2 adds a role to the share and a pending invitation by email. Phase 3 adds an assignee on a todo and notice records.
- A share is deleted with its list. A share is also deleted with its recipient or owner user row, through the cascade that already removes their lists (the app has no account deletion today).
- Added as new tables only, created by `create_all`: no change to the existing tables or columns.


## Non-Functional Requirements

| Category | Requirement | Threshold / Target |
|----------|-------------|--------------------|
| Security | Every list and todo route (read and write) decides access from owner or share, never from the client | 0 routes reachable by a user with no access; verified by a test per route |
| Security | A user with no access gets the answers the app gives today (404 for a list, 403 for a todo), so the behavior of people who never share does not change | existing `tests/test_todos.py::TestTodoAccess` and `tests/test_todo_lists.py` pass unchanged |
| Performance | Sidebar and list page render with own and shared lists | p95 under 500 ms with up to 20 own and 20 shared lists on a developer machine |
| Compatibility | Existing `todo.db` keeps working with no migration | app starts on a database made before sharing existed |
| Usability | Sharing is one dialog with one field | share completes in one submit |


## Edge Cases

Cases no single feature owns; a feature's own unwanted conditions are its `If` rules.

| Scenario | Expected Behavior | Recovery Path |
|----------|-------------------|---------------|
| Owner deletes a shared list | The list, its todos and its shares are removed | Recipient's sidebar no longer shows it on the next load |
| Recipient has the shared list open while the owner revokes | The recipient's next request gets today's answer for a list that is not theirs: a page load redirects to `/app`, an API action returns the 404 error fragment | Reload; the list is gone from the sidebar |
| Recipient's session expires | Existing behavior: 401 and redirect to login with `next` | Sign in again; the share is unaffected |
| Owner's todo changes while a recipient views | The recipient sees the change on their next load or action; there is no live update | Reload |
| Two recipients on one list | Each has an independent share; revoking one leaves the other | None needed |
| Owner shares a list with no todos | The share is created and the recipient sees an empty list | None needed |


## Constraints & Assumptions

### Constraints
- No migrations (Alembic or other): the schema is created by `create_all`, so the data model only adds new tables (`docs/PRODUCT.md`, `docs/ARCHITECTURE.md`).
- No realtime or websockets, and no external services such as mail (`docs/PRODUCT.md`). Notifications and invitations are therefore in-app only.
- HTML over the wire: every endpoint returns Jinja fragments and `HX-*` headers, so new routes follow that (`docs/ARCHITECTURE.md`).
- Authorization is per route today. Every list and todo route is touched by the access rule (`docs/ARCHITECTURE.md`).

### Assumptions
- A handful of users and one SQLite file: no pagination of shares or search for people is needed.
- The recipient is named by the email they registered with, matched exactly as login matches it today (`src/app/routes/auth.py`).
- Knowing that an email has an account is acceptable at this stage (the app registers with open sign-up and plain text passwords, as an educational app).
- The owner is always one user; there is no co-ownership.

### Dependencies

| Dependency | Why It Matters |
|------------|----------------|
| Existing ownership checks in `todo_lists.py`, `todos.py`, `pages.py` | Every one of them must accept a share where it today demands ownership |
| Sidebar and list templates | They gain a "Shared with me" section and a read-only mode |


## Open Questions

- Should a recipient be able to remove a list shared with them from their own sidebar (leave it)? It needs a share state that revoke by the owner does not have.
- Should sharing match emails without regard to case? Login matches exactly today, so Phase 1 matches exactly. Changing both belongs in a separate amendment.
- Area to revisit: whether the 403 for a todo in someone else's list and the 404 for a list should be made uniform (GAP-D08 in `docs/requirements-discovered.md`) – what would sharpen it is a decision on whether non-sharers' behavior may change.
- Area to revisit: the sharing model (a share table keyed by list and user, roles on the share) – an ADR via `decide` should fix it before stories are planned, since Phase 2 and 3 build on it.


## Decisions Log

| Decision | Rationale | Alternatives Considered |
|----------|-----------|-------------------------|
| Overturn the Non-Goal "Multi-user sharing of lists" and the Decisions Log entry "Lists are private to their owner" in `docs/PRODUCT.md`, for sharing, invitations and roles. Requested by the user on purpose. Default stays private and the principle "personal before collaborative" holds | The user wants shared lists and chose to contradict the recorded Non-Goal | Keep the Non-Goal and stop; overturn it for view-only only |
| Assignment is overturned from the Non-Goal "Team or project management features (assignment, workflows, reporting)". Workflows and reporting stay Non-Goals | Assignment is part of the requested direction (FR7, Phase 3) | Keep assignment a Non-Goal |
| The PRD covers the whole sharing direction in three phases. The MVP is Phase 1: view-only sharing between registered users, plus revoke | The direction is wanted, but the smallest slice that solves the problem is read access and taking it back. Later phases stay in the PRD so planning sees the whole shape | PRD for the first slice only; start with editors |
| Only the owner can share, revoke and manage; a recipient cannot re-share | "Anyone should be able to share" was probed: it meant any owner, any person with an email, not any recipient. Re-sharing makes access untraceable | Recipients may re-share; anyone with a link |
| Recipients are named by registered email only in Phase 1. An unknown email is an error, not an invitation | An invitation needs a stored pending state and a way to tell the person, and the app sends no email | Invitations in the MVP; silent success with a pending share |
| Sharing the same list twice, with yourself, or with a bad email changes nothing and tells the user | Duplicates and self-shares carry no meaning and one row per (list, recipient) keeps revoke simple | Silent success; allow a self-share |
| A user with no access keeps today's answers (404 for a list, 403 for a todo); a view-only recipient's write gets 403 | Sharing must not change behavior for people who never share (RULE-D02, RULE-D03). A recipient is told honestly why a write fails | Change todo routes to 404 now (rewrites `TestTodoAccess`, tracked as GAP-D08 instead); 403 on every refusal |
| Revoke is immediate and by the owner only | Access control that lingers is a defect; there is no cache to expire | Soft revoke at next sign-in |
| Notifications and invitations are in-app only, shown on the next page load | No external services and no realtime (`docs/PRODUCT.md`) | Email invitations; websocket push |
| A recipient's sidebar reorder request ignores shared list ids, and an editor (Phase 2) cannot reorder; only the owner reorders | Reorder is the owner's arrangement; the "Shared with me" section is not draggable | Let recipients keep their own order |
| `docs/PRODUCT.md` is amended with this PRD: the sharing Non-Goal, the "private to owner" value proposition and Decisions Log entry, and "assignment" in the team Non-Goal are rewritten to match | Leaving them would make every later skill flag the PRD against its own anchor | Leave `docs/PRODUCT.md` as is |
| Persistence is new tables only | No migrations (`docs/PRODUCT.md`) | Add columns to `todo_lists` |
| Design does not run before planning | The new screens reuse the existing dialog, sidebar and list patterns; wireframes are the catalog exercise X2 | Run `ui-ux-design` first |
| Terms: **owner** (creates the list), **recipient** (holds a share), **share** (the grant of access from owner to recipient), **shared list**, sidebar section **Shared with me**, **revoke** (the owner deletes a share) | One name per concept in code, UI and tests; "member", "collaborator" and "invite" are not used for a share | "collaborator", "member" |
