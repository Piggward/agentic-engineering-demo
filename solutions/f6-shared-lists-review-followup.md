# Mixed Review: View-only list sharing

**Review mode**: mixed
**Resolved chain**: code, gap, security, outcome
**Target**: plan docs/specs/let-people-share-their-lists/plan.json
**Revision**: 7ab28c3
**Follows**: let-people-share-their-lists-andthen-mixed-review-claude-2026-12-01.md

## Executive Summary

**Overall readiness: PASS** - code PASS, gap PASS, security PASS, outcome PASS

The fix round holds. A stranger now gets one 404 body for a foreign todo and a missing one: a live probe of all five todo routes returned the same `List not found` body, and restoring the old early return in any one handler on a copy fails exactly that handler's parametrized case. The three strengthened tests now fail when their rule is removed (revoke scope, sidebar ordering, cold-session timing). The need is met: an owner shares, a recipient reads, a stranger learns nothing, and revoke ends access. The three remaining findings are LOW documentation or path issues, all routed Note.

Scope: narrowed to the work since 6d77edf (499da29, f2b0d7b, 7ab28c3; `git diff 6d77edf..HEAD` 6 files, 66 insertions, 28 deletions), the callers of `src/app/routes/todos.py`'s changed handlers (`src/app/main.py` refusal handler, `src/app/core/access.py`, `docs/ARCHITECTURE.md`), and the findings the earlier report left open. Every narrowing condition held: the earlier report carries `**Remediated**:`, this run resolves the same four lenses, and 6d77edf is in HEAD's history. Intent Context: `docs/PRODUCT.md` (Product), `docs/specs/let-people-share-their-lists/prd.md` (PRD), `docs/specs/let-people-share-their-lists/s01-view-only-list-sharing.md` (FIS), ADR-001, ADR-002. Drift Notes: none recorded.
Earlier findings now: Finding 1 (revoke scope test) resolved; Finding 2 (ordering test) resolved; Finding 3 (timing test) resolved; Finding 6 (discovered docs) resolved for the entries it named, though one sentence the superseded mark leaves standing is stale (Finding 1 below); Finding 7 (404 body oracle) resolved. Findings 4, 5, 8 and 9 stay SURFACED (LOW, the user's decision) and did not regress. Open FIS observations: GAP-D04 colour (= earlier Finding 8, SURFACED); dark-theme sidebar contrast P3 (pre-existing, stays the FIS's Note); the `not-an-email` ASSUMPTION the earlier report's Next Steps item 4 flagged is still inaccurate (Finding 3 below).

Guardrails Coverage: 8 checked, 0 findings
Filter summary: 3 validated, 0 downgraded, 0 withdrawn

## Coverage Matrix

