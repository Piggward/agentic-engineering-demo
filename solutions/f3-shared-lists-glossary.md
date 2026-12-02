# Ubiquitous Language

> Domain glossary for ToDo app. Use these exact terms in code, documentation, and discussion; avoid the listed synonyms.
>
> **Glossary and nothing else.** A term earns a row when getting its name wrong causes a defect – ambiguity, schema drift, misrouting. A row is one sentence under 200 characters: what the term is and where it lives. Mechanism, rationale, status, and open questions stay in the document that owns them – point, don't restate. A row that needs more is a spec in a cell.

## Lists and todos

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| User | A person registered in the app, identified by their email. | account (for the person), member, customer | |
| List | A named, coloured collection of todos that belongs to one owner. | project, board, folder, collection | |
| Todo | One entry in a list: a title, an optional note, due date and priority, and whether it is completed. | item, task, entry | |
| Owner | The user a list belongs to, and the only user who changes, shares or revokes it. | creator, author, admin | |

## Sharing

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Share | Read-only access to one list that its owner gives to one recipient; as a verb, giving it. | grant, access grant, permission, membership, invite | |
| Shared list | A list with at least one share. | public list, team list, common list | |
| Recipient | A user a list is shared with. | collaborator, guest, member, sharee, follower, viewer (for the person) | |
| Former recipient | A user whose share was revoked, or whose shared list was deleted. | ex-recipient | |
| Stranger | A user who is neither the owner nor a recipient of a list. | outsider, non-member, other user | |
| Access level | What a user may do on one list: owner, viewer or none. | role, permission | |
| Viewer | The access level a recipient holds: may see and search a list, may change nothing. | reader, read-only member | |
| Revoke | The owner ending a share. | unshare, remove access, kick | |
| Shared with | The section on an owner's list that names each recipient. | members, collaborators | |
| Shared with me | The sidebar section where a recipient finds the lists shared with them. | inbox, shared lists (as the section name) | |

## Later phases

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Invitation | Phase 2: a share for an email that has no account yet, waiting until that email registers. | pending share, invite link | |
| Role | Phase 3: a level of access beyond viewer that an owner can give a recipient. | access level (before Phase 3), permission | |
| Editor | Phase 3: a recipient with the role that may change a shared list. | collaborator, contributor | |
| Notification | Phase 4: an in-app notice to a recipient that a list was shared with them or revoked. | alert, email | |

## Rejected

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Re-share | A recipient sharing a list they do not own. Not part of the product. | forward | |
| Link sharing | Access to a list for anyone who holds its link. Not part of the product. | public sharing, invite link | |

## Overloaded Terms

| Term | Context A | Meaning A | Context B | Meaning B |
|------|-----------|-----------|-----------|-----------|
| invite | Later phases | An Invitation: a share for a named email without an account (Phase 2). | Rejected | Link sharing: an "invite link" anyone holding it can open. |
