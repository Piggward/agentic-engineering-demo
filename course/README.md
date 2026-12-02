# Course page

`course.html` is the course page in Swedish: the loop, the format, the days with presentations R1–R5, the gates, the teams, the case brief and what is assessed. It is published at [it-huset.github.io/agentic-engineering-2026/course.html](https://it-huset.github.io/agentic-engineering-2026/course.html) by [`pages.yml`](../.github/workflows/pages.yml) on every push to `main` that changes this folder.

The page is hand-written HTML in one file, with its styles, scripts and logos inline. Visible text lives both in the markup and in the script's data arrays (`LOOP`, `PB` and the rest), so a text change edits both. Its links into the playbook point to the playbook site, because the playbook is not published here.