| Surface | Evidence read | Positive proof | Falsifier attempted | Result |
|---|---|---|---|---|
| S06 / OC03 stranger: foreign vs missing todo, 5 routes | `src/app/routes/todos.py:127-129,152-154,209-211,239-241,265-267`; `src/app/main.py:147-158` | Live HTTP as eve: all 10 responses `List not found [404]`, same body hash; todo count unchanged | Old early return restored per handler on a copy (M1 delete, M2 get, M5 toggle, M6 update, M7 reorder): each `1 failed, 186 passed`, only its own case | covered |
| PRD User Flow 5: owner's stale page after a todo is deleted elsewhere | `src/app/static/js/app.js:286-298`; PRD `prd.md:179,205`; FIS line 177 | Browser walk: toggle sends PATCH, 404, generic toast "An error occurred. Please try again." | Does the changed body ("List not found") reach the owner? No, the toast hides it | covered |
| Recipient stale page / remaining oracle | `src/app/core/access.py:41-58` | A recipient reads the whole list anyway; a revoked recipient is a stranger (one 404 body) | 404 (deleted) vs 403 (existing change) for a recipient | covered |
| Access check before every side effect | the five handlers in `todos.py` | Order unchanged: missing-todo raise, `get_list_access`, then validation and commit | Line read of every handler | covered |
| Deletion completeness of "Todo not found" and the empty 404s | `git grep -n "Todo not found"` (no hit); `Response` still used at `todos.py:275,300` | No dead import or path in code, templates, tests | Docs grepped for the removed behaviour | finding (1) |
| Body-equality test falsifiability | `tests/test_sharing.py:188-214,254-267` | Valid form data (no 422), logged in (no 401 or redirect), full `content` compared | Wrong-reason equality; mutants M1-M7 | covered |
| S08 / OC04 revoke scope | `tests/test_sharing.py:710-718`; revoke filter in `src/app/routes/todo_lists.py` | 200 for a non-existent share on eve's own list matches PRD `prd.md:166` and S08 | `list_id` term dropped: `1 failed, 186 passed` | covered |
| S03 "Shared with me" ordering | `tests/test_sharing.py:502-511`; `src/app/routes/pages.py:30` | Other TestSharedWithMe tests keep their intent | `.order_by(TodoList.name)` removed: `1 failed, 186 passed` | covered |
| S10 [runtime] page under 300 ms, cold session | `tests/test_sharing.py:775-785` | With the expire: `PROBE ms=6 queries=47` | Without the expire: `PROBE ms=2 queries=4`, so the expire makes the session cold | covered |
| Docs: Learnings entry, Index row, superseded marks | `docs/LEARNINGS.md`; `CLAUDE.md:32`; `docs/requirements-discovered.md:57,58,75,109`; `docs/decisions-discovered.md:35` | Entry admitted under its header (made 3 times, names a check); marks cite the right ADRs | Does every claim a marked entry still makes hold? RULE-D20 no | finding (1) |
| `docs/ARCHITECTURE.md:17,19` and the `ListAccessDenied` docstring | `access.py:22-27` | Both describe the refusal `get_list_access` raises; "404 for a stranger" fits a missing todo | Distillation test on an edit | covered |
| Security: todo-id path param to refusal body | as the S06 row | One sink body for every no-access shape; authenticated low-privilege tier | Revoked recipient, stranger, nonexistent id | covered |
| Outcome: FR1 malformed email | `src/app/templates/partials/todo_list_content.html:90`; FIS line 175 | Server answers "Invalid email format" (the FR1 outcome) | Does the browser stop `not-an-email` as the ASSUMPTION says? No | finding (3) |
| plan.json against `plan-schema.md` | `plan.json`; `plan.schema.json` required keys | Required keys present; `verified.summary` quotes a runner line | Are path fields project-root-relative? | finding (2) |
| Findings 4, 5, 8, 9 (SURFACED) | earlier report; delta | The delta touches no template, `reorder_lists`, colour field, or share dialog | Regression by the delta | covered |

## Findings

### Code

#### Finding 1 - LOW - RULE-D20 still says todo DELETE and reorder answer 404 with an empty body

- **Reviewer**: Critic (code and gap, refactor-invariants check 1)
- **Confidence**: 100
- **Location**: `docs/requirements-discovered.md:75`
- **Scope relation**: primary
- **Finding**: RULE-D20 keeps "`DELETE` and reorder endpoints answer `404`/`403` with an empty body". Since 499da29 a missing or foreign todo on `DELETE /api/todos/{id}` and `POST /api/todos/{id}/reorder` gets the `partials/error.html` refusal body; the superseded parenthetical f2b0d7b added covers only the status codes.
- **Threatened assumption or invariant**: Deletion completeness covers documentation describing removed response paths; a bullet marked superseded is accurate in every claim it still makes.
- **Evidence**: `curl -X DELETE .../api/todos/nope` as eve answered `List not found [404]`; RULE-D20 text at line 75.
- **Impact**: A reader of the discovered rules expects empty 404 bodies from these endpoints; the file is marked "Discovered – requires validation", so the harm is small.
- **Suggested fix**: Extend the RULE-D20 parenthetical: every refusal, a missing todo included, renders the error fragment through `ListAccessDenied`.
- **Verification needed**: Read line 75 against `curl -X DELETE /api/todos/nope`.
- `Class:` spec-stale
- `Routing:` Note - the upkeep rule for discovered snapshots is not recorded, so the wording is not uniquely determined (as for earlier Finding 6).

