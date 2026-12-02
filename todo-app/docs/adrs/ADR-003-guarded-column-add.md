# ADR-003: Add new columns with a guarded ALTER in `init_db`

## Status
Accepted (2026-12-02)

## Context
The PRD (FR6, Decisions Log) adds a nullable completer column to `todos` and requires existing `todo.db` files to keep their data. `init_db` calls `create_all` (`src/app/database.py`), which creates missing tables but never adds columns to existing ones.

## Decision
After `create_all`, `init_db` inspects the `todos` table with SQLAlchemy `inspect` and runs `ALTER TABLE todos ADD COLUMN ...` only when the completer column is missing; it does nothing when the column exists. A later column added to an existing table gets the same guard.

## Consequences
- No new dependency; startup stays idempotent.
- Each future column needs its own guard, and SQLite `ADD COLUMN` cannot add constraints such as UNIQUE (see ADR-001).
- The column is nullable, so rows completed before this release keep an empty completer (PRD FR6).

**Reversal**: two-way door – a few lines in `init_db`; adopting a migration tool later replaces them.

## Alternatives Considered
1. **Adopt Alembic** – rejected: exceeds stage prototype and one maintainer in `docs/PRODUCT.md` Proportionality, for one column.
2. **Floor option – recreate the database** – rejected: the PRD Decisions Log keeps existing `todo.db` data.

## Implementation Notes
- Test: start against a database whose `todos` table lacks the column, then confirm the column exists and existing rows survive; a second `init_db` changes nothing.

## Project Compliance
Keeps `create_all` as the schema mechanism (`decisions-discovered.md`, Schema management) and adds no migration tooling.

## References
- `docs/specs/let-people-share-their-lists/prd.md` (FR6, Data Requirements, Decisions Log)
- ADR-001
