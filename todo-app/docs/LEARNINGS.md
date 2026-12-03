# Project Learnings

<!-- Traps only, one bullet each: `- **<title>** – <trap + fix>`. Admit a trap only if the code
     and git history don't carry it, it outlives the current initiative, and a frontier model
     doesn't know it or it was made here more than once anyway; an initiative-only trap goes in
     that initiative's PRD, plan, or FIS. Where a lint rule, type, or test could catch the trap,
     the fix names that check, because a red check is enforced and a bullet is not. Before
     appending, check for a reworded duplicate. Delete an entry once a check encodes it. -->

## Templates and HTMX

- **`| e` does not make a value safe inside an inline `onclick` JS string** – the browser HTML-decodes `&#39;` back to `'` before running the handler, so a title like `x');alert(1);//` executes. Found at 6 sites (`todo_item.html`, `todo_list_item.html`, `todo_list_content.html`); with list sharing, a todo written by one User runs in another's session. Fix: drop the inline `onclick` and rely on the `data-*` listeners in `initButtonHandlers` (`static/js/app.js`); where an inline handler must stay, use `{{ value | tojson }}`. A test asserting no `onclick=` on rendered todo and list buttons catches a regression.
- **An `hx-swap-oob="true"` fragment replaces the whole element, classes included** – the OOB swap is outerHTML, so a count span sent as `<span id="list-{id}-count" hx-swap-oob="true">` without `class="list-count"` strips the badge styling after the first Task action (`todo_item_with_oob.html`, `todo_deleted_oob.html`). Fix: copy every attribute of the target element into the OOB fragment, and assert the class, not only the id and number, in the response test.
- **`todo_list_content.html` shows the Recipient header unless `is_owner` is passed** – an undefined flag falls through to the Recipient branch, so a new route rendering this partial without `is_owner=True` hides Edit, Delete and Share from the Owner with no error. Fix: pass `is_owner` from every route that renders it (today `app_list_page` and `get_list`), and add an Owner-header assertion to that route's test.