### Gap

The gap lens also surfaced Finding 1 (deletion completeness).

#### Finding 2 - LOW - Plan and FIS path fields are git-root-relative, not project-root-relative

- **Reviewer**: Critic (gap)
- **Confidence**: 100
- **Location**: `docs/specs/let-people-share-their-lists/plan.json:3` (`prd`) and every `sourceRefs` entry; `docs/specs/let-people-share-their-lists/s01-view-only-list-sharing.md:3` (`**Plan**:`) and its Required Context entries
- **Scope relation**: pre_existing
- **Finding**: `plan-schema.md` § FIS identity sets the project root as the nearest directory above the plan whose instruction file holds the Project Document Index: `todo-app/` (`todo-app/CLAUDE.md`). Every path field carries a `todo-app/` prefix, which resolves to a non-existent `todo-app/todo-app/docs/...`.
- **Threatened assumption or invariant**: `plan-schema.md` § Canonical serialization ("Path-valued fields are project-root-relative"); `fis-contract.md` § Consuming Upstream Context.
- **Evidence**: `"prd": "todo-app/docs/specs/let-people-share-their-lists/prd.md"`; FIS line 3 `**Plan**: todo-app/docs/specs/let-people-share-their-lists/plan.json`; `todo-app/todo-app` does not exist from the project root. plan.json last changed in 12d6836.
- **Impact**: A skill that resolves these paths strictly (baseline discovery, `ship`) finds no PRD or plan; a lenient reader reads past it, as this review did.
- **Suggested fix**: Have the `andthen:plan` skill rewrite the path fields without the `todo-app/` prefix.
- **Verification needed**: Each path field resolves from `todo-app/`.
- `Class:` code-defect
- `Routing:` Note - the remedy edits `plan.json`, which only `andthen:plan` or the executing session writes, and the FIS is read-only after execution; pre-existing to the narrowed scope.

### Security

No findings. Attacked: the todo-id path param to refusal body flow across stranger, revoked recipient, recipient (403 vs 404) and nonexistent id, exposure tier authenticated low-privilege. No weakness found after attacking assumptions, unhappy paths, hidden coupling, guessed behavior, and incomplete wiring.

### Outcome

#### Finding 3 - LOW - A FIS ASSUMPTION says the browser stops `not-an-email`; the walk shows it reaches the server

- **Reviewer**: Outcome
- **Confidence**: 100
- **Location**: `docs/specs/let-people-share-their-lists/s01-view-only-list-sharing.md:175`; `src/app/templates/partials/todo_list_content.html:90`
- **Scope relation**: pre_existing
- **Finding**: Surprise (documentation): the ASSUMPTION says `type="email"` on the share dialog's `sl-input` makes the browser stop a malformed address before the server answers. In the walk the value was submitted and the server answered "Invalid email format", the outcome FR1 asks for; only the observation is wrong.
- **Threatened assumption or invariant**: The Implementation Observations `ship` lands as durable knowledge describe the built behaviour.
- **Evidence**: agent-browser as owner, share dialog: `not-an-email` + Enter; server log `POST /api/lists/.../shares HTTP/1.1" 200 OK`; `#shared-with` text "Invalid email format SHARED WITH Not shared with anyone".
- **Impact**: `ship` could land a false claim about client-side validation in a document that outlives the FIS.
- **Suggested fix**: Correct the observation when `ship` curates observations: the `sl-input` type does not block an HTMX submit, so the server's message shows for every malformed value.
- **Verification needed**: Re-walk the share dialog with `not-an-email`.
- `Class:` spec-stale
- `Routing:` Note - pre-existing to this scope, and the correction belongs to `ship`'s curation of Implementation Observations.

