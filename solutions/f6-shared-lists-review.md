# Mixed Review: View-only list sharing

**Review mode**: mixed
**Resolved chain**: code, gap, security, outcome
**Target**: plan docs/specs/let-people-share-their-lists/plan.json
**Revision**: 6d77edf
**Remediated**: fixes applied after this verdict – see `## Remediation Status`

## Executive Summary

**Overall readiness: PASS** - code PASS, gap PASS, security PASS, outcome PASS

Every single-list route goes through `get_list_access` with an explicit level before any side effect, and mutating each check on an isolated copy turned the suite red (19 mutants, all killed). All five PRD User Flows were walked in a browser as owner and recipient and ended where the PRD says. One defect remains in the code: a stranger can tell an existing todo from a missing one by the 404 body (Finding 7). A pattern recurs across three test findings: the fixture data cannot show the bad state, so the test passes whether or not the code holds the rule (Findings 1, 2, 3).

Scope: plan, story S01, `git diff 1197daa..6d77edf` (21 files, 1418 insertions, 148 deletions). Intent Context: `docs/PRODUCT.md` (Product), `docs/specs/let-people-share-their-lists/prd.md` (PRD), `docs/specs/let-people-share-their-lists/s01-view-only-list-sharing.md` (FIS), ADR-001, ADR-002. Drift Notes: none recorded. Open FIS observations carried in: GAP-D04 colour in a recipient's `style` attribute (Finding 8), dark-theme contrast of the active sidebar item (pre-existing, visual P3, outside this diff's CSS changes; stays the FIS's Note).

Guardrails Coverage: 6 checked, 0 findings
Filter summary: 9 validated, 0 downgraded, 0 withdrawn

Partition strategy: vertical-slice
Partition map: access-enforcement TI01-TI03 (8 files), recipient-view TI04/TI05/TI09 (9 files), owner-share-revoke TI06-TI08 (8 files), boundary pass with the outcome lens (whole feature)

## Coverage Matrix

