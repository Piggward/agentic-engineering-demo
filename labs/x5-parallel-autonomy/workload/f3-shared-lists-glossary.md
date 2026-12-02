# Ubiquitous Language

> Domain glossary for Todo App. Use these exact terms in code, documentation, and discussion; avoid the listed synonyms.
>
> **Glossary and nothing else.** A term earns a row when getting its name wrong causes a defect – ambiguity, schema drift, misrouting. A row is one sentence under 200 characters: what the term is and where it lives. Mechanism, rationale, status, and open questions stay in the document that owns them – point, don't restate. A row that needs more is a spec in a cell.

## Lists and todos

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| User | A person with a registered email and password who signs in and owns lists. | member, account holder | |
| List | A named collection of todos that one user owns. | project, board | |
| Todo | One piece of work in a list, with a title, optional note, due date and priority. | task, item, ticket | |

## Sharing

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Owner | The one user who created a list; only the owner can share, revoke or manage it. | admin, co-owner | |
| Recipient | A user who holds a share on a list they do not own. | collaborator, guest, member, invitee | |
| Share | One list's access for one recipient, one row per (list, recipient); ADR-001's "access grant" (table `list_shares`). | invite, permission, collaboration | |
| Shared list | A list with at least one share, seen by a recipient under Shared with me. | collaborative list, team list | |
| Shared with me | The sidebar section holding the lists shared with the signed-in user. | Inbox, Shared to me, Incoming | |
| Role | What a share allows: viewer in Phase 1, editor in Phase 2. | access level, permission, rights | |
| Viewer | A recipient whose share lets them read a list and change nothing in it. | guest, read-only user | |
| Invitation | A pending offer of access to an email with no account yet (Phase 2); it becomes a share on registration. | invite, pending share | |
| Revoke | The owner deletes a share and the recipient's access ends. | unshare, remove access, kick | |

## Overloaded Terms

None found. "Account" on the sign-up screens means a user, so it is not a second concept.
