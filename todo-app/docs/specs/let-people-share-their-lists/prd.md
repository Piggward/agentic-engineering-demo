# Product Requirements Document: List Sharing

> **Shipped**: 2026-12-03T10:12Z
> **Source**: inline:sha256:778a4a37168e
> **Context**: request "Let people share their lists."; narrows the `docs/PRODUCT.md` Non-Goal "Multi-user sharing of lists" (2026-11-09)
> **Related Assets**: `docs/PRODUCT.md` (Proportionality, Non-Goals), `docs/requirements-discovered.md` (RULE-D02, RULE-D03, RULE-D04, RULE-D06, RULE-D11 to RULE-D15, RULE-D19), `docs/UBIQUITOUS_LANGUAGE.md` (Owner, Share, Recipient)


## Executive Summary

- **Problem**: Two people who run a household together cannot keep one todo list between them; every list is visible only to its Owner, so one person keeps it for both or tasks get copied by hand.
- **Vision**: An Owner shares a list with a household partner by email, and both add, change and complete its tasks in the same list.
- **Target Users**: Household partners (couples, flatmates) who share groceries, chores and errands.
- **Success Metrics**: completions on lists by a User other than their Owner – baseline 0, directional target (any; no fixed threshold at prototype stage).

### Capabilities at a Glance

- **FR1: Share a list by email** _(Must / P0)_ – the Owner grants a registered User access to a list from a Share dialog.
- **FR2: Recipient access to shared lists** _(Must / P0)_ – a Recipient opens a shared list and changes its tasks as the Owner can.
- **FR3: Owner-only list management** _(Must / P0)_ – only the Owner renames, recolors, describes, deletes or shares the list.
- **FR4: Shared with me sidebar section** _(Must / P0)_ – a Recipient sees shared lists in their own sidebar section, labelled with the Owner's email.
- **FR5: End a share** _(Must / P0)_ – the Owner removes a Recipient, or a Recipient leaves.
- **FR6: Record who completed a task** _(Must / P0)_ – completion stores the completing User, so the success metric can be observed.

### Scope Highlights
- **In scope**: sharing by a registered User's email, full task editing for Recipients, Owner-only list management, a "Shared with me" sidebar section, removing and leaving a share, recording who completed a task.
- **Out of scope**: view-only or per-share roles, invitations to unregistered emails, accept/decline steps, public links, live updates, notifications.
- **MVP boundary**: all of FR1–FR6; without FR6 the success metric cannot be observed, without FR5 a share cannot be undone.

### Key Constraints, Assumptions & Dependencies
- *Constraint*: prototype stage, tens of users, one FastAPI process on local SQLite (`docs/PRODUCT.md` Proportionality), so no real-time sync or background jobs.
- *Constraint*: every route returns HTML or an empty HTMX response, never JSON (`CLAUDE.md` Do Not).
- *Assumption*: telling the Owner that an email is not registered is acceptable at prototype stage, although it reveals which emails have accounts.


## Problem Definition

### Problem Statement
Every Todo List belongs to exactly one Owner, and every route filters on `TodoList.user_id` (RULE-D02, RULE-D03), so no second User can see or change a list. Two people running one household cannot keep a shared grocery or chore list: one person keeps it on behalf of both and relays it outside the app, or each keeps a copy and tasks drift apart or get done twice.

### Target Users
- **Household partner** – shares a home with one or more people and needs a list both can add to during the day and check off while shopping or doing chores.

### Desired Outcome
Household partners keep one list together: either adds a task, and either sees and completes it on their next page load. Copying tasks between two private lists and relaying a list outside the app are no longer needed for shared chores. Personal lists stay private unless their Owner shares them.

### Evidence & Context
- The request "Let people share their lists." reverses part of a recorded product rejection; the user narrowed it to sharing with chosen registered Users and kept teams, roles and public links rejected (Decisions Log).
- No usage data exists; the app is a course prototype (`docs/PRODUCT.md` Proportionality).