| Surface | Evidence read | Positive proof | Falsifier attempted | Result |
|---|---|---|---|---|
| TI01 / S09 / SC02 shares cascade with list and recipient | `src/app/database.py:54,71-76,81-103`; `tests/test_sharing.py:92-122` | `uv run pytest` 181 passed | Removed `User.shares` cascade: 1 failed; removed `TodoList.shares` cascade: 3 failed | covered |
| TI02 access function, 404/403, no default level | `src/app/core/access.py:34-58`; `tests/test_sharing.py:125-168` | TestListAccess passes | 403 changed to 404: 10 failed; handler redirect replaced with `pass`: 2 failed | covered |
| S05 recipient refused every change, nothing changes | `todos.py:73,166,228,258,284`; `todo_lists.py:137,176,208,241,255-263`; `tests/test_sharing.py:227-238` | Snapshot of lists, todos, positions, shares unchanged | Each OWNER check weakened to VIEWER, one copy at a time (9 handlers): each `1 failed, 180 passed`; reorder refusal removed: 2 failed; every check precedes validation and commit | covered |
| S06 stranger gets 404 everywhere; page redirects | `tests/test_sharing.py:241-269`; `tests/test_todos.py:217-245` | Status codes match ADR-002 | Body of a foreign todo vs a missing todo differs | finding (7) |
| S07 owner unchanged; recipient reorders own lists | `tests/test_sharing.py:311-355` | Owner responses carry controls; bob's reorder 200 | Read routes raised to OWNER: 1-2 failed each | covered |
| SC01 `_verify_list_access` gone, callers migrated | `git grep -n _verify_list_access` | No hit in `src` or `tests` | Living docs still describe it | finding (6) |
| S03 / TI05 "Shared with me" | `pages.py:25-32,114,162`; `app.html:37-61`; `shared_list_item.html` | Section, colour, owner email, count; outside `#sidebar-lists`, no `list_id` | `order_by(TodoList.name)` removed: TestSharedWithMe `6 passed` | finding (2) |
| S04 / TI04 recipient fragment, page, search, single todo read-only | `todo_list_content.html`, `todos_list.html`, `todo_item.html`; `todo_lists.py:122`, `todos.py:59,141`, `pages.py:165` | `access_level` passed to all four; every control inside `{% if not read_only %}`; each CHANGE_CONTROLS marker proven present for the owner | Template given no level renders owner view | finding (4) |
| S10 / TI09 page under 300 ms | `tests/test_sharing.py:736-755` | Cold probe 11 ms, 66 queries | Timed request reuses warmed session: 4 queries | finding (3) |
| S01 / S02 share and its six refusals | `todo_lists.py:195-225`; `tests/test_sharing.py:566-611` | 200 with exact message, bob still listed, share count 1 | Blank (default `""`, no 422), case variant (exact match), self, duplicate | covered |
| S08 revoke; second revoke; former recipient 404 | `todo_lists.py:228-244`; `tests/test_sharing.py:643-675` | Section shows carol only; bob 404 / 302; second revoke 200 | `list_id` term dropped from revoke filter: `118 passed` | finding (1) |
| `is_valid_email` extraction keeps login and registration | `git diff 1197daa..6d77edf -- src/app/routes/auth.py src/app/utils.py` | Same `EmailStr._validate` call, same branches and messages | Line-by-line comparison | covered |
| Another user's data in unsafe contexts | `shared_with.html`, `shared_list_item.html:7`, `todo_list_content.html:10`, `error.html` | Emails and names autoescaped; no inline handler interpolates them; revoke keyed by UUID | Colour raw inside `style` | finding (8) |
| reorder_lists recipient check | `todo_lists.py:255-263` | Mixed set refused whole before any write | Second derivation of recipient status | finding (5) |
| Outcome: Desired Outcome, Target Users (owner, recipient with and without own lists) | PRD § Problem Definition, § Edge Cases | Walked in browser: recipient sees overdue date, priority, note, completed item, no controls; owner rename and recolour reach recipient; revoke ends access | Recipient with no own lists: empty state plus "Shared with me" | covered |
| Outcome: US01-US04 / FR1-FR4, User Flows 1-5 | PRD § Functional Requirements, § User Flows | Share by Enter, "Shared with me", search, recipient toggle/re-share/self-revoke/reorder 403, revoke, list delete removes shares, stale page toast | Every FR1 error path walked | finding (9) |
| Outcome: Success Metrics, Non-Goals, Out of Scope | PRD § Success Metrics, § Out of Scope; PRODUCT.md Non-Goals | Share count observable in SQLite; no link sharing, roles, invitations, notifications | Recipient re-share 403 | covered |
| Refactor-invariants 1, 2, 6 across partitions | all partitions' claims | No contradiction between partitions | Owner-only responses pass no level, refused to recipients first (walked: toggle 403) | covered |

## Findings

### Code

#### Finding 1 - MEDIUM - Revoke's per-list scope has no test that would fail

- **Reviewer**: Critic (pass C, owner-share-revoke)
- **Confidence**: 100
- **Location**: `tests/test_sharing.py:633-697`; protected code `src/app/routes/todo_lists.py:238-240`
- **Scope relation**: primary
- **Finding**: Revoke deletes `ListShare` rows filtered by `list_id == todo_list.id` and `user_id == recipient_id`. With the `list_id` term dropped, any list owner could call `DELETE /api/lists/<own list>/shares/<victim id>` and delete that user's shares on every list, and the suite stays green, because every TestRevoke fixture shares only "Groceries".
- **Threatened assumption or invariant**: OC03/OC04 – a revoke on list L touches only L's shares, and only L's owner ends them.
- **Evidence**: Isolated copy with the filter reduced to `ListShare.user_id == recipient_id`: `118 passed in 2.15s` for `tests/test_sharing.py`.
- **Impact**: The code is correct today; a refactor that drops the scope becomes a cross-user delete no test catches.
- **Suggested fix**: Add a TestRevoke case: eve owns a list of her own and calls `DELETE /api/lists/<eve's list>/shares/<bob.id>`; assert the call answers 200 and bob's share on "Groceries" still exists.
- **Verification needed**: The new test fails on the mutated copy and passes on the tracked code; `uv run pytest`.
- `Class:` code-defect
- `Routing:` Fix - one bounded test with its expected value fixed by OC03/OC04; no production code, no plan.json.

#### Finding 2 - LOW - The "Shared with me" ordering test passes without the ordering