## Compliance

- Guidelines: no JSON endpoint added (the new raise renders `partials/error.html`); `pyproject.toml` untouched, pytest and httpx stay runtime dependencies.
- Architecture: access still decided in one place (ADR-001); a missing todo reuses the refusal exception and its handler, no second rendering path; 404/403 per ADR-002 unchanged.
- Security awareness: every no-access shape on a todo route returns one body; access check precedes validation and commit in all five handlers.
- UI/UX: no template change in the delta; the owner's stale-page error still shows the generic toast.

## Trust-Boundary Map

- Todo id (path) on get/update/toggle/delete/reorder → `Todo` lookup → missing: `ListAccessDenied(404)`; found: `get_list_access` → 404 stranger / 403 recipient change → refusal handler → one `partials/error.html` body per status.
- Owner revoke `recipient_id` (path) → filter by `list_id` and `user_id` → bulk delete (scope now test-proven).

## Critic Coverage

- code: handler ordering (raise, access check, side effects) in all five handlers; deletion completeness of "Todo not found" and the empty 404s; remaining use of `Response`; seven mutants on isolated copies, each killed by exactly its intended test; the body-equality test checked for wrong-reason equality (422, 401, redirect excluded); the fixture change's effect on the other TestSharedWithMe tests.
- gap: S06/OC03 re-attacked against the new test; S08 revoke scope and second-revoke 200; S03 ordering; S10 cold session (47 vs 4 queries); discovered-doc marks against the current code; plan.json against plan-schema.
- security: as stated under Security.
- outcome: personas owner (stale page), stranger (probe), owner sharing a malformed email; PRD User Flow 5 walked in a browser; narrowings hunted in the changed refusal copy (hidden by the generic toast).

## Verification Evidence

- `uv run pytest` (fast tier = full tier, `docs/KEY_DEVELOPMENT_COMMANDS.md`) – `187 passed in 1.95s` (orchestrator), `187 passed in 1.99s` (reviewer). No linter, type checker or security scanner is configured.
- Mutants on an isolated copy (rsync of the project, own venv) – baseline `187 passed in 2.05s`; M1, M2, M5, M6, M7 (one handler each), revoke `list_id` term, `.order_by(TodoList.name)`: each `1 failed, 186 passed`.
- Query probe (S10) – `PROBE ms=6 queries=47` with the expire, `PROBE ms=2 queries=4` without.
- Runtime – `uv run --offline uvicorn app.main:app --host 127.0.0.1 --port 8931` from the isolated copy against its own `todo.db`; project `todo.db` never opened (sha unchanged); agent-browser session as owner, curl probes as eve; server stopped, port free.
- Visual validation – no UI change in the delta; the owner's stale-page toast seen in the walk.

## Verdict

**Overall readiness: PASS** - code PASS, gap PASS, security PASS, outcome PASS

### Gap

| Dimension     | Score | Threshold | Status |
|---------------|-------|-----------|--------|
| Functionality | 9/10  | >= 7      | PASS |
| Completeness  | 10/10  | >= 9      | PASS |
| Wiring        | 9/10  | >= 8      | PASS |

**Overall: PASS**

## Next Steps

1. No Fix-routed finding: no fix round.
2. Decide the Notes: Finding 1 (RULE-D20 wording), Finding 2 (path prefix, for `andthen:plan` in a later plan or a re-plan), Finding 3 (correct the observation when `ship` curates it).
3. Earlier Findings 4, 5, 8, 9 stay SURFACED.
4. The plan is ready under `plan-schema.md` § Shipping: S01 done, no CRITICAL or HIGH finding open, `uv run pytest` green.