## Success Metrics

| Metric | Baseline | Target | How observed |
|--------|----------|--------|--------------|
| Share of completions made by a User other than the list's Owner | 0 (sharing does not exist) | Directional: above 0 and rising; no fixed threshold at prototype stage (user decision) | Query on `todos` joined to `todo_lists`: completed tasks whose completer (FR6) is set, grouped by whether the completer equals `TodoList.user_id`. Needs no share history, so completions on ended shares still count |


## Scope

### In Scope
- Owner shares a list with a registered User by exact email.
- Recipient adds, edits, completes, deletes, reorders and searches tasks on a shared list, and uses quick-add there.
- Only the Owner changes list details, deletes the list or manages its shares.
- "Shared with me" sidebar section for Recipients; a "shared" marker on shared lists for the Owner. For a Recipient, "Shared by <Owner email>" in the header and the "Shared with me" section are the marker, with no separate badge.
- Owner removes a Recipient; a Recipient leaves a shared list.
- Completion records which User completed the task.

### Out of Scope
- View-only access or a per-share role choice (rejected: the household case needs full editing; `docs/PRODUCT.md` Non-Goals keeps roles out).
- Invitations to unregistered emails and pending invites (rejected; see Decisions Log).
- Accept/decline step for a Recipient (rejected; see Decisions Log).
- Public or link-based sharing, teams, groups (`docs/PRODUCT.md` Non-Goals).
- Live updates without reload, notifications or emails about shares.
- Recipients reordering shared lists in their sidebar.
- Transferring ownership of a list.

### MVP Boundary
FR1–FR6 as one release: share, use, keep the Owner in control, find shared lists, end a share, and observe completions by Recipients.


## Functional Requirements

### User Stories

| ID | Story | Acceptance Criteria | Priority |
|----|-------|---------------------|----------|
| US01 | As an Owner, I want to share a list with my partner by their email, so that we keep one list instead of two | After entering a registered email in the Share dialog, that User sees the list under "Shared with me" on their next page load | Must / P0 |
| US02 | As a Recipient, I want to add, edit and complete tasks on a shared list, so that either of us can update it | Every task action an Owner has (quick-add, edit, complete, delete, reorder, search) succeeds for a Recipient on that list | Must / P0 |
| US03 | As an Owner, I want only me to rename, delete or share my list, so that a Recipient cannot remove or re-share it | A Recipient's request to update, delete or share the list is refused and the list is unchanged | Must / P0 |
| US04 | As an Owner, I want to see and remove who a list is shared with, so that I can stop sharing | The Share dialog lists every Recipient's email; removing one makes the list disappear from their sidebar | Must / P0 |
| US05 | As a Recipient, I want to leave a shared list, so that it no longer clutters my sidebar | After leaving, the list is gone from the Recipient's sidebar and the Owner's Share dialog no longer lists them | Must / P0 |

### Feature Specifications

#### FR1: Share a list by email
**Description**: The list header of a list the session User owns shows a Share button. It opens a Share dialog (a Shoelace dialog like Edit List) with an email field, a Share action, and the current Recipients (FR5). Sharing grants access at once, with no accept step and no notification.

**Acceptance Criteria**:
- [ ] When the Owner submits the email of a registered User in the Share dialog, the app shall record a share of that list with that User and show their email in the dialog's Recipient list.
- [ ] While a list has at least one Recipient, the app shall show a "shared" marker on that list in the Owner's sidebar and list header.
- [ ] When the Owner submits an email, the app shall trim leading and trailing whitespace before matching; the rest matches exactly, case-sensitive.
- [ ] If the trimmed email matches no User (exact, case-sensitive match as in RULE-D06), then the app shall show the error "No user with that email" and record nothing.
- [ ] If the email is the Owner's own, then the app shall show the error "You already own this list" and record nothing.
- [ ] If the list is already shared with that User, then the app shall show the error "Already shared with this user" and record nothing.
- [ ] If the email field is blank after trimming, then the app shall show the error "Email is required" and record nothing.
- [ ] If the session User is not the Owner of the list, then the app shall refuse the request (FR3) and record nothing.