- **Reviewer**: Critic (pass B, recipient-view)
- **Confidence**: 100
- **Location**: `tests/test_sharing.py:488-493`, `tests/test_sharing.py:503`; `src/app/routes/pages.py:30`
- **Scope relation**: primary
- **Finding**: The fixture comment says "shared first, listed second: ordered by name", but the query is on `todo_lists`, so share order is irrelevant; `groceries` is created before `trip`, so the rowid scan already yields "Groceries" first.
- **Threatened assumption or invariant**: FR2 / S03 "Groceries then Trip" – ordered by list name.
- **Evidence**: `.order_by(TodoList.name)` removed on an isolated copy: `uv run pytest -q tests/test_sharing.py -k TestSharedWithMe` gave `6 passed, 112 deselected`.
- **Impact**: An ordering regression goes unnoticed; behaviour is correct today.
- **Suggested fix**: Make insertion order differ from name order in the fixture (create the list that sorts later first), and correct the comment.
- **Verification needed**: The mutation turns the test red.
- `Class:` code-defect
- `Routing:` Note - more than one fixture shape satisfies it (the `groceries` fixture is created before the body runs), so the fix is not uniquely determined.

#### Finding 3 - LOW - The S10 timing test measures a warmed session

- **Reviewer**: Critic (pass B, recipient-view)
- **Confidence**: 100
- **Location**: `tests/test_sharing.py:746-751`
- **Scope relation**: primary
- **Finding**: The warm-up request runs in the same `db_session` the timed request uses, so every lazy relationship is already in the identity map and the timed request does almost no database work.
- **Threatened assumption or invariant**: S10 – the page renders under 300 ms for a request as a real one runs (a fresh session per request).
- **Evidence**: Probe on a copy: 4 queries when timed as the test does; 66 queries and 11 ms after `db_session.expire_all()`.
- **Impact**: S10 holds with a wide margin today; a future per-list query would be hidden by the warm-up.
- **Suggested fix**: `db_session.expire_all()` between the warm-up and the timed request.
- **Verification needed**: The test still passes under 300 ms with the expire.
- `Class:` code-defect
- `Routing:` Note - the outcome is met (11 ms cold); two remedies were named, so it is surfaced, not applied.

#### Finding 4 - LOW - A template given no `access_level` renders the owner's controls

- **Reviewer**: Boundary Pass
- **Confidence**: 75
- **Location**: `src/app/templates/partials/todo_list_content.html:3`, `src/app/templates/partials/todo_item.html:9`, `src/app/templates/partials/todos_list.html:10`
- **Scope relation**: primary
- **Finding**: `read_only = access_level == "viewer"`, so a missing level fails open to the owner view in the UI.
- **Threatened assumption or invariant**: FR2 – a recipient sees no change controls; a parameter carrying that invariant should not default to the unsafe value.
- **Evidence**: Every recipient-capable call site passes the level today; owner-only write responses rely on the default, as the FIS Constraints record.
- **Impact**: No defect today, and the server still refuses the change; the next route that renders these partials for a recipient and forgets the level shows controls that end in the error toast.
- **Suggested fix**: Keep the recorded trade-off, or default to read-only unless `access_level == "owner"` and pass `"owner"` from the owner responses.
- **Verification needed**: If changed, the route x role tests plus one owner write response asserting its controls.
- `Class:` design-changed
- `Routing:` Note - reverses a trade-off the FIS Constraints record (third bullet).

#### Finding 5 - LOW - `reorder_lists` derives recipient status with its own query

- **Reviewer**: Boundary Pass
- **Confidence**: 50
- **Location**: `src/app/routes/todo_lists.py:257`
- **Scope relation**: primary
- **Finding**: "Is this user a recipient of list X" is computed in `get_list_access` and again inline in `reorder_lists`.
- **Threatened assumption or invariant**: ADR-001 – one place decides owner / viewer / no access; SC01 binds only single-list routes.
- **Evidence**: The inline `ListShare` query reaches its 403 without the access function; walked: a crafted reorder naming a shared id answers 403.
- **Impact**: Correct today; a later role model (PRD Phase 3) would have to change two sites.
- **Suggested fix**: Leave for Phase 1, or name it in ADR-001 Consequences beside the "Shared with me" query.
- **Verification needed**: None for Phase 1.
- `Class:` design-changed
- `Routing:` Note - ADR-001 scopes the function to single-list access; reorder is multi-list.

