# Share a list view-only with another registered user, and revoke it

## Intent

A planner can let another registered user follow one of their lists in the app, instead of sending a copy or a screenshot that goes stale, while staying the only person who changes it. This is Phase 1 of `todo-app/docs/specs/let-people-share-their-lists/prd.md`: view-only sharing between registered users, with revoke. Invitations, edit rights, notifications and link sharing are later phases or rejected (PRD § Out of Scope).

## Outcomes and proof

| Outcome | Proof |
|---|---|
| [OC01] An owner shares one of their lists with another registered user by email and sees who it is shared with. | `tests/test_sharing.py::TestShare`, `::TestOwnerShareUI` (FR1 errors: no account, own list, already shared, invalid email, exact-match email) |
| [OC02] A recipient finds the lists shared with them and reads and searches their current contents. | `::TestSharedWithMe`, `::TestRecipientView`, `::test_list_page_renders_fast_with_shared_lists` (20 own + 20 shared lists, cold session, under 300 ms) |
| [OC03] Only the owner changes a shared list: a recipient is refused every change, and a stranger learns nothing about it. | `::TestAccessMatrix` (every list and todo route as owner, recipient, stranger: 403 / 404 with nothing changed; one 404 body for a foreign and a missing todo), `::TestListAccess` |
| [OC04] The owner ends a share at any time, and the former recipient loses access on their next request. | `::TestRevoke`, `::TestShareModel` (shares leave with their list and their recipient) |

- **Tests**: `uv run pytest` – `181 passed` when the story was verified (`plan.json` `verified.summary`: `uv run pytest -> exit=0, 181 passed in 1.67s`). That count predates the review fixes; the branch head runs `187 passed` after the review fixes below.
- **Story review**: a fresh reviewer ran a quick code-lens pass over S01 and found no code defect (its one LOW docs finding was fixed); a visual-validation pass over six views (recipient, owner, share dialog; 375px and dark theme) found no P1 or P2.
- **Review**: the first full review (code, gap, security, outcome) at 6d77edf gave PASS with fixes applied afterwards (`**Remediated**`), so its verdict predates them: two MEDIUM findings were fixed in 499da29 and f2b0d7b (revoke scope had no failing test; a stranger could tell a foreign todo from a missing one by the 404 body). The follow-up review of all four lenses at 7ab28c3 gives **PASS** with three LOW notes, and checked each fix by restoring the old code on a copy (each mutant fails exactly its own test).

## Door and blast radius

**Two-way door.** The access model is settled in [ADR-001](todo-app/docs/adrs/ADR-001-shared-list-access-model.md) and the refusal codes in [ADR-002](todo-app/docs/adrs/ADR-002-recipient-refusal-status-codes.md).

- **Blast radius**: every single-list route (lists, todos, the list page) now decides access in one function, `get_list_access` in `todo-app/src/app/core/access.py`. A mistake there either locks owners out of their own lists or shows a list to a stranger.
- **Behaviour change for existing users**: a stranger's request on another user's todo now answers 404 instead of 403 (ADR-002); `tests/test_todos.py::TestTodoAccess` changed with it.
- **Undo**: reverting the merge removes the feature. The `list_shares` table that `create_all` added to an existing `todo.db` stays, with any shares made, and nothing reads it; drop it by hand if wanted.

## Where to read closely

- `todo-app/src/app/core/access.py` and the call sites in `todo-app/src/app/routes/todos.py`, `todo_lists.py`, `pages.py` – the one access decision; the access check runs before any validation or commit in every handler.
- Templates fail open: a template given no access level renders the owner's controls (`partials/todo_item.html`, `todo_list_content.html`). The server refuses every recipient change, so this is cosmetic, but a new template that forgets the level shows a recipient change controls that answer 403. Decided in the FIS; review left it open as a LOW note.
- `reorder_lists` refuses a reorder that names a shared list with its own query rather than through `get_list_access`, because the access function is single-list (ADR-001 scope). A pattern others may copy.
- Not judged visually: the share dialog at 375px, long names or emails, the FR1 error messages other than the one walked, and the stale-page toast after a revoke.
- After the latest review (7ab28c3): 5da616d adds one `todo-app/docs/LEARNINGS.md` bullet (docs only, not reviewed). None of it is a fix the `**Remediated**` line names.

## What stays open

