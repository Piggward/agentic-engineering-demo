# Ubiquitous Language

> Domain glossary for ToDo app. Use these exact terms in code, documentation, and discussion; avoid the listed synonyms.
>
> **Glossary and nothing else.** A term earns a row when getting its name wrong causes a defect – ambiguity, schema drift, misrouting. A row is one sentence under 200 characters: what the term is and where it lives. Mechanism, rationale, status, and open questions stay in the document that owns them – point, don't restate. A row that needs more is a spec in a cell.

## Identity and Access

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| User | A registered person, identified by a unique email and a password; owns Todo Lists. `database.py` `User`. Code: `User`, `users`. | account, member, visitor (a visitor is someone not yet registered) | |
| Owner | The User a Todo List belongs to; only the owner can change, delete or share the list, while Recipients may change its Tasks (RULE-D02, RULE-D03). Code: `TodoList.user_id`. | – | |
| Register | Create a User from email, password (min 6 chars) and confirmation, then log in at once (REQ-D01). `routes/auth.py` `register`. Code: `POST /auth/register`. | sign up, create account | |
| Log in | Start a Session with email and password, then go to the `next` target or `/app` (REQ-D02, REQ-D04). Code: `POST /auth/login`. | sign in | |
| Log out | End the current Session and clear its cookie (REQ-D03). Code: `POST /auth/logout`. | sign out | |
| Session | A logged-in period: a UUID4 id in the `session_id` cookie, held in memory, fixed 1-hour lifetime (RULE-D08). `core/deps.py` `sessions`. Code: `sessions`, `create_session`. | login | |
| Demo account | The seeded User `demo@example.com` with lists "Work Tasks" and "Personal", created at startup if missing (REQ-D06, REQ-D27). `main.py` `seed_demo_data`. Code: `seed_demo_data`. | – | |

## Todo Lists

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Todo List | A named, colored container of Tasks owned by one User; "list" is the accepted short form in UI copy. `database.py` `TodoList`. Code: `TodoList`, `todo_lists`. | project, category | |
| List name | Required title of a Todo List, max 100 chars, stored trimmed (RULE-D10). Code: `TodoList.name`. | title (that is a Task's) | |
| List description | Optional free text on a Todo List; blank becomes null. Code: `TodoList.description`. | note (that is a Task's) | |
| List color | Hex color shown as the list's indicator, default `#3b82f6`. Code: `TodoList.color`. | – | |
| Active list | The Todo List currently open in the main area and highlighted in the sidebar (REQ-D09). Code: `active_list`. | selected list, current list | |
| Incomplete count | The number of a Todo List's Tasks that are not Completed, shown as the sidebar badge (RULE-D16). The helper `_get_list_todo_count` computes it despite its name. Code: `_get_list_todo_count`. | todo count, open count, badge | |
| Delete list | Remove a Todo List and all its Tasks after confirmation (REQ-D11, RULE-D19). Code: `delete_list`. | – | |
| Share | Grant a registered User access to a Todo List, by email, done by its Owner (`docs/specs/let-people-share-their-lists/prd.md`). | invite, add member | |
| Recipient | A User a Todo List is shared with; changes its Tasks but not the list itself; UI copy says "Shared with me" (`docs/specs/let-people-share-their-lists/prd.md`). | member, collaborator, guest | |

## Tasks

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Task | One thing to do, inside exactly one Todo List; carries a title, note, due date, priority and completion state. Code keeps the name `Todo`. `database.py` `Todo`. Code: `Todo`, `todos`. | todo (code only), item | |
| Task title | Required text of a Task, max 200 chars, stored trimmed (RULE-D11); the field search matches. Code: `Todo.title`. | name (that is a list's) | |
| Task note | Optional free text on a Task; blank becomes null. Code: `Todo.note`. | description (that is a list's) | |
| Quick-add | Create a Task from the title alone in the active list; it gets priority low and goes last (REQ-D13). Code: `create_todo`, `.quick-add-form`. | quick add | |
| Complete | Mark a Task done or undone through its checkbox; sets or clears the completion time (REQ-D16, RULE-D15). Code: `toggle_todo`. | done, check off, finish | |
| Completed | State of a Task that has been marked complete; completed styling wins over overdue, due today and priority (REQ-D14). Code: `Todo.is_completed`, `Todo.completed_at`. | done, closed | |
| Incomplete | State of a Task that is not Completed. Code: `is_completed == False`. | open, pending, active | |
| Search | Case-insensitive substring match on Task titles within the active list (REQ-D19). Code: `search_todos`. | filter | |

## Scheduling and Priority

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Due date | Optional calendar day a Task is due, `YYYY-MM-DD`, time of day ignored (RULE-D13). Code: `Todo.due_date`. | deadline | |
| Overdue | A Task with a due date before the server's local date that is not Completed (RULE-D14). `utils.py` `is_overdue`. Code: `is_overdue`, `.overdue`. | late, past due | |
| Due today | A Task whose due date equals the server's local date, Completed or not (RULE-D14). `utils.py` `is_due_today`. Code: `is_due_today`, `.due-today`. | – | |
| Priority | A Task's importance: `low`, `medium` or `high`; quick-add sets `low`, any other value is coerced to `low` (RULE-D12). Code: `Todo.priority`, `.priority-{low,medium,high}`. | importance, urgency | |

## Ordering

| Term | Definition | Avoid (synonyms) | Bounded Context |
|------|-----------|-------------------|-----------------|
| Position | Integer that orders Todo Lists per User and Tasks per Todo List; new ones are meant to go last (RULE-D17, GAP-D01). Code: `position`. | order, index, rank | |
| Reorder | Change Positions by dragging: lists post the full id order, a Task posts its new index (REQ-D12, REQ-D18). Code: `reorder_lists`, `reorder_todo`. | move, sort | |

## Overloaded Terms

| Term | Context A | Meaning A | Context B | Meaning B |
|------|-----------|-----------|-----------|-----------|
| item | Tasks | a Task row, as in `todo_item.html` and the delete dialog's "this item" | Todo Lists | a sidebar entry for one list, as in `todo_list_item.html`. Say "Task" or "list entry" instead. |
| session | Identity and Access | a logged-in Session | Technical (outside the domain) | a SQLAlchemy database session (`SessionLocal`, `db: Session`). The glossary's Session means only Meaning A. |
| todo | Tasks | the code name of a Task (`Todo`, `/api/todos`) | Todo Lists | the prefix of the container's name, Todo List. Use "Task" for the thing and "Todo List" for the container. |
| count | Todo Lists | the Incomplete count on the badge | Code (helper name) | the helper name `_get_list_todo_count`, which reads as all Tasks. The domain meaning is always incomplete only. |
| index / position | Ordering | the stored Position | Client-side reorder | the DOM index the client sends on Task reorder, which diverges from Position after gaps, duplicates or search (GAP-D02). |