#### Finding 6 - LOW - Discovered docs still describe the deleted check and the pre-sharing rules

- **Reviewer**: Critic (pass A) and Boundary Pass
- **Confidence**: 75
- **Location**: `docs/requirements-discovered.md:57`, `docs/requirements-discovered.md:58`, `docs/requirements-discovered.md:75`, `docs/requirements-discovered.md:109`; `docs/decisions-discovered.md:35`
- **Scope relation**: secondary
- **Finding**: RULE-D02 ("There is no sharing"), RULE-D03 (`_verify_list_access`, else 403), RULE-D20 (foreign todos 403), GAP-D08 (open, now settled by ADR-002) and the decisions-discovered entry ("No roles, no sharing") describe behaviour that no longer exists.
- **Threatened assumption or invariant**: Deletion completeness covers documentation that names the removed symbol.
- **Evidence**: `git grep -n _verify_list_access` hits only docs; the diff did not touch either file.
- **Impact**: A reader of RULE-D03 or RULE-D20 gets the wrong status codes; both files are marked "Discovered – requires validation".
- **Suggested fix**: Mark the five entries superseded by ADR-001/ADR-002, or regenerate the files.
- **Verification needed**: `grep -n _verify_list_access docs/*-discovered.md` shows only superseded-marked lines.
- `Class:` spec-stale
- `Routing:` Note - secondary scope, and the upkeep rule for these snapshots is not recorded, so the wording is not uniquely determined.

### Gap

The gap lens surfaced Findings 1, 2 and 3 (verification depth of TI07, TI05 and TI09) and Finding 7 (S06); each stands under its stronger framing.

### Security

#### Finding 7 - MEDIUM - A stranger can tell an existing todo from a missing one by the 404 body

- **Reviewer**: Critic (pass A, access-enforcement)
- **Confidence**: 100
- **Location**: `src/app/routes/todos.py:127-134` (get_todo), `src/app/routes/todos.py:157-164` (update_todo), `src/app/routes/todos.py:219-226` (toggle_todo), `src/app/routes/todos.py:254-256` (delete_todo), `src/app/routes/todos.py:280-282` (reorder_todo); `src/app/main.py:156`
- **Scope relation**: primary
- **Finding**: A01 Broken Access Control (information disclosure); source: todo id in the path, sink: the 404 body. A todo on a list the user cannot access answers 404 "List not found" (the refusal handler); a nonexistent todo id answers 404 "Todo not found" (get, update, toggle) or 404 with an empty body (delete, reorder).
- **Threatened assumption or invariant**: OC03 "a stranger learns nothing about it"; S06 "answered as for a missing list"; ADR-002's reason for 404 over 403.
- **Evidence**: Probe on an isolated copy as eve, demo's todo vs id `nope`: GET/PUT/PATCH toggle `404 List not found` vs `404 Todo not found`; DELETE/POST reorder `404 List not found` vs `404` empty. Matrix tests at `tests/test_sharing.py:251,261-263` assert only the status code.
- **Impact**: A revoked recipient, or anyone holding ids, keeps learning which todos still exist – GAP-D08's leak moved from the status code to the body.
- **Suggested fix**: In each of the five handlers, `raise ListAccessDenied(404)` when the todo is not found, so both cases render the same refusal; add a matrix test that the stranger's body for a foreign todo equals the body for a nonexistent id.
- **Verification needed**: Re-run the probe; `uv run pytest`.
- `Class:` code-defect
- `Routing:` Fix - five identical early returns become one raise through the existing handler; promoted: contradicts OC03.

#### Finding 8 - LOW - An owner's colour can inject CSS on a recipient's page

- **Reviewer**: Critic (pass B, recipient-view)
- **Confidence**: 100
- **Location**: `src/app/templates/partials/shared_list_item.html:7`, `src/app/templates/partials/todo_list_content.html:10`
- **Scope relation**: primary
- **Finding**: A03 Injection (CSS); source: the owner's list colour, unvalidated server-side (GAP-D04); sink: `style="background-color: …"` on the recipient's page. Autoescaping stops attribute breakout, not `red; background-image:url(…)`.
- **Threatened assumption or invariant**: A recipient's page reads another user's data safely.
- **Evidence**: Template lines read; the FIS records the same vector under NOTICED BUT NOT TOUCHING.
- **Impact**: A cross-user tracking pixel: the recipient's IP and viewing time reach an outside host.
- **Suggested fix**: Validate the colour against the hex pattern the unused Pydantic model holds, on list create and update.
- **Verification needed**: None now.
- `Class:` code-defect
- `Routing:` Note - demoted to note: deferred in FIS § What We're NOT Doing (GAP-D04).

