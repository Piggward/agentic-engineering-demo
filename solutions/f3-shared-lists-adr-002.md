# ADR-002: Recipient refusals answer 403, no access answers 404

## Status
Accepted

## Context
The shared-lists PRD (`docs/specs/let-people-share-their-lists/prd.md`, FR3 and Open Questions) leaves open whether a recipient's refused change answers 404 (like a missing list) or 403 (like today's foreign todo, GAP-D08 in `docs/requirements-discovered.md`). A user with no access gets 404 per FR3. The browser shows the same error toast for any non-2xx response (`src/app/static/js/app.js`, `htmx:responseError`), so the choice is invisible to users and shows in logs, tests and the access function from ADR-001.

## Decision
A recipient's refused change – to an item, to the list, or a share or revoke attempt – answers 403; a user with no access to the list answers 404, and page routes redirect to `/app`.

Reason: the recipient can open the list, so 404 would misdescribe it; strangers keep learning nothing about which list ids exist.

## Consequences
- The access function from ADR-001 distinguishes viewer from none when an owner level is required.
- Today a stranger gets 403 on todo routes (`src/app/routes/todos.py`); that becomes 404, and `tests/test_todos.py:222` and `:243` change from 403 to 404.

**Reversal**: two-way door – one branch in the access function and the tests that assert the code.

## Alternatives Considered
1. **404 for every refusal** – rejected: misleading for a list the recipient can open, for no user-visible gain.
2. **403 for everyone, strangers included** – rejected: reveals that a list or todo id exists, against FR3's "as a missing list".
3. **Floor option – do nothing: keep today's codes (404 on list routes, 403 on todo routes) and add nothing for recipients** – rejected: leaves strangers' todo 403 that reveals ids, and gives recipients no defined answer.

## Implementation Notes
- Implement in the ADR-001 access function's refusal; no route sets a refusal status itself.

## Project Compliance
- HTML over the wire: the refusal renders `partials/error.html` with the status, or HTMX headers, never JSON.

## References
- ADR-001 – shared-list access model
- PRD: `docs/specs/let-people-share-their-lists/prd.md` (FR3, Open Questions)
