# Foundation – the loop for one feature, once

> **The loop:** `[clarify →] plan → exec-plan → review --fix → ship`, with design between `clarify` and `plan` when the work earns it.
> **You'll produce:** one real feature on `todo-app/` (shared lists), from a one-line idea to a merged pull request, with every step's artifact on disk and checked.

This is Day 1's foundation. You run the whole loop for **one feature, once**, on the lab app, so that in the case work you can run it on your own case and spend your attention on judgment, not on commands. Each section below is one step. Each step takes the previous step's artifact as **input**, produces one **output**, and ends with a **verify** checklist and a **sizing check**: *was that the right amount of structure?*

The worked feature is **shared lists**: an owner lets another registered user see one of their lists. The idea is deliberately fuzzy, which is the point.

| Step | Skills | Output |
|------|--------|--------|
| [F1 – Orientation and set up](#f1--orientation-and-set-up) | `now-what`, `init`, `describe` | A project AndThen can navigate |
| [F2 – Clarify](#f2--clarify) | `clarify` | `prd.md` |
| [F3 – Decide](#f3--decide) | `decide`, `domain --mode glossary` | An ADR and a glossary |
| [F4 – Plan](#f4--plan) | `plan` | `plan.json` and a FIS |
| [F5 – Implement](#f5--implement) | `exec-plan <FIS>` | Committed code, proven |
| [F6 – Verify and review](#f6--verify-and-review) | `review --fix` | A review report, findings fixed |
| [F7 – Ship and hand off](#f7--ship-and-hand-off) | `ship`, `handoff` | A merged pull request and a handoff |

## How to work through it

- **Project root is `todo-app/`.** Start Claude Code there, from the repository root:

  1. `cd todo-app`
  2. `claude`

  Every path below, such as `docs/specs/...`, is relative to it.
- **One fresh session per step.** Most pipeline steps end by printing a `Next (fresh session):` line with the full command. Run `/clear`, then paste it. Each step reads the files the previous one wrote, not the chat. `init` prints none (it recommends `clarify`, which is F2), and neither does the glossary run in F3. **Where this lab's order differs from a `Next` line, the lab's order wins.** Each place where that happens says so, as after `decide` in F3: its line usually points at `plan`, and you first name the terms and commit.
- **`<feature-dir>`** is the directory `clarify` prints for your PRD in F2 (it looks like `docs/specs/<something>/`). For example, if it prints `Wrote docs/specs/let-people-share-their-lists/prd.md`, your `<feature-dir>` is `docs/specs/let-people-share-their-lists/`. Write it down. Later steps use it.
- **The recommendation is yours to change.** `clarify`, `decide` and `plan` interview you, each question with a recommended answer. A recommendation you accept unread is a decision nobody made. In F2, F3 and F4 you change or reject at least one, and say why. The skill is a tool, not the judgment: what you put in the prompt, and what you ask after it answers, decide what comes out.
- **Ask one follow-up before you `/clear`.** When a skill has written its artifact, ask: *"What in this are you least sure of, and what did you assume?"* The answer is gone once the session is.
- **Keep a friction log, from the first step.** One row each time you correct the agent or the workflow gets in your way. See [Open your friction log](#open-your-friction-log) below.
- **While a run works.** The long runs (`decide`'s research, `plan`, `exec-plan`, `review --fix`) leave you minutes with nothing to answer, and each of those steps says what to do meanwhile. Three rules hold throughout:
  - Change no tracked file and start no second skill session in `todo-app/`. The run commits files whole from disk, so a stray edit lands in its commit or keeps the file out of it.
  - Write notes in `.agent_temp/` (gitignored) or on paper, never in the running session: what you type there reaches the agent.
  - Check back between your own tasks. A skill stops for your answers and waits until you give them.

  A friction row you owe from earlier in the step is also good work for the wait.
- **Ahead of the room?** Most steps end with a **Going deeper** task. It is optional, and none of them changes what the next step reads. F4 and F5 suggest theirs for a run's wait.
- **Joining late or stuck?** [`solutions/`](../solutions/README.md) has what one run produced in each step (PRD, ADRs, glossary, FIS, review, PR), with the commands to copy in what you are missing. Do not copy them over your own. For F5 you need a **bundle**, not a bare FIS: `exec-plan` requires a FIS whose `**Plan**:` and `**Story-ID**:` header points at a `plan.json` that holds that story, so copy the FIS and its `plan.json` together.
- **Describe symptoms, not fixes**, when something is off ("the scenarios don't cover a non-registered email"). Better input gives better output.

The *Agentic Engineering Playbook* has a guide behind each step if you want the background: *Write and split the task* (F1, F2, F4, F5, F7), *Architecture and context* (F1, F3), *Review and checks* (F5, F6) and *Learn from errors* (F7). Your facilitator has the link.

### Open your friction log

Do this once, before F1. The log is **GitHub issues in your own repo**, one issue per row, labelled `friction`. It is not a file in the repo, on purpose: anything in the working tree ends up in the agent's context, and a raw log reads like instructions.

1. Create the label, from anywhere in your clone:
   ```bash
   gh label create friction --description "A row in the friction log" --color D93F0B
   ```
2. Log a row the moment something happens. One command:
   ```bash
   gh issue create --label friction --title "Friction: F2 – clarify accepted a vague answer" --body "Should have happened: it asks who 'anyone' is. Fix belongs: not sure yet."
   ```
   Or on github.com: **Issues → New issue → Friction**, which gives you the same fields to fill in.

A row says where it happened, what happened, what should have happened, and your guess at where the fix belongs: a test, the spec, a skill or hook, a document, or a line in the rules file. Every step's Verify asks for a row, or for you to say there was none. In F7 you read the rows back and route two of them. Your clone has no GitHub repo of your own behind it? Keep the rows in a text file **outside** the repo instead.

---

## F1 – Orientation and set up

**Skills:** `now-what`, `init`, `describe`. You also meet **right-sizing**.

### Input

- A clone of your own repo created from this one (see the [README](../README.md#get-started)), Claude Code authenticated, AndThen installed as in the [README](../README.md#get-started).
- The prep session (live or recorded).
- **Check the install.** Open a terminal in `todo-app/`. In Claude Code run `/plugin` and confirm `andthen` is installed. If `/andthen:` commands are unknown, restart Claude Code.

### Steps

1. **Start a branch.** Everything ends in a pull request, and AndThen commits to the current branch.
   ```bash
   git switch -c feat/shared-lists
   ```
2. **Warm up (A): know the ground.** The first move in any agentic session is to check the tree is healthy.
   ```bash
   uv run pytest
   ./run.sh        # runs in the foreground
   ```
   Run `./run.sh` in its own terminal (or `bash run.sh` if `./run.sh` won't start, for example on Windows), open http://localhost:8000 (`demo@example.com` / `demo123`), and stop it with Ctrl-C when you're done. Click around. Lists belong to one owner. There is no sharing.
3. **Warm up (B): one change, no skills.** Ask the agent for something tiny and safe, for example: *"Expand the module docstring in `src/app/utils.py` so it says what each helper is for."* Read the diff and re-run the tests. Say out loud what it got right and what you would have done differently. You own every line. When you've formed a view, discard the change: `git restore src/app/utils.py`.
4. **Let `now-what` route a bare repo.** In Claude Code, started in `todo-app/`, run:
   ```text
   /andthen:now-what
   ```
   It inspects the project (setup, codebase, workflow state), prints the chain `clarify (optional) → plan → exec-plan → review --fix → ship`, and offers `init` because the project has no Project Document Index yet. Answer yes. (Started in the repo root instead of `todo-app/`, Claude Code loads the root `CLAUDE.md`, so that is the file `now-what` judges and `init` writes the Index there. Restart in `todo-app/`.)
5. **`init`.** It asks nothing in an existing repository. It adds the **Project Document Index** to the `CLAUDE.md` in `todo-app/`, with short Overview, Guidelines, Key Development Commands and Documentation Lookup Tools sections, without rewriting what is there. It writes a `Key Dev Commands` document with the project's fast and full test commands (the same command here, because the suite has no slower tier), and adds two `.gitignore` entries (`.agent_temp/` and review reports). `PRODUCT.md` and `ARCHITECTURE.md` in `docs/` (see step 6) get an Index entry too. The two discovered files do not, because the Index has no entry for them. Its closing summary then offers extras one line each (role agents, critical rules, more documents, a testing strategy, visual validation). In a repo without `docs/ARCHITECTURE.md` and `docs/PRODUCT.md` it would also offer `describe` and a `Product` document. Both files are committed here, so neither offer appears: `describe` is too heavy to run live (step 6), and F2 needs a `PRODUCT.md` with real content, not an empty template. On your case repo in C1, `init` offers `describe`. **Ignore the offers for now.** If one of them is to rename `CLAUDE.md` to `AGENTS.md`, decline it: the rest of this lab refers to `CLAUDE.md`. An ignored offer writes nothing, and the catalog exercises pick them up when a case needs them.
6. **`describe`: read the map of the code.** `describe` maps an existing codebase into `docs/ARCHITECTURE.md`, `docs/requirements-discovered.md` and `docs/decisions-discovered.md`. It sends parallel subagents over the whole codebase, too heavy a run for the whole room at once, so **do not run it here**. The output of a prepared run is already committed in `todo-app/docs/`, and your facilitator re-runs `/andthen:describe` on screen. You run it yourself on your case repo in C1. If `todo-app/docs/` is missing or empty, tell your facilitator before you go on.
7. **Learn to right-size.** Your facilitator introduces it. This is the whole course in one table:

   | Work | Path | Structure |
   |------|------|-----------|
   | A fix you can state in one sentence | `implement-fix "<request>"` → `ship` | Minimal. Unknown cause or broken build: `triage` first |
   | One real feature | [`clarify` →] `plan` → `exec-plan <FIS>` → `review --fix` → `ship` | One story: one FIS, a one-story `plan.json` |
   | Several features | [`clarify` →] `plan <dir>` → `exec-plan <FIS>` per story → `review --fix` → `ship` | Several stories, a FIS each. `plan` prints the first ready story's command and each story's report names the next. `exec-plan <dir>` runs every story in one sweep, the form for `--auto` and `--worktree` runs, and `--worktree` runs independent stories in parallel |

   The entry test: **if you can't list three acceptance criteria, start with `clarify`; otherwise start with `plan`.** `now-what` applies it for you. `--worktree` and `--auto` are switches, not sizes.

   **Proportionality** sizes the details within a size. `clarify`, `decide`, `plan` and the design skills size what they propose against three facts in `docs/PRODUCT.md`: the project's stage, its scale, and its standing technical non-goals. The first of them you run asks once if the facts are missing, and records your answers.
8. **Commit the setup.** AndThen builds on a tree you can read at a glance, so commit what `init` wrote. Stage by path, never `git add -A`:
   ```bash
   git status --short
   git add CLAUDE.md .gitignore docs
   git commit -m "Set up AndThen"
   ```
   The status should list only the files `init` wrote (`CLAUDE.md`, `.gitignore`, `docs/KEY_DEVELOPMENT_COMMANDS.md`). If something else shows up, find out why before you commit.
### Output

A project AndThen can navigate: a Document Index in `todo-app/CLAUDE.md`, `docs/KEY_DEVELOPMENT_COMMANDS.md`, the `.gitignore` entries, and the committed `describe` output in `docs/`. You are on branch `feat/shared-lists`, with the setup files committed and a clean tree.

### Verify

- [ ] `uv run pytest` passes on a clean tree. Not a formality: a green suite is what lets you trust an agent's changes later.
- [ ] `CLAUDE.md` in `todo-app/` has a `## Project Document Index` section, and every path in it that exists is real.
- [ ] `docs/KEY_DEVELOPMENT_COMMANDS.md` lists a test command, and you ran that exact command by hand and it passed.
- [ ] `.gitignore` contains `.agent_temp/`.
- [ ] In the committed `docs/requirements-discovered.md`, find one discovered requirement. Read its evidence and confidence. It is headed *Discovered – requires validation by team*: it is the code's story about itself, not yet a fact. Name one you would confirm and one you would doubt.
- [ ] You can state the entry test and the three sizes.
- [ ] The `friction` label exists, and you logged a row for this step or can say there was none.

### Sizing check

*Did the app earn `init` and `describe`?* A throwaway script earns neither. A codebase you will live in for weeks, or one you inherited, earns both once, up front. The one-line docstring change in step 3 was the smallest size: no spec, just verify. `implement-fix` is the AndThen version of it.

### Going deeper

Start a fresh session in `todo-app/` and run `/context` before you type anything else. What is loaded already, and which part did `init` add? Then open `docs/decisions-discovered.md` and pick the one discovered decision you would not sign as it stands. Say what evidence you would want first. Write nothing.

---

## F2 – Clarify

**Skill:** `clarify`.

### Input

One line: **"Let people share their lists."** Nothing else. There is no prior PRD; `clarify` is the front of the loop. `todo-app/docs/PRODUCT.md` is already committed and carries a Non-Goals entry saying sharing is out. `clarify` will surface it. Contradicting it is your call, and you should say so explicitly. If the file is missing, tell your facilitator.

### Steps

1. **Sit with the fuzzy idea.** Resist designing. Notice how many decisions that one line leaves open: who can you share with, what can they do, when does access end?
2. **Manual: write three acceptance criteria by hand.** Before running any skill, write three acceptance criteria for "share a list", in Given/When/Then form or plain sentences. Push one to an awkward edge: sharing with an email that has no account, sharing twice, sharing with yourself, revoking. Add one line on what you would leave **out**. Keep it in `.agent_temp/f2-my-criteria.md`.

   The criteria are the point, not the format. Writing them forces product decisions you would otherwise make by accident in code. The tool runs the interrogation faster; it does not replace your judgment about what matters.
3. **With AndThen: run the interview.** In a fresh session:
   ```text
   /andthen:clarify "let people share their lists"
   ```
   What to expect:
   - It states the scope (a feature, so it writes a PRD) and where the file will land.
   - If `docs/PRODUCT.md` has no Proportionality facts, it asks for all three in one question: stage, scale, standing technical non-goals. Answer honestly for the lab app (a prototype, a handful of users, one SQLite file, no external services).
   - It interviews you in rounds, each question with a recommendation first. It always asks at least one round and waits for real answers.
   - **Scope:** when the interview reaches scope, it recommends the smallest MVP. Ask instead for the whole sharing direction (sharing, invitations, roles, notifications) in phases, with view-only sharing between registered users as the first slice and the MVP boundary. Naming the later phases makes that boundary a decision written down rather than an omission, and later steps read it. Leave **how access is modeled** open for `decide` in F3.
   - Then it plays the settled picture back and asks you to confirm it. If the scope adds screens no wireframes cover, it also asks whether design runs before planning. For now answer no; wireframes are the catalog exercise X2.
   - A fresh reviewer checks the PRD and usually puts Notes to you, some marked as blocking. Answer them: they are often real contradictions with the code. Check the code a Note cites before you accept its premise.

   **Let it do its job.** Answer the question asked, and let it push back. If you dictate every answer up front you have skipped discovery and written down your first guess. Answer one thing vaguely on purpose ("anyone should be able to share") and watch it probe.

   **Your input is half the result.** Pair up with a neighbour. One of you runs the bare line above. The other adds two constraints of their own to the prompt, for example:
   ```text
   /andthen:clarify "let people share their lists. Only the owner can share a list, and a recipient can read it but never change it"
   ```
   You compare the two PRDs in step 6. And whichever line you ran: **change or reject at least one recommendation** during the interview, and note which one and why.
4. **Read the PRD.** It prints the path relative to the project root, `docs/specs/<slug>/prd.md`. That directory is your `<feature-dir>`. The PRD is the one planning file that outlives the branch, and every story is cut from it, so this is where you read it carefully. It is long for a one-line idea: start with the MVP boundary, **Out of Scope** and the `If` rules. Then, before you `/clear`, ask the session: *"What in this PRD are you least sure of, and what did you assume?"* Decide whether any answer belongs in the PRD's Open Questions.
5. **Check the Non-Goal, then finish the job.** `clarify` curates `docs/PRODUCT.md`'s Non-Goals in both directions, so the sharing bullet should now be narrowed to what you still reject, or gone. Read it and say whether that matches what you decided. Then read the rest of the file for any line that still says lists are personal only: look in *Vision*, *Product Principles*, *Value Propositions* and *Roadmap Themes*. Depending on your AndThen version, `clarify` has already narrowed those with the Non-Goal; ask the agent to correct any that are left. The *Decisions Log* row is yours either way: a log row is history, so ask the agent to add a new row that reverses the old one and mark the old one superseded, rather than rewrite it. Then the whole product document agrees with the PRD. `decide` and `plan` read it next and would flag the contradiction.
6. **Compare with your hand-written criteria.** Did it ask things you missed, or did you ask things it didn't? The PRD writes each requirement's acceptance criteria as one rule each (`While <precondition>, when <trigger>, the system shall <response>`), with an `If <unwanted condition>, then the system shall <response>` rule per unwanted condition: compare your awkward edge with those `If` rules. Look at **Out of Scope** and the MVP boundary: what got parked on purpose so the first slice stays small?

   Then put your PRD beside your neighbour's. Which questions did the two extra constraints make `clarify` skip, and which requirements differ because of them? Neither PRD is the right one. The difference is what your prompt decided.

### Output

`<feature-dir>/prd.md`, and Proportionality facts and the amended Non-Goal in `docs/PRODUCT.md`. The skill closes on one `Next (fresh session):` line: `decide` when the PRD leaves a design fork open, as the sharing model is, otherwise `plan`. If you get `plan`, go to F3 anyway: the lab needs the ADR.

### Verify

- [ ] You can list at least three concrete, testable acceptance criteria from the PRD, including an `If` rule for an unwanted condition. If you can't, discovery isn't done: go another round.
- [ ] Scope boundaries are explicit. You can say out loud what the first slice will **not** do (invites, roles, notifications).
- [ ] A smallest shippable slice is named (view-only, registered users).
- [ ] The awkward edges (non-user, duplicate, self-share, revoke) have stated expected behavior, or sit in Open Questions on purpose.
- [ ] `docs/PRODUCT.md` has a Proportionality section with stage, scale and technical non-goals, and no longer says sharing is out.
- [ ] The PRD is **decision-ready**: someone could design and plan from it without guessing.
- [ ] You changed or rejected at least one recommendation and can say why, and you can name one thing your neighbour's prompt changed in their PRD.
- [ ] You logged a friction row for this step, or can say there was none.

### Sizing check

*Did "shared lists" earn a full `clarify` conversation?* Yes. A one-line idea that fans out into a dozen scope and edge-case forks is what discovery is for. For a sentence with no real unknowns ("rename the *Done* button to *Complete*"), no: that is `implement-fix`, where the requirement is the sentence. If your clarification is trying to pin down all of collaboration at once (invites, roles, assignment, notifications), that is a product, not a feature. Name the first slice and defer the rest.

### Going deeper

More requirements, by hand. Take the next slice after view-only sharing (inviting someone who has no account) and write three acceptance criteria for it in `.agent_temp/f2-next-slice.md`, one of them an unwanted condition. Then find the lines in your PRD's Open Questions that those criteria would force you to close. Do not run `clarify` on it: the PRD stays as it is.

---

## F3 – Decide

**Skills:** `decide`, then `domain --mode glossary`. You apply what the Day 1 talk on working as an architect covered. This step does not re-teach it.

### Input

`<feature-dir>/prd.md` from F2. Open its *Decisions Log*, *Constraints & Assumptions* and *Open Questions*. The design fork to find: **how is "this user may see that list" modeled?** Three real options: an access grant per list, ownership at a workspace level, or an invite link. Your PRD may already park workspaces or links in Out of Scope. `decide` can drop or flag an option instead of comparing it, citing what rules it out, so an option that `docs/PRODUCT.md`'s Non-Goals or the PRD's Out of Scope excludes can end up listed as rejected and not scored.

### Steps

1. **Settle the fork with `decide`.** In a fresh session, point it at the PRD:
   ```text
   /andthen:decide <feature-dir>
   ```
   What to expect:
   - It lists the decision points and sorts each: already settled by the code or an ADR (cited, not asked), a requirement (goes back to the PRD via `clarify`), a choice that binds beyond one story or is costly to reverse (decided now), or local to one story (left to `plan`). It asks you to confirm the sorting, and you can add, drop or move a point.
   - A decision where no option stands out is **contested** and gets a weighted trade-off. It proposes options, criteria and weights and asks you to confirm or adjust **before** researching. That gate is the whole point, so don't rush it. **Change at least one weight or criterion** to what you believe matters for this app, and note why: the table only adds up what you put into it. It compares five options unless you name a count; say *"compare three options"* if it proposes more. To steer it toward the three above, name them: *"compare three options: an access grant per list, workspace ownership, an invite link"*. It can still flag one that `docs/PRODUCT.md` rules out. Every option set includes the floor option: the smallest that still meets the criteria, usually do nothing or extend what exists.
   - After the research it recommends one option and asks whether to accept it, refine it or go deeper. The research, and a reviewer's check of the recommendation, run in subagents, so expect a wait before this question, and another before the playback while the second opinion below runs. While it researches, write in `.agent_temp/f3-prediction.md` which option you expect to win under the weights you just confirmed, and which criterion decides it. Compare when the recommendation comes. Where your host can draw an interactive visual in the chat, it first shows the weighted scores with weights you can move: try yours and see whether the winner changes. A weight you keep counts as a refine.
   - Each decision is labelled a **one-way or two-way door**: costly or cheap to reverse. Close options on a two-way door skip the analysis, because either pick is cheap to undo. Expect it to tell you when a fork does not earn one.
   - For a one-way door it takes one read-only second opinion from a fresh `oracle` subagent before the playback. An objection the skill accepts reopens the question. One the decision is kept over is named in the playback, with the reason, and lands in the ADR's *Consequences*.
   - Before it writes anything it plays the settled set back and, in the same question, asks whether the ADRs go in as `Accepted` or `Proposed`. You just decided, so `Accepted`.
2. **Read the ADR.** It lands in `docs/adrs/` (`ADR-001…`) and is registered in `docs/DECISIONS.md`. A run may write more than one; read the one for the sharing model. Find the **Reversal** line: which kind of door is it, and what would reversing it take? Find **Alternatives Considered**: the rejected options and why, plus the floor option (do nothing, or extend what exists). Then open the PRD: every line that parked the sharing model for an ADR, in *Open Questions*, the *Decisions Log* or elsewhere, should now name the ADR that settles it, with its own text intact. `decide` changes nothing else in the PRD, because a requirement goes back through `clarify`. If a line still calls the model open, that is not your mistake: tell the session to point it at the ADR too, because `plan` reads the PRD next.

   `decide` closes on a `Next` line, usually for `plan`. Don't run it yet: the lab's order wins, so name the terms (step 3) and commit (step 5) first.
3. **Name the terms.** In a fresh session:
   ```text
   /andthen:domain --mode glossary shared lists
   ```
   It reads the code, the PRD and your ADR, pulls out the domain terms (list, owner, recipient or member, share, invitation), clusters synonyms under one canonical term, and flags a word that means two things if it finds one. It asks nothing and prints no `Next` line. It merges into any existing glossary rather than overwriting it. When it creates the glossary, a subagent writes the first version and adds its Index entry to `CLAUDE.md`.
4. **Read the glossary.** It lands in `docs/UBIQUITOUS_LANGUAGE.md`. Look at the **Avoid** column: it bans the synonyms ("collaborator", "guest") that would otherwise drift into the spec. `plan` reads this document next. Compare the **Avoid** column with the words the PRD and the ADR use. For each clash, decide: if the ban is wrong, ask the agent to amend the glossary row; if the ban is right, leave the PRD and ADR as they are and note the term, because F4's Verify checks that the FIS uses the glossary's terms.
5. **Commit the design artifacts.** `plan` and `exec-plan` start from a readable tree. Stage by path, never `git add -A`:
   ```bash
   git status --short -uall
   git add docs CLAUDE.md
   git commit -m "Add shared-lists PRD, ADR and glossary"
   ```
   The status should list the PRD, the `docs/PRODUCT.md` changes from F2, the ADRs, `docs/DECISIONS.md`, `docs/UBIQUITOUS_LANGUAGE.md`, any `docs/research/` trade-off files, and `CLAUDE.md`, where Decisions and Ubiquitous Language got Index entries. Review reports and `.agent_temp/` are gitignored.

### Output

The ADR for the sharing model in `docs/adrs/` (a run may write more than one), each with its row in `docs/DECISIONS.md`, and `docs/UBIQUITOUS_LANGUAGE.md`.

### Verify

- [ ] The decision in the ADR for the sharing model (a run may write more than one) is one option, stated plainly, with a reason that names the criteria that decided it.
- [ ] **Alternatives Considered** includes the rejected options and the floor option, and the **Reversal** line says one-way or two-way and what reversing takes.
- [ ] `docs/DECISIONS.md` has a row for each ADR, with the status you chose.
- [ ] Every PRD line that parked the sharing model names the ADR that settles it, and still reads as it did otherwise.
- [ ] Glossary terms are canonical: one name per concept, banned synonyms in **Avoid**, no mechanism or rationale smuggled into a cell.
- [ ] Both are ready for the next step: the FIS can cite the ADR and use the glossary's terms, and you know which words in the PRD and ADR the glossary bans.
- [ ] You changed at least one weight or criterion before the research ran, and can say whether it moved the recommendation.
- [ ] You logged a friction row for this step, or can say there was none.

### Sizing check

*Did this fork earn an ADR and a glossary?* For the sharing model, yes: a real fork with different long-term consequences, and new words the spec must use consistently. For renaming a button, no: no fork, no new vocabulary, straight to `implement-fix` or `plan`. Two ways to go the other direction: a question only running code can answer goes to `spike` (X1), and a tangle of subdomains and unclear boundaries across many features wants a Domain Map (X3), not one ADR.

### Going deeper

Two tasks, the first without a skill.

1. **Reverse your own ADR.** Write three lines: what would have to be true about this app for the runner-up option to win? Then ask the agent the same question and compare. If neither of you can answer, the decision was not contested.
2. **A second decision.** Pick a fork from the PRD's Open Questions that belongs to a **later** phase, such as how an invitation reaches someone without an account, and run `/andthen:decide "<the fork>"` in a fresh session. When it asks, record the ADR as `Proposed`, not `Accepted`. It lands in `docs/adrs/` next to the first. If you already committed in step 5, commit it on its own: `git add docs`, then `git commit -m "Add proposed ADR"`. It must not touch the view-only slice: if it does, you picked a fork from the wrong phase.

---

## F4 – Plan

**Skill:** `plan`, run twice. Once to see how it sizes the whole PRD, then once as a single story.

### Input

`<feature-dir>/prd.md`, the ADR and `docs/DECISIONS.md`, and the glossary. `plan` reads the Index documents whose triggers match, so you don't paste any of them in.

### Steps

1. **Plan the whole PRD, and only read it.** In a fresh session:
   ```text
   /andthen:plan <feature-dir>
   ```
   `plan` decides whether the PRD is one story or several, asks about missing requirements, writes `plan.json` and a FIS per story, reviews them together, then runs a final round of open questions. It writes the walking skeleton's FIS first, then the other stories' FIS in parallel, and it is still the slowest run of the day. It also stops for your answers several times, and it can run `clarify` inside itself to amend the PRD, with that skill's own questions: start it, write the skeleton in step 2 while it works, and go back to it each time it asks. The final round asks one question per decision still open. A reading the run could defend on its own is not asked: it is written as an `ASSUMPTION:` line and listed under `Assumed:` in the closing reply, so read that list too, for the assumptions that touch the slice you build in step 3 (share view-only, revoke). This plan is reading material that you park, so here, and only here, you may take the recommendations as a batch. In step 3 the answers land in the FIS you build from, and there you read each one. **Do not run `exec-plan` on the result.** Read:
   - `plan.json`: how many stories, each one's `scope`, and the `dependsOn` edges between them. An edge is every order the run must keep: a story that uses what another built, and also two stories that change the same or adjacent lines. Which could run at the same time?
   - Any `OVERSIZE:` line. It means one story is too big for a single run. In this run the skill re-cuts that story into thinner ones, or asks in the final round whether to trade away the requirement that makes it big. A well-cut plan has none.
   - Where the story seams fall relative to your ADR and glossary.
   - Whether story S01 is a **walking skeleton**: when the main flow crosses several stories, the first story's `scope` says it is the thinnest end-to-end path of that flow, and every story that thickens it lists S01 in `dependsOn`.

   If your PRD's scope was narrow and you got one story, that is an answer too: your PRD is one story. Your facilitator shows what a several-story plan looks like on a wider scope.

   **See it as a picture.** `plan.json` is data, and a dependency graph is easier to read drawn. In a fresh session:
   ```text
   /andthen:visualize <feature-dir>/plan.json "story dependencies, and which stories could run at the same time"
   ```
   It writes one self-contained page, `.agent_temp/visualize/plan.html`, and looks at the rendered page before it hands it over. With no browser in reach it reports the page as **unchecked**: open it yourself. Compare it with what you read out of the JSON: did you get the parallel stories right? The page is a derived copy and is never committed. If you run AndThen Studio (the guide's Setup tab installs it, and the dev container has it), its Plan board shows the same plan, live.

   Then park the result so the next run starts clean. Because this run is reading material, its edits to `prd.md` are parked too: answers in the requirements round and the final round can each edit it, through a `clarify` run inside `plan`. Save the PRD diff beside the parked plan, then restore the PRD you committed in F3:
   ```bash
   mkdir -p .agent_temp/whole-prd-plan
   mv <feature-dir>/plan.json <feature-dir>/s*.md .agent_temp/whole-prd-plan/
   git diff <feature-dir>/prd.md > .agent_temp/whole-prd-plan/prd.diff
   git restore <feature-dir>/prd.md
   ```
   `git status --short` should now show nothing. If the run changed another tracked file, such as `docs/PRODUCT.md`, append its diff with `git diff docs/PRODUCT.md >> .agent_temp/whole-prd-plan/prd.diff`, then `git restore docs/PRODUCT.md`.
2. **Manual: write the FIS skeleton for the slice you will build.** The slice is **share a list, view-only**: an owner lets one registered user *read* one of their lists, and can revoke. Before running the skill, write in `.agent_temp/f4-my-fis.md`:
   - **Intent**: one sentence, why this exists.
   - **Expected Outcomes**: two or three, one sentence each.
   - **Acceptance Scenarios**: three in Given/When/Then, including the awkward ones. What happens when the owner shares with an email that isn't registered? What can the recipient *not* do, and how would you observe that they can't?
   - **What We're NOT Doing**: what is parked on purpose.
   - **Tasks**: three or four, each with a `Verify` line: a command you could run or a thing you could inspect.

   The format is easy; the real decisions are in the scenarios (you just made one about non-registered emails). The tool writes it faster and grounds it in the code; it does not make the calls for you.
3. **With AndThen: plan it as one story.** In a fresh session:
   ```text
   /andthen:plan "<feature-dir>/ as one story: share a list view-only with a registered user, and revoke"
   ```
   "As one story" overrides the sizing: a vertical slice that fits one fresh-context run is one story. If the FIS still comes out past the size limit, the run prints `OVERSIZE:` and asks whether to slice it or keep one story. Here, keep one story: the rest of the day runs one FIS through F5–F7. Expect a requirements round, a self-review by a fresh reviewer, and a final round of open questions. The run closes with an `Approach:` block (how the story will be built, and the simpler option it was chosen over where the FIS names one), then `Decided:` and `Assumed:` lists. Read them: each open item is listed with what settled it. `Assumed:` lists what the run settled without your answer: a reading it could defend on its own, or a question nobody answered. The skill writes no code. While it works, and never while it waits for your answer, Going deeper below fits: it reads only the parked plan.

   This time **read every question in the requirements round and the final round**, and change or reject at least one recommendation. A final round can be empty. If the run asked nothing you disagree with, pick one line under `Assumed:` that you would settle differently (a scenario, if `Assumed:` is empty) and tell the session to amend the FIS with your answer, and the PRD too if it changes a requirement. Each answer becomes a line in the contract `exec-plan` builds from, so an answer you did not read is a requirement you did not choose.
4. **Compare with your skeleton.** Did it find edge cases you missed, or the other way round? Look at how it grounds tasks in real files in this repo (routes, models, templates), and at **What We're NOT Doing** and **Architecture Decision**, which should point at your ADR. Then, before you `/clear`, ask the session: *"Which scenario in this FIS is weakest proved, and what did you assume about the code?"* If the answer names a real gap, tell it to amend the FIS now.
5. **Commit any PRD change.** F5 starts with nothing uncommitted but the bundle. Read `git diff <feature-dir>/prd.md`: since you restored the PRD in step 1, it shows only this run's changes. If it changed and you agree, commit it by path:
   ```bash
   git commit -m "Amend shared-lists PRD from planning" -- <feature-dir>/prd.md
   ```
   Leave `plan.json` and the FIS uncommitted: `exec-plan` commits them with the story.

### Output

`<feature-dir>/s01-<name>.md` (the FIS) and a one-story `<feature-dir>/plan.json` beside it, with story `S01` `pending`, plus any PRD amendment committed. (Story IDs and scenario IDs both start at `S01`; this lab always says "story S01" or "scenario S03" to keep them apart.) The skill closes on `Next (fresh session): /andthen:exec-plan <fis-path>`.

### Verify

A spec you can't verify against isn't a contract.

- [ ] Every acceptance scenario is **observable**: you could click or query something to confirm it, and it has a way to be proved, either a bound `Proof` on an existing test or a task `Verify` in one of the three forms: a test (`file#test`, which may be one the task itself writes), `cmd:` or `inspect:`.
- [ ] Each scenario traces to an Expected Outcome (`[OC01]` tags).
- [ ] **What We're NOT Doing** is explicit; you can say what this won't do.
- [ ] The **Architecture Decision** matches your ADR instead of reopening it, and the FIS uses your glossary's terms.
- [ ] It is **execution-sized**: any `OVERSIZE:` is answered (in this lab, keep one story), and it is one coherent slice rather than three features in a trench coat.
- [ ] `plan.json` has one story, story `S01`, `status: pending`, `dependsOn: []`.
- [ ] You opened the visualized whole-PRD plan and can point at two stories that could run at the same time, or say why none can.
- [ ] In the one-story run you changed or rejected at least one recommendation, or had one `Assumed:` line amended, and can say why.
- [ ] You logged a friction row for this step, or can say there was none.

### Sizing check

*Was a FIS the right amount of structure?* For view-only sharing, which touches the data model and permissions: yes. For renaming a button: no, that is `implement-fix`. The other direction matters just as much: if the FIS comes out secretly huge, with unrelated scenarios and several demos hiding in it, climb to several stories rather than writing a bigger spec. That is what step 1 showed you. On your own case, take the slice when `OVERSIZE:` asks; step 3 keeps one story only because this lab runs one FIS through F5–F7.

### Going deeper

Open the parked plan in `.agent_temp/whole-prd-plan/`. If your whole-PRD run made one story, use [`solutions/f4-shared-lists-whole-prd/`](../solutions/f4-shared-lists-whole-prd/) instead. Pick the story you would have cut differently. Write, in `.agent_temp/f4-my-cut.md`, the two stories you would make of it: one scenario each, and the `dependsOn` edge between them. Is each still a vertical slice you could demo, or did you cut by layer? Change nothing in `<feature-dir>`.

---

## F5 – Implement

**Skill:** `exec-plan <FIS>`.

### Input

The FIS and `plan.json` from F4. Start on `feat/shared-lists` with `uv run pytest` green and `git status` showing nothing but the F4 bundle (`plan.json` and the FIS), which `exec-plan` commits with the story. If anything else is uncommitted, commit it by path first.

### Steps

1. **Read the FIS the way the agent will.** Open `<feature-dir>/s01-<name>.md`. Read one task and its `Verify` line. The FIS tells you what to build and how to check it. You own the intent and the boundaries; the agent owns the code inside them.
2. **Run it.** In a fresh session, paste the line `plan` printed:
   ```text
   /andthen:exec-plan <feature-dir>/s01-<name>.md
   ```
   There is no hand-implementation step here: the loop you would do by hand (change, run the check, repeat) is what the skill runs, task by task. Watch for:
   - **Tasks in FIS order**, each passing its `Verify` before the next. Your session writes the code itself, so this is the long, context-heavy part. Tests are written through the `testing` skill.
   - **Falsifiability**: a test must fail when the behavior it protects is removed.
   - **The full proof run.** After the tasks it runs the project's full test tier once, then every `Proof` and `Verify` target the FIS names, and every Final Validation Checklist item if the FIS has that section (it is left out unless the feature needs a check nothing else makes). It keeps one line per proof: what ran, the exit status, the runner's own result line.
   - **A fresh reviewer.** It spawns a reviewer that did not write the code (`review --quick --fix`) over the story's changes. A quick pass gives findings, not a verdict. F6 gives the verdict. The story has screens, so a second fresh reviewer then checks them in a browser (`visual-validation`) before the story is `done`: expect extra permission prompts.
   - **Commit.** A commit with a brief subject and `Story-ID:` and `Plan:` trailers, and the story's row in `plan.json` set to `done`. Each finished story then gets one `simplify-code` pass over its code. When the pass changes something, it lands as a separate `refactor` commit carrying the story's trailers. It can also tidy code beside the story's own, so read that commit's file list.
   - **The report.** It leads with what lets you answer for the story without reading the diff: *How it works*, *Where to read closely*, and a `Decided without asking:` list, each `ASSUMPTION:` line and each reading the run chose for you, or `none`. Then the `Reviewed:` line (what reviewed the change, what stays open). Commits, tidies and proof lines follow as reference, and it ends on `Next (fresh session):`. Read the `Decided without asking:` list: every line on it is a call you did not make.

   If it stops on a red gate, that is work to finish, not a caveat. A failed story ends with a route out: `review --fix` over the story's changed paths, then `exec-plan` again on the same FIS.

   **While it works**, write two lines in `.agent_temp/f5-predictions.md`: the file you would read most closely, and the FIS line you expect the run to have to guess at. Reread the FIS for this if you like, but not its last section, which the run is writing. Then read the next story in the parked plan, the first half of Going deeper below. When the report comes, compare your two lines with *Where to read closely* and `Decided without asking:` before you `/clear`: the report lives only in the session.
3. **Read what it learned.** Open the `## Implementation Observations` section at the bottom of the FIS: traps, drift from the spec, things it noticed but did not touch. In the case work this is the **reflection between stories**: before the next FIS runs, you check it against what this story taught you.

### Output

The slice in code, committed. `plan.json` shows story `S01` as `done` with a `verified` summary.

### Verify

The agent attested. You still check, and it is cheap because the FIS says exactly what to check.

- [ ] In `plan.json`, story `S01` is `status: done` and `verified.summary` quotes a **run** check: the command, its exit status, and the runner's own result line. "Looks right" and an exit code alone don't count.
- [ ] **Run that command yourself.** Same result?
- [ ] `git log -3` shows the story commit with `Story-ID: S01` (the story) and `Plan:` trailers, and a `refactor` commit if the simplify pass changed something. `git status` is clean: you started with only the F4 bundle uncommitted, and `exec-plan` committed it with the story.
- [ ] Story `S01`'s `completedTaskIds` in `plan.json` lists every task in the FIS, and the report has a passing proof line behind each task's `Verify`. The FIS itself only gains the `## Implementation Observations` section.
- [ ] **Check it in a browser yourself.** Start `./run.sh`, register a second user in a private window, then share a list with them as the demo user (sharing needs an account behind the email), and check that they can read the list but not change it. Then revoke and reload as the second user. If you see shares you did not make, the run's visual check left them: ignore them.
- [ ] The report's `Reviewed:` line says a fresh reviewer looked, and you know what it left open.
- [ ] You logged a friction row for this step, or can say there was none. A run that stopped, or a check you had to redo by hand, is a row.

> **Tests pass is not it works.** Green tests prove the scenarios you *wrote* in F4. Whether those were the right and complete scenarios is F6's question. If a scenario could not be proved because it was written un-observably, fix the *spec*, then re-run.

### Sizing check

*Was `exec-plan` on a FIS the right amount of structure?* For a feature with a real FIS and tasks across the data model and permissions: yes, you want the task-by-task proof loop. For a one-sentence change there is no FIS to execute, and `implement-fix` gives you the same verify discipline without a contract. Several stories would mean `exec-plan` on each story's FIS in turn, a fresh session each, or `exec-plan <dir>` to run every story in one sweep (the form for `--auto` and `--worktree` runs).

### Going deeper

The reflection between stories, which you do for real in the case work. While the run in step 2 works, open the story in `.agent_temp/whole-prd-plan/` that would come after this slice and read it. After step 3, read it again against the `## Implementation Observations`. Name one line in that FIS you would change before running it, and one you can now confirm. Change nothing: that plan is parked.

---

## F6 – Verify and review

**Skill:** `review --fix`.

### Input

The committed slice from F5, `plan.json` (story `S01` done) and the FIS. Re-read the FIS's **Acceptance Scenarios**: that is your independent checklist, not the agent's attestation.

### Steps

1. **Manual: hunt for a gap yourself.** Pick the acceptance scenario where a recipient must **not** be able to change a view-only list, *including by sending the request directly* (in the reference FIS this is scenario S05; yours may be numbered differently). Your repo ships no planted bug. The hunt is a test of your own implementation, in three moves, from a clean tree:
   - **Try it as the viewer, bypassing the UI.** Open the mutating handlers (`src/app/routes/todos.py`, `src/app/routes/todo_lists.py`). If they call a shared function for access, follow the call to where the check is made. Then send a mutating request as the recipient directly: replay an owner's request from the browser's network tab with the viewer's session cookie (*copy as cURL*), or write a few lines in a scratch test with the test client. A scratch test in `.agent_temp/` (gitignored) that imports the suite's fixtures from `tests.conftest` needs the project root on the import path: `PYTHONPATH=. uv run pytest <file>`. Does the server refuse it (403), or is the only thing stopping a viewer a hidden button in the template?
   - **Read the scenario's test.** Does it drive the **route**, or only click the UI? A test that only clicks the UI never asked the real question.
   - **Falsify the test.** Weaken the server-side check in one handler: lower the access level it requires (from owner to viewer, say), or comment the check out. Run `uv run pytest`, then put it back with `git restore <file>`. Red counts only when a test for the recipient fails on the refusal while the owner's tests still pass: if the check also returns the object the handler uses, commenting it out crashes the handler and turns everything red for the wrong reason. **Green means the suite is lying**: it asserted what the UI shows, not the invariant the server must hold.

   Either outcome is useful. If the server refuses and the test goes red, you have confirmed the rule by evidence, which is what review will also do. If not, you found the gap yourself. One thing that is not your bug: unless your ADR or FIS settled it (a `decide` run in F3 may have made every route answer the same), a stranger gets 403 on todo routes but 404 on list routes. That predates the feature (`GAP-D08` in `docs/requirements-discovered.md`). Reading code against the contract is the durable skill; the tool confirms it faster.

   Write your notes in `.agent_temp/f6-hunt.md` before you start step 2: the review writes its report while it still works, so notes written later are no longer only yours. Then run `git status --short`: it must print nothing, because the review must read your real check, not the one you weakened.
2. **With AndThen: run the plan-level review.** In a fresh session, paste the line `exec-plan` printed:
   ```text
   /andthen:review --fix <feature-dir>/plan.json
   ```
   Review runs in a fresh reviewer that did not write the code, against the FIS and PRD as the intent baseline. It picks the lenses itself and typically chains them: `code`, `gap` (does it match the FIS), `security` where its trigger fires (this diff touches authorization), and `outcome` (does it solve the PRD's problem). One reviewer subagent runs all the lenses in one long pass. A large diff (20 or more changed files, 1000 or more changed lines, or three or more top-level modules) is split instead: one reviewer per part, then a pass over the seams between the parts. This feature's diff can cross that line. It proves coverage before it gives a verdict, then routes each finding **Fix** (mechanical, safe to apply) or **Note** (surfaced for you). `--fix` then applies the Fix findings in one round, with no re-review, and commits the verified change by path. It may dispatch implementer subagents for that, tests first. This is the heaviest step for your quota, and each extra subagent adds to it. The report is written beside `plan.json` and is gitignored by default.

   **While it works**, do F5's Going deeper if you skipped it: the Implementation Observations exist now. Or read F7's *What stays and what goes*, so you know what you are answering when `ship` asks. Not F6's own Going deeper: it changes a tracked file.
3. **Compare the report with your hunt.** Did review prove the bypass you suspected, citing the unguarded handler? Did it confirm the scenarios that genuinely pass, and correctly dismiss things you parked in **What We're NOT Doing** (no "you forgot editor roles")?
4. **Settle the rest.** Open `## Remediation Status` in the report. Fix findings are resolved or deferred with a reason. **Note** findings are untouched until you decide: fix it, or defer it on purpose. The run ends on one question covering every Note: slow down here. A Fix blocked by an open decision lands in `docs/TECH-DEBT-BACKLOG.md` after you approve it. The `Next (fresh session):` line is in the skill's output, just above that closing question, not in the report file. Usually it is `ship`. If it is a follow-up `review --fix`, run it: a session that did not apply the fixes should re-read them. `Next: blocked` means a CRITICAL or HIGH finding is deferred: settle it before F7. If it is a `decide` on the report, the review left a finding about the design itself, which the skill routes before `ship`. Here the lab's order wins: do not run it. Go on to F7 and type the `ship` command from its step 2. `ship` can list those findings under *What stays open* in the pull-request text; in F7 step 3, check that it does. If one of them is CRITICAL or HIGH, `ship` asks whether to ship anyway, and that is the Note you explain in Verify. On your own case, settling them first is your call.

   Resist "while I'm here" cleanup. Findings are routed, not a flat to-do list. If you spot something out of scope, surface it; don't bundle it in. That holds at the closing question too: each Note comes with a recommendation, and one to fix something outside this feature is still yours to turn down.
5. **Re-run the checks yourself** after the last fix round, the follow-up review's included: `uv run pytest`. The agent ran the tests too; this is your own check of its claim, and a run before a later fix round no longer counts.

### Output

A review report beside `plan.json`, the Fix-routed findings applied and committed (`git log -1` shows the commit), and the skill's `Next (fresh session):` line, for `ship`, or for a `decide` you park.

### Verify

- [ ] The overall readiness is **PASS**, or **FAIL** with a `**Remediated**:` line under the report's title and every finding behind it resolved. No CRITICAL or HIGH finding is open: a *deferred* one counts as open. If a Note you chose to keep holds readiness back, you can say why.
- [ ] Every acceptance scenario traces to evidence that was actually run, in the report's coverage matrix, and you spot-checked one.
- [ ] The direct-request path is refused server-side, and a test that drives the route fails on the refusal if the check is weakened.
- [ ] Every **Fix** finding is resolved with evidence, and every **Note** is decided by you, not waved through.
- [ ] No fix crept past the FIS (no editor roles, no notifications).
- [ ] Any follow-up review the report asked for has run, and `uv run pytest` passes after the last fix round. You can say in one sentence how much you trust this change and why.
- [ ] You logged a friction row for this step, or can say there was none. A finding you disagree with is a row.

### Sizing check

*Was a full `review` the right weight?* For an authorization-bearing feature touching mutating routes, yes: a missed enforcement check is a real vulnerability, so you want spec fit, code, and security together. For a one-line copy tweak mid-flow, a full report is overkill: `review --quick` gives one pass's findings inline. Match the review weight to the risk of the change. If the feature has a UI surface, the UI lens is `visual-validation` (X2).

### Going deeper

Falsify a second test, once no run is working. Pick another acceptance scenario, find the line of code that makes it true, weaken it, and run `uv run pytest`. Put it back with `git restore <file>`. Red in that scenario's test, not a crash everywhere, means the test protects the behavior. Green is a finding review did not report: log it as a friction row, with the scenario and the test.

---

## F7 – Ship and hand off

**Skills:** `ship`, `handoff`.

### Input

A reviewed branch: `plan.json` with story `S01` done, a clean review, and the `Next (fresh session):` line `review` printed, for `ship`, or for a `decide` you park (step 2 has the `ship` command either way). The pull-request target is your own repo created from this one.

### What stays and what goes

`ship` deletes files, on your yes. Know which before you answer:

| After the merge | Which files | Why |
|-----------------|-------------|-----|
| **Stays on `main`** | `docs/PRODUCT.md`, `prd.md` (gains a `> **Shipped**:` line when the bundle is deleted), the ADRs and `docs/DECISIONS.md`, the glossary, the code and its tests, `docs/LEARNINGS.md`, `docs/TECH-DEBT-BACKLOG.md` if a run created one | They describe the product, and the next piece of work reads them |
| **Lived on the branch only** | `plan.json` and the FIS files | A plan governs one branch and goes stale when it merges. `ship` first moves what the FIS learned into Learnings, then deletes them if you say yes |
| **Never left your machine** | review reports (gitignored), everything in `.agent_temp/`: handoffs, visualize pages, your own notes | Working files for one run |
| **On GitHub** | the pull request, your friction issues | The pull request text carries the intent and the proof once the plan files are gone |

Two rules, one per part of the course, because they differ:

- **In this lab: delete, then squash-merge.** That is AndThen's default and what most teams will do.
- **In the case work: answer keep.** This is the course's deliberate exception. There the artifact trail is what you deliver, and your facilitator reads the gates from the files in your repo. A kept `plan.json` gets a `shipped` marker, so `now-what` reads it as finished.

### Steps

1. **Look before you ship.** `git status` and `git log --oneline`. The plan bundle (`plan.json` and the FIS) is tracked, because `exec-plan` committed it with the story.
2. **Run `ship`.** In a fresh session:
   ```text
   /andthen:ship <feature-dir>/plan.json
   ```
   What it does, in order:
   - **Checks for open work** (a story not done, an open CRITICAL or HIGH finding, a load-bearing check the plan-level review found failing). Only if it finds some does it name it and ask once whether to ship anyway; open MEDIUM or LOW findings raise no question.
   - **Lands what the FIS learned.** It reads each FIS's `## Implementation Observations` and writes the real traps as `docs/LEARNINGS.md` bullets. The rest it *recommends* (a `Decisions` line, a `decide` run); it does not write them for you.
   - **Writes the pull request** for a reviewer deciding whether to merge: the intent, the outcomes, the proof of each (from `verified.summary`), the review's verdict, and whether the change is a **one-way or two-way door** and what breaks if it is wrong. It also names where a reviewer should read closely and what stays open, puts what the runs decided without asking into a visible `## Decided without asking` table (the choice, where it is recorded, what would change it), and ends on a fixed `## Ship summary` section.
   - **Commits** the Learnings, and anything still uncommitted (F6's `review --fix` already committed its fixes).
   - **Asks once before anything leaves the machine**: base branch, the commits leaving, the title and the body. For a ready plan the same question asks whether to **delete `plan.json` and the FIS** (they govern one branch and never merge), recommending deletion. Because the change touches visible UI, it also offers screenshots of the pushed commit; with no Visual Validation document in this project it does not recommend them, and the lab does not need them. A clone with no remote at all gets no push question, no base branch and no screenshot offer, only the question about the bundle.
3. **Read the PR text before you say yes.** Does it put what the merge decision needs first? Could a reviewer who never saw your chat tell what the change is for, and how it was proved? The proof comes from `verified.summary`, written before F6's fixes, so its test count can be lower than your last run. The PR text may say that the count is older; if it does not, tell the session to add a line, and answer only once it shows the changed body again. Then answer:
   - **Your own repo as the target:** accept the recommended delete and say yes.
   - **A clone of the course repo** (your remote is the course repo, which you cannot push to): say no. The skill prints the title, the body and the commands to run later, and deletes nothing.
   - **No remote at all:** answer **keep**. A delete goes ahead at once here, and nothing was pushed.

   If you did not push, copy the title and body into `.agent_temp/f7-pr.md` now: the PR text exists only in this session. (`ship --auto` asks nothing: it pushes and opens the pull request, so do not use it here.)
4. **Check the aftermath.** `git log` shows the Learnings commit. `docs/LEARNINGS.md` exists (`exec-plan` in F5 or `ship` here creates it on first use) and holds what passed its test for a durable trap, often only one bullet. The skill that creates it also adds its line to the document Index in `CLAUDE.md`, so if `ship` created it, the rules file changes here too, and the Learnings commit can carry both. The output says why it left out the other observations. If you said yes: the bundle's deletion is committed before the push, `git ls-files <feature-dir>` shows only `prd.md` (a `ls` would also show the review report, which is gitignored), and `prd.md` gains a `> **Shipped**: ...` header line. If you answered keep, the bundle stays and `plan.json` carries a `shipped` marker. If you said no, the bundle is still there and nothing is stamped.
5. **Merge the pull request.** Only if you said yes and the pull request is open in your own repo; otherwise skip this step. GitHub does not let you approve your own pull request, and your own repo needs no approval, so merging is the decision. Merge on github.com or with `gh` from here: both give the same result. The web page is the recommendation: you see exactly what gets merged, you pick the merge method with one click, and it is how most teams work. Choose **Squash and merge**, confirm, and click **Delete branch**. The branch becomes one commit on `main`, and `plan.json` and the FIS, added and deleted on the branch, never reach `main`'s history. From here, the same with the URL `ship` printed:
   ```bash
   gh pr merge <PR URL> --squash --delete-branch
   ```
   After a merge on github.com, update your clone, because you are still on the feature branch:
   ```bash
   git switch main
   git pull
   git branch -D feat/shared-lists
   ```
   The last one needs `-D`, because git does not see the squash commit as the same changes. Merged with `gh … --delete-branch`? It has already switched you to `main` and deleted the local branch, so run only `git pull`.
6. **Hand off.** A session that has to end mid-work, or the end of a day, is a boundary your context does not survive. Run:
   ```text
   /andthen:handoff "next: frame my case repo – init, describe, test command"
   ```
   It sorts what the session knows by durability. Defensive knowledge goes to `docs/LEARNINGS.md`. A structural decision with real trade-offs is *recommended* to `decide`, never written as an ADR. Everything transient goes into `.agent_temp/handoff/handoff-<UTC-ts>.md`: next focus, where we are, open questions, what was tried, the recommended next skill, and an Index of artifacts by path. Secrets are redacted, but the file is not private.
7. **The handoff test.** This is the check that your artifacts, not your chat, carry the work. Run `/clear` (or open a new session), and paste the resume line the skill printed:
   ```text
   Resume from .agent_temp/handoff/handoff-<UTC-ts>.md
   ```
   Then ask: *"What is the state of the shared-lists work and what is the next step?"* The fresh session should answer correctly from the handoff and the files it points to, without you retyping any context. If it can't, the handoff is missing something: fix the handoff, not the prompt. Each question the fresh session had to ask you is a friction row, except one you should expect: where your case repo is, which the handoff cannot know.
8. **Read your friction log back.** A log nobody reads is noise, so the loop closes here:
   ```bash
   gh issue list --label friction
   ```
   Pick the two rows that cost you most. For each, decide where the fix belongs, in this order: a test or check the agent runs, the spec, a skill or hook, a document the rules file points to, and last a line in the rules file. Write it as a comment, concretely enough that someone could do it:
   ```bash
   gh issue comment <number> --body "Route: a line in todo-app/CLAUDE.md – run uv run pytest before reporting done."
   ```
   Close a row only when its fix exists. Your facilitator takes two rows from the room and routes them aloud. In the case work your team does this at every presentation.

### Output

A merged pull request (or, if you did not push, its title, body and commands saved), new `docs/LEARNINGS.md` bullets, the plan bundle deleted (if you pushed) or marked `shipped` (if you kept it), a handoff a fresh session resumed from, and a friction log with two rows routed.

### Verify

- [ ] The PR body states intent, outcomes, proof per outcome, and door type with blast radius, before any per-story detail.
- [ ] If you said yes: `plan.json` and the FIS are gone from the branch; `prd.md` remains and carries a `> **Shipped**:` line. You know why: specs govern one branch and never merge, so the PR body and the PRD carry the intent afterwards. If you answered keep, `plan.json` has a top-level `shipped` entry. If you said no, the bundle is intact.
- [ ] Each new Learnings bullet traces to an Implementation Observation you can find in the FIS in git history.
- [ ] If you pushed: the pull request is squash-merged, and your clone is on an up-to-date `main` with the feature branch deleted.
- [ ] The handoff names artifacts **by path**; it does not paste them.
- [ ] The fresh session passed the handoff test.
- [ ] You can say, for `plan.json`, the FIS, `prd.md` and the review report, where each is now and why.
- [ ] Two friction rows carry a `Route:` comment that names a concrete change.

### Sizing check

*Did the change need `ship`'s full close-out?* For a plan: yes. For a one-sentence fix: `implement-fix`, which commits the verified change, then `ship`, which just opens the PR with no bundle to land. When the plan is not ready, `ship` asks whether to keep the bundle and recommends keeping it while it opens the PR without the close-out, which is the per-story PR case. `handoff` is for a session that must end mid-work or has grown heavy; a short task that finishes in one sitting needs none.

### Where an issue tracker fits

You ran the loop without a tracker, and that works. When your team has one, it connects at three points, none of them part of this lab:

- **In.** A tracker item can be the starting point: give `clarify` or `plan` the issue URL instead of a sentence.
- **Out.** `tracker publish` projects a PRD and its plan into a parent issue and one child issue per story, so people outside your session can follow the work ([X4](x4-show-plan.md)).
- **Backlog.** `tracker triage` labels incoming items and routes each one toward implementation or a human decision ([X8](x8-ship-backlog.md)).

The files stay the source of truth, and the tracker is a view of them. Your friction log already lives there, as issues.

### Going deeper

Check the outcome, not the code. In a fresh session on `main` after the merge:

```text
/andthen:review --mode outcome <feature-dir>/prd.md
```

The outcome lens reads what was built against the problem the PRD set out to solve. F6's review usually runs this lens too. Does this run report anything that one did not? If it does, ask what changed between the two runs.

---

## What's next

You have run the whole loop once, and it ends at a merged pull request. The case work is the same loop on a case you are handed or one of your own, with your sizing choices written down and a gate at each artifact. You repeat F1 on the case repo as the first part of C1. See [`labs/README.md`](README.md).