### Outcome

#### Finding 9 - LOW - A share error shows only after the dialog closes, and the typed email is lost

- **Reviewer**: Outcome (boundary pass)
- **Confidence**: 75
- **Location**: `src/app/templates/app.html:193`, `src/app/templates/partials/todo_list_content.html:85`, `src/app/routes/todo_lists.py:186-225`
- **Scope relation**: primary
- **Finding**: Unmet-need gap, PRD-side: each FR1 error answers 200, so the dialog closes and the alert appears above "Shared with"; reopening the dialog resets the field, so a typo means retyping the address.
- **Threatened assumption or invariant**: PRD User Flow 4 "inline error, nothing changes" and FR1 "an inline error alert" – the PRD does not say inline to the dialog or to the section.
- **Evidence**: Walked as the owner for four FR1 errors: 200 each, `share-dialog.open` false after each (screenshot 04).
- **Impact**: Minor friction on a working path; the usability NFR (one dialog, one field, Enter) holds.
- **Suggested fix**: Decide in the PRD where FR1 errors appear; if in the dialog, target the form's own error slot and keep it open on an error.
- **Verification needed**: Re-walk Flow 4 after any change.
- `Class:` ambiguous-intent
- `Routing:` Note - a PRD decision no fix round can make; the FIS ASSUMPTION records the current reading.

## Compliance

- Guidelines: no JSON endpoint added; pytest/httpx untouched; ORM cascades and `create_all` as ARCHITECTURE Key Constraints state.
- Architecture: one access function per ADR-001, 404/403 per ADR-002, refusal handler in `main.py` as the FIS Work Areas place it.
- Security awareness: access checked before validation and before every write; another user's email and list name autoescaped, no inline handler interpolates them.
- UI/UX: share dialog follows the existing `<sl-dialog>` pattern; recipient's empty list reads "No todos in this list yet."

## Trust-Boundary Map

- Recipient mutating request (todo/list/share/revoke) → `get_list_access(..., OWNER)` → 403, no write.
- Stranger request on a list or todo → `get_list_access` → 404 / page redirect; missing todo → handler's own 404 (Finding 7).
- Owner share form `email` → `is_valid_email` → exact `User` lookup → self / duplicate checks → `ListShare` insert (unique constraint).
- Owner revoke `recipient_id` (path) → filter by `list_id` and `user_id` → bulk delete.
- Owner list name / colour / recipient email → Jinja autoescape → recipient's or owner's page; colour into `style` unvalidated (Finding 8).
- List reorder `list_id[]` → shared-id check → 403 whole, else own ids only.

## Critic Coverage

- code: check-before-side-effect ordering in all mutating handlers; deletion completeness of `_verify_list_access`; access level resolved once and threaded; 19 mutants on isolated copies (all killed); test strength of TestShare, TestRevoke, TestSharedWithMe and the S10 test (Findings 1-3); auth extraction equivalence; duplicate-share race against the unique constraint (single process, safe).
- gap: S01-S10 and SC01-SC02 walked against code and tests; TI06 "reuses the auth forms' check"; reorder mixed set; recipient's own reorder; user-delete cascade with foreign keys off.
- security: stranger and former-recipient oracle (Finding 7); crafted `recipient_id` (safe, untested: Finding 1); escaping of every cross-user value; `hx-vals` carries server UUIDs only; Referer `active_list` lookup (id comparison only, no leak).
- outcome: personas owner, recipient with own lists, recipient with none, former recipient; all five User Flows walked in a browser with three sessions; narrowings hunted (exact email match, error placement, stale page); unhappy paths: wrong emails, revoke while open, delete while shared, re-share and self-revoke by a recipient.

## Verification Evidence

