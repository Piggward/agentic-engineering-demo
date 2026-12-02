# Reference solutions

What one run of the foundation lab ([`labs/foundation.md`](../labs/foundation.md)) produced for the shared-lists feature, F2 to F7. Use them to compare with your own artifacts, or to catch up when you join late or a step went wrong. Another run makes other calls, so expect different stories, scenarios and findings: a difference is something to look at, not a mistake.

Run on AndThen 1.4.1 (branch `feat/1.4.1`, commit `6763e735`, plus fixes made that day), 2026-12-01. One fresh agent per skill run in a repo created from this template; the interviews in `clarify`, `decide` and `plan` were answered by an agent playing the participant.

| Step | File | What it is |
|------|------|------------|
| F2 | `f2-shared-lists-prd.md` | The PRD from `clarify`: four FRs in phase 1 (view-only sharing between registered users plus revoke, the MVP), phases 2–4 under Out of Scope |
| F3 | `f3-shared-lists-adr.md` | ADR-001: a share table behind one access function (a one-way door), three weighted options plus the floor |
| F3 | `f3-shared-lists-adr-002.md` | ADR-002: a recipient's refused change gets 403, no access gets 404 (a two-way door). The PRD left this question to `decide` too, so the run wrote two ADRs |
| F3 | `f3-shared-lists-glossary.md` | `docs/UBIQUITOUS_LANGUAGE.md` |
| F4 | `f4-shared-lists-whole-prd/` | The first `plan` run, on the whole PRD: three stories from phase 1. S01 is the walking skeleton; S02 and S03 depend only on S01 and can run at the same time |
| F4 | `f4-shared-lists-fis.md` + `f4-shared-lists-plan.json` | The one-story bundle from the second `plan` run, as it stood before F5: 10 scenarios, 9 tasks, `S01` `pending` |
| F5 | `f5-shared-lists.diff` | The implementation of S01 with F6's fixes, `src/` and `tests/` (63 → 187 tests) |
| F6 | `f6-shared-lists-review.md` | The `review --fix` report: PASS, 0 CRITICAL, 0 HIGH, 2 MEDIUM, 7 LOW, with Remediation Status |
| F6 | `f6-shared-lists-review-followup.md` | The follow-up review the `Next` line asked for: PASS, 3 LOW |
| F7 | `f7-shared-lists-pr.md` | PR title and body from `ship`, with `## Decided without asking` and `## Ship summary` |
| F7 | `f7-shared-lists-handoff.md` | The handoff document from `handoff` |

The F2 file is the PRD as it stood after F2. `decide` later adds two Open Questions rows and one Decisions Log row that point at the ADRs.

## Catching up

Copy what you are missing into `todo-app/`, never over a file of your own. From `todo-app/`:

```bash
D=docs/specs/let-people-share-their-lists
mkdir -p $D docs/adrs
cp ../solutions/f2-shared-lists-prd.md $D/prd.md                                                    # before F3
cp ../solutions/f3-shared-lists-adr.md docs/adrs/ADR-001-shared-list-access-model.md              # before F4
cp ../solutions/f3-shared-lists-adr-002.md docs/adrs/ADR-002-recipient-refusal-status-codes.md    # before F4
cp ../solutions/f3-shared-lists-glossary.md docs/UBIQUITOUS_LANGUAGE.md                            # before F4
cp ../solutions/f4-shared-lists-fis.md $D/s01-view-only-list-sharing.md                            # before F5
cp ../solutions/f4-shared-lists-plan.json $D/plan.json                                             # before F5
```

- **F5 needs the bundle, not a bare FIS.** `exec-plan` reads the FIS's `**Plan**:` and `**Story-ID**:` lines and the `plan.json` they point at, so copy both. The FIS also cites the PRD and both ADRs: copy those too if you have none.
- **The paths assume your PRD is in `docs/specs/let-people-share-their-lists/`**, which `clarify` writes for the lab's request. If yours has another name, use your own directory and edit the FIS's `**Plan**:` line to match.
- Commit what you copied before the next step, as the lab does with your own files.

## Known differences

- The run wrote the bundle's document paths from the git root. They were changed afterwards to the project root `todo-app/`, which AndThen 1.4.1 requires. Finding 2 in the follow-up report is about those old paths and no longer applies.
- The whole-PRD plan comes from an earlier wording of the lab. It is reading material and nothing else here depends on it.
- The PR body was written in a repo where `main` held only the template's first commit, so the pull request also covered the F1–F3 commits.
- X5's workload is a different, older run (five stories) and lives with its scripts in [`labs/x5-parallel-autonomy/workload/`](../labs/x5-parallel-autonomy/workload/).