- A list colour is not validated on the server (GAP-D04, pre-existing) and now reaches a recipient's page inside `style="background-color: …"`; autoescaping keeps it in the attribute, but a crafted value can make the recipient's browser fetch an outside URL. LOW, deferred by the FIS.
- A share error shows only after the dialog closes, and the typed email is lost. LOW, a PRD decision.
- Dark theme: an active sidebar item's muted second line is about 2:1 contrast (pre-existing, P3).
- `todo-app/docs/requirements-discovered.md` RULE-D20 still says todo DELETE and reorder answer an empty 404 body. LOW, docs.

## Decided without asking

| Choice | Where | Would change it |
|---|---|---|
| The share and revoke routes are `POST /api/lists/{list_id}/shares` (form field `email`) and `DELETE /api/lists/{list_id}/shares/{recipient_id}`, the recipient named by user id, not email. | S01 | a revoke control keyed by email, or a route shape fixed elsewhere |
| The share dialog's email field is `type="email"` like the login form's (the FIS expected the browser to block `not-an-email`; the review walk showed the server's "Invalid email format" answers it instead, which is FR1's outcome). | S01 | wanting the server's message in the browser for every malformed input would change it to `type="text"` |
| The share dialog closes on any 2xx response, so an FR1 error shows as the alert at the top of the "Shared with" section once the dialog closes. | S01 | an error expected inside the open dialog |
| A refused change renders `partials/error.html` with "List not found" (404) or "Not allowed" (403); the browser shows the generic error toast for both. | S01 | a wording requirement would change the 403 text |
| The recipient's view of an empty shared list reads "No todos in this list yet." instead of "Add your first task above!". | S01 | a product wording |

<details>
<summary>Ship summary (tables for tooling)</summary>

## Ship summary

PRD: todo-app/docs/specs/let-people-share-their-lists/prd.md

| Story | Plan | Outcome | Requirements | Outcome proof |
|---|---|---|---|---|
| S01 | todo-app/docs/specs/let-people-share-their-lists/plan.json | [OC01] An owner shares one of their lists with another registered user by email and sees who it is shared with. | FR1, FR4 | uv run pytest -> exit=0, 181 passed in 1.67s |
| S01 | todo-app/docs/specs/let-people-share-their-lists/plan.json | [OC02] A recipient finds the lists shared with them and reads and searches their current contents. | FR2 | uv run pytest -> exit=0, 181 passed in 1.67s |
| S01 | todo-app/docs/specs/let-people-share-their-lists/plan.json | [OC03] Only the owner changes a shared list: a recipient is refused every change, and a stranger learns nothing about it. | FR3 | uv run pytest -> exit=0, 181 passed in 1.67s |
| S01 | todo-app/docs/specs/let-people-share-their-lists/plan.json | [OC04] The owner ends a share at any time, and the former recipient loses access on their next request. | FR4 | uv run pytest -> exit=0, 181 passed in 1.67s |

| Lens | Verdict | Reviewed commit | Remediated |
|---|---|---|---|
| code | PASS | 7ab28c3 | - |
| gap | PASS | 7ab28c3 | - |
| security | PASS | 7ab28c3 | - |
| outcome | PASS | 7ab28c3 | - |

| Read closely | Files | Note |
|---|---|---|
| most-harm | `todo-app/src/app/core/access.py`, `todo-app/src/app/routes/todos.py`, `todo-app/src/app/routes/todo_lists.py`, `todo-app/src/app/routes/pages.py` | The one access decision every single-list route calls; an error locks owners out or leaks a list. |
| no-check | `todo-app/src/app/templates/partials/todo_item.html`, `todo-app/src/app/templates/partials/todo_list_content.html` | A template given no access level renders the owner's controls; the server still refuses. |
| no-check | `todo-app/src/app/routes/todo_lists.py` | `reorder_lists` checks shared ids with its own query, outside the access function. |
| unchecked | `todo-app/src/app/templates/partials/todo_list_content.html`, `todo-app/src/app/templates/partials/shared_with.html` | Share dialog at 375px, long names or emails, other FR1 errors and the stale-page toast were not judged visually. |
| after-review | `todo-app/docs/LEARNINGS.md` | 5da616d adds one Learnings bullet after the review's Revision; docs only. |

Undo: revert the merge; the `list_shares` table and its rows stay in any existing `todo.db`, unread, until dropped by hand.

</details>