- `uv run pytest` (fast tier, `docs/KEY_DEVELOPMENT_COMMANDS.md`) – `181 passed` (2.71s, 2.68s, 1.98s across passes). No full tier row is declared; no linter or type checker is configured.
- Mutation runs on isolated copies (pass A) – baseline 181 passed; 19 mutants each failed 1-10 tests.
- Revoke scope mutation (pass C) – `118 passed in 2.15s` (Finding 1).
- Ordering mutation (pass B) – `6 passed, 112 deselected` (Finding 2).
- Query probe (pass B) – `PROBE ms=11 queries=66 status=200` cold; 4 queries warmed (Finding 3).
- Runtime – `uv run uvicorn app.main:app --host 127.0.0.1 --port 8851`, three `agent-browser` sessions, all five User Flows walked; server stopped, `todo.db` restored (sha match).
- Visual validation – covered by `exec-plan`'s six-view pass recorded in the FIS; screenshots of this walk in `.agent_temp/review/pass-boundary/shots/`.
- No security scanner is configured for the project.

## Verdict

**Overall readiness: PASS** - code PASS, gap PASS, security PASS, outcome PASS

### Gap

| Dimension     | Score | Threshold | Status |
|---------------|-------|-----------|--------|
| Functionality | 8/10  | >= 7      | PASS |
| Completeness  | 10/10  | >= 9      | PASS |
| Wiring        | 9/10  | >= 8      | PASS |

**Overall: PASS**

## Next Steps

1. Fix round (`--fix`): Finding 7 (one refusal for missing and foreign todos, plus a body-equality test), Finding 1 (revoke-scope test).
2. Decide the Notes: Findings 2, 3, 4, 5, 6, 8, 9.
3. Finding 9 is a PRD question for `andthen:clarify` if the owner wants errors inside the dialog.
4. Lead for `ship`: the FIS ASSUMPTION that the browser stops `not-an-email` is inaccurate – in the walk the value reached the server, which answered "Invalid email format" (the outcome FR1 asks for).

## Remediation Status

- **Finding 1 - Revoke's per-list scope has no test that would fail** - RESOLVED - `TestRevoke::test_revoking_on_one_list_leaves_the_recipients_shares_on_other_lists` added; with the `list_id` term dropped on an isolated copy it fails (`1 failed, 5 passed`), on the tracked code it passes; `uv run pytest` 187 passed
- **Finding 2 - The "Shared with me" ordering test passes without the ordering** - RESOLVED - fixed on the user's decision (f2b0d7b): "Trip" is created and shared before "Groceries"; with `.order_by(TodoList.name)` removed on a copy the test fails (`1 failed, 6 passed`)
- **Finding 3 - The S10 timing test measures a warmed session** - RESOLVED - fixed on the user's decision (f2b0d7b): `db_session.expire_all()` before the timed request; test passes
- **Finding 4 - A template given no `access_level` renders the owner's controls** - SURFACED - routed Note; recorded FIS trade-off (Constraints, third bullet); kept on the user's decision
- **Finding 5 - `reorder_lists` derives recipient status with its own query** - SURFACED - routed Note; ADR-001 scopes the access function to single-list routes; kept on the user's decision
- **Finding 6 - Discovered docs still describe the deleted check and the pre-sharing rules** - RESOLVED - fixed on the user's decision (f2b0d7b): RULE-D02, RULE-D03, RULE-D20, GAP-D08 and the decisions-discovered entry marked superseded; `grep -n _verify_list_access docs/*-discovered.md` shows only marked lines
- **Finding 7 - A stranger can tell an existing todo from a missing one by the 404 body** - RESOLVED - promoted to HIGH in re-validation (contradicts OC03); the five handlers raise `ListAccessDenied(404)` for a missing todo; `TestAccessMatrix::test_a_stranger_cannot_tell_a_foreign_todo_from_a_missing_one` failed 5/5 before the change and passes after; `uv run pytest` 187 passed
- **Finding 8 - An owner's colour can inject CSS on a recipient's page** - SURFACED - routed Note; contradicts Intent: FIS § What We're NOT Doing defers server-side colour validation (GAP-D04); stays deferred on the user's decision
- **Finding 9 - A share error shows only after the dialog closes, and the typed email is lost** - SURFACED - routed Note; PRD-side, the FIS ASSUMPTION records the current reading; kept on the user's decision, no PRD change for the prototype