**Inputs / Outputs**:
- **Inputs**: list id, Recipient email (form field).
- **Outputs**: a share record (list, Recipient User); the updated Recipient list fragment, or `partials/error.html`.

**Priority**: Must / P0

#### FR2: Recipient access to shared lists
**Description**: A Recipient has the same task rights on a shared list as its Owner: open the list page, quick-add, edit, complete, delete, reorder and search tasks. Changes by either person show for the other on their next page load or HTMX request.

**Acceptance Criteria**:
- [ ] When a Recipient opens `/app/lists/{list_id}` of a list shared with them, or loads it through `GET /api/lists/{list_id}` (the sidebar's HTMX load), the app shall render the list and its tasks as it does for the Owner.
- [ ] When a Recipient quick-adds, edits, completes, deletes, reorders or searches tasks on a shared list, the app shall apply the change with the same validation and responses the Owner gets (RULE-D04, RULE-D11 to RULE-D15).
- [ ] When the Owner or a Recipient changes a task, the app shall show the change to the other on their next page load.
- [ ] If a User who is neither Owner nor Recipient requests a list or its tasks, then the app shall respond as it does today for a foreign list (404 or 403 per RULE-D02 and RULE-D03; page route redirects to `/app`).

**Inputs / Outputs**:
- **Inputs**: the existing list page and task requests, from a Recipient session.
- **Outputs**: the existing page and fragments; changed task rows.

**Priority**: Must / P0

#### FR3: Owner-only list management
**Description**: Renaming, recoloring, changing the description, deleting the list and adding or removing Recipients stay with the Owner. The Recipient's list header shows no Edit, Delete or Share buttons.

**Acceptance Criteria**:
- [ ] While the session User is a Recipient of the list, the app shall render its header without Edit, Delete and Share buttons and with "Shared by <Owner email>".
- [ ] If a Recipient sends an update, delete, share or remove-Recipient request for the list, then the app shall respond 403 and leave the list and its shares unchanged.
- [ ] When the Owner deletes a shared list, the app shall delete its tasks and shares (RULE-D19), and the list shall be gone from every Recipient's sidebar on their next page load.

**Inputs / Outputs**:
- **Inputs**: existing list update/delete requests; share and remove requests.
- **Outputs**: 403 for a Recipient; unchanged behavior for the Owner.

**Priority**: Must / P0

#### FR4: Shared with me sidebar section
**Description**: Below the User's own lists, the sidebar shows a "Shared with me" section listing lists shared with them, each with its color, name, Incomplete count and the Owner's email. The section is sorted by list name and is not drag-reorderable; it is hidden when empty. The Owner's own list order is untouched.

**Acceptance Criteria**:
- [ ] While the session User is a Recipient of at least one list, the app shall show a "Shared with me" section below their own lists, sorted by list name, each entry showing name, color, Incomplete count and Owner email.
- [ ] While the session User is a Recipient of no list, the app shall not render the "Shared with me" section.
- [ ] When the User drags lists in the sidebar, the app shall reorder only their own lists; shared entries shall not be draggable.
- [ ] When a Recipient selects a shared entry, the app shall open that list as the Active list.
- [ ] When any response re-renders the sidebar or an Incomplete count (create, edit, delete or reorder a list; task actions with out-of-band count updates), the app shall render both the own lists and the "Shared with me" section, with correct counts for each.
- [ ] When `/app` auto-selects a list, the app shall pick the User's first own list, and the first shared list only if they own none.

**Inputs / Outputs**:
- **Inputs**: session User; their shares.
- **Outputs**: sidebar fragment with the extra section.

**Priority**: Must / P0

#### FR5: End a share
**Description**: The Share dialog lists every Recipient's email with a Remove action. A Recipient's list header shows a Leave action, confirmed like Delete list.

**Acceptance Criteria**:
- [ ] When the Owner removes a Recipient in the Share dialog, the app shall delete that share and drop the email from the dialog's list.
- [ ] When a Recipient confirms Leave on a shared list, the app shall delete their share and redirect them to `/app` (`HX-Redirect`).
- [ ] When a share ends, the Recipient's tasks on that list shall stay in the list, and the list shall be gone from the former Recipient's sidebar on their next page load.
- [ ] When the last Recipient is removed or leaves, the app shall stop showing the "shared" marker to the Owner.
- [ ] If the share to remove or leave does not exist, then the app shall respond 404 and change nothing.

**Inputs / Outputs**:
- **Inputs**: list id and Recipient (Owner remove), or list id (Recipient leave).
- **Outputs**: deleted share; updated dialog fragment or `HX-Redirect`.

**Priority**: Must / P0

#### FR6: Record who completed a task
**Description**: Completion stores the User who completed the task, next to `completed_at`. It is cleared when the task is un-completed. Nothing in the UI shows it in this release.

**Acceptance Criteria**:
- [ ] When any User with access completes a task, the app shall store that User as the task's completer along with `completed_at`.
- [ ] When a task is un-completed, the app shall clear its completer together with `completed_at` (RULE-D15).
- [ ] If a task was completed before this release, then its completer shall be empty and the metric query shall exclude it.

**Inputs / Outputs**:
- **Inputs**: the existing toggle request and session User.
- **Outputs**: completer stored on the task.

**Priority**: Must / P0

### User Flows
1. **Share**: Owner opens a list → Share → types partner's email → Share → partner's email appears in the dialog → partner reloads → list appears under "Shared with me".
2. **Use**: Recipient opens the shared list → quick-adds "Milk" → Owner reloads and sees "Milk" → Owner completes it → Recipient reloads and sees it completed.
3. **Leave**: Recipient opens the shared list → Leave → confirms → lands on `/app`, list gone from their sidebar.
4. **Remove**: Owner opens Share → Remove next to the partner's email → partner's next load no longer shows the list; a partner still on the list page gets 404/403 on their next action and the existing error toast.
5. **Failure**: Owner types an unregistered or mistyped email → "No user with that email" → corrects the email.

### Data Requirements
- A share links one Todo List to one Recipient User; at most one share per (list, User); the Owner never has a share on their own list.
- A share is deleted with its list or when removed or left; no history is kept.
- A task gains a nullable completer (User) set on completion and cleared on un-completion.
- Existing databases get the new table and column without losing data: `init_db` uses `create_all`, which adds tables but not columns (`src/app/database.py`), so startup also adds the completer column to `todos` when it is missing, and does nothing when it exists.


## Non-Functional Requirements

| Category | Requirement | Threshold / Target |
|----------|-------------|--------------------|
| Security | Access is limited to Owner and Recipients | 0 routes under `/api/lists`, `/api/todos` or `/app/lists` that serve or change a list for a User who is neither; covered by a test per route |
| Security | Recipients cannot manage the list | Every list update, delete, share and remove-Recipient route returns 403 to a Recipient; covered by tests |
| Performance | Sidebar with shared lists | Rendering stays one query for own lists plus one for shared lists, no per-list query beyond the existing Incomplete count |
| Usability | Sharing takes one dialog | From list header to granted share: one button, one field, one submit |


## Edge Cases

| Scenario | Expected Behavior | Recovery Path |
|----------|-------------------|---------------|
| Recipient has the list open when the Owner removes them or deletes the list | Their next action gets 404/403; the existing `htmx:responseError` toast shows | Reload; the list is gone from the sidebar |
| Owner and Recipient edit the same task at nearly the same time | Last write wins, as for one User in two tabs today | Reload shows the stored version |
| Recipient's own list and a shared list have the same name | Both show; the shared one sits under "Shared with me" with the Owner's email | – |
| Email typed with different letter case than registered | Treated as unknown (RULE-D06 exact match) | Owner retypes the exact email |
| Owner shares with several Users | Allowed, no limit; each appears in the dialog | – |


## Constraints & Assumptions

### Constraints
- Prototype stage, tens of users, one process on local SQLite, one maintainer (`docs/PRODUCT.md` Proportionality).
- No JSON responses; share actions return fragments or HTMX headers (`CLAUDE.md` Do Not).
- No auth hardening as part of this feature (`CLAUDE.md` Do Not).
- New buttons use `data-*` attributes, not inline `onclick` (`CLAUDE.md` Conventions).

### Assumptions
- Household partners each register their own account before sharing.
- Revealing whether an email is registered, via the "No user with that email" error, is acceptable at prototype stage.
- Seeing changes on next load is enough for households; nobody needs live updates.

### Dependencies

| Dependency | Why It Matters |
|------------|----------------|
| Ownership checks in `routes/todo_lists.py`, `routes/todos.py`, `routes/pages.py` | Every check on `TodoList.user_id` must also admit Recipients for task actions and keep refusing them for list management |
| `docs/PRODUCT.md` Non-Goals, Value Propositions, Principles | Narrowed by this PRD; must not be read as forbidding it |


## Open Questions

- Should the demo seed include a second User with a shared list, so the feature is visible right after startup?
  ASSUMPTION: the demo seed stays unchanged; sharing is demoed by registering a second User – a request to show sharing right after startup would add a seeded second User and share to `seed_demo_data`.


## Decisions Log

| Decision | Rationale | Alternatives Considered |
|----------|-----------|-------------------------|
| Narrow the "Multi-user sharing of lists" Non-Goal to allow sharing with chosen registered Users | User chose this; teams, roles and public links stay rejected | Remove the Non-Goal entirely; keep it and decline the request |
| Recipients get full task editing | Household lists need both people to add and check off | View and complete only; per-share view/edit role |
| Only the Owner manages list details and shares | A Recipient cannot delete or re-share someone else's list | Recipient can edit name, color, description |
| Share by registered email, access at once | Smallest flow; no pending state to store | Accept/decline step; pending invites for unregistered emails |
| Owner removes, Recipient leaves | Either side can end it without asking the other | Owner removes only |
| "Shared with me" sidebar section, sorted by name, not reorderable | Leaves the Owner's `position` order untouched; no per-User ordering needed | Mixed into own lists with per-User order |
| Changes show on next load | Single-process prototype; no real-time machinery (`docs/PRODUCT.md` Proportionality) | Polling or push updates |
| Share dialog lists Recipients; "shared" marker on shared lists | Owner sees who has access; both see the list is not private | Dialog only, no marker |
| Success metric: share of completions made by Recipients, which requires recording the completer (FR6) | Shows the second person actually uses the list, not just that it was shared | Share of active Users with a shared list |
| Term: Recipient (avoid member, collaborator, guest) | Pairs with Owner; avoids implying roles or teams | Collaborator, Member |
| Success target is directional, no fixed threshold | Prototype with no real users; a number would be invented | ≥ 30% within 4 weeks |
| Metric counts completions whose completer is not the list's Owner | Shares keep no history; this still counts completions after a share ends | Count only lists that currently have a Recipient |
| Startup adds the completer column when missing | Existing `todo.db` files keep their data | Delete the local database |
| Recipient's marker is "Shared by <Owner email>" plus the "Shared with me" section | Enough to tell a shared list apart; no extra badge | Same "shared" badge as the Owner |
| No design step before planning | Share dialog and sidebar section reuse the Edit List dialog and sidebar entry patterns | Wireframe first with ui-ux-design |
