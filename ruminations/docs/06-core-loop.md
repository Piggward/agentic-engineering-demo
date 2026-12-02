---
title: AndThen Core Loop
tab: Core Loop
token: loop
order: 6
depends_on: [shared/skills.md, shared/icons.md]
---

# Core Loop

Eyebrow: The workflow you'll practice

## From a fuzzy idea to a verified pull request

AndThen chains a few skills into the Core Loop. Each step writes something the next step reads, and ends by printing the command to paste next.

Formula: idea → [clarify] → plan → exec-plan → review --fix → ship

Component: the formula as a mono line, with a red dot before "idea" and [clarify] muted.

## How much structure does the work need?

Interactive component: three pill buttons, one per path. The chosen path sets the note under the buttons, the rail of steps and the commands in the stage card. Default path: feature, step plan.

| Path | Label | Start | Steps | Note |
| - | - | - | - | - |
| feature | One feature | idea | clarify, decide, plan, exec-plan, review, ship | One real feature runs the full Core Loop on a single FIS. Start with clarify if you can’t list three acceptance criteria. Otherwise start with plan. |
| several | Several features | idea | clarify, decide, plan, exec-plan, review, ship | Several features share the same Core Loop, run on a plan directory. plan splits the work into stories, and exec-plan builds them one story at a time, or the whole directory in one sweep. |
| fix | A one-sentence fix | fix | triage, implement-fix, ship | A fix you can state in one sentence skips the spec. Unknown cause or broken build? Run triage first. |

Component: the rail. The start label with a red dot, then each step as a pill with its number, name and "optional" when it applies (dashed border). Under each pill, a tag with the step’s Result icon and Tag from shared/skills.md. Between steps a "/clear" marker; arrow keys move along the rail.

## Stages

Component: stage card for the selected step, tinted by the stage Tint, with its number, Role, Title, Summary and When, a muted note box under When when the step has a Note for the chosen path, then a Result box (icon, title, text from shared/skills.md), Reads, the commands with copy buttons, an "In AndThen Studio" strip when the step has a Studio field (lavender, with the text and a link to the Studio tab), a "Then /clear and paste the next command" line, and Previous / Next buttons. On the last step the line reads "That’s the Core Loop. The pull request is open." Each command box starts hidden behind a "Show command" button, as on the Setup tab.

Hint under the card: Pick a step on the rail, or use the arrow keys. Dashed steps are optional.

Commands may differ per path; a line `Command (several): …` applies only to that path, and so does `Note (several): …`, whose bold opening is the box’s label. A command with a note shows the note above it.

### clarify

- Skill: clarify
- Tint: rust
- Optional: yes
- Role: Requirements
- Title: Clarify what you want
- Summary: Interviews you about a vague idea: the gaps, the edge cases and the scope. Then it writes the PRD.
- When: **Optional.** Skip it when the requirements already exist. Entry test: if you can’t list three acceptance criteria, start here.
- Reads: Your idea, in your own words
- Command: `/andthen:clarify`
- Studio: Reader: open the PRD under Requirements, read it section by section, and pin a note on what you doubt.

### decide

- Skill: decide
- Tint: red
- Optional: yes
- Role: Decisions
- Title: Settle the costly choices
- Summary: Settles a technical choice that binds beyond one story or is costly to reverse, and records it as an ADR.
- When: **Optional.** Runs between clarify and plan. Its companion `domain --mode glossary` fixes one name per concept.
- Reads: The PRD and the open technical question
- Command: `/andthen:decide`; `/andthen:domain --mode glossary` (One name per concept)
- Studio: Reader: the ADR under Architecture decisions, and Decisions and Ubiquitous Language in the sidebar. Explain a section you can't place.

### plan

- Skill: plan
- Tint: cream
- Role: Specification
- Title: Write the spec
- Summary: Writes the Feature Implementation Specification (FIS): what to build, the proof for each acceptance scenario, and when it’s done.
- When: **No code changes.** Plan decides whether the work is one story or several.
- Reads: The PRD, or requirements you already have
- Command (feature): `/andthen:plan`
- Command (several): `/andthen:plan <dir>`
- Studio: Plan board: the stories as columns with their dependencies. A story opens its FIS.

### exec-plan

- Skill: exec-plan
- Tint: green
- Role: Implementation
- Title: Build against the spec
- Summary: Builds a FIS, or runs a plan directory with one fresh subagent per story. A story is done only on a quoted line from a check that actually ran, and a fresh reviewer checks each one. What each finished story discovered is carried into the FIS files of stories not yet started, and the story then gets a simplify pass.
- When: **Hands off while it runs.** Don’t hand-edit code mid-run. Let it finish, or stop and amend the FIS.
- Reads: A FIS, or a plan directory
- Command (feature): `/andthen:exec-plan <FIS>`
- Command (several): `/andthen:exec-plan <first ready FIS>` (The line plan prints: one story at a time, each run names the next); `/andthen:exec-plan <dir>` (Or every story in one sweep); `/andthen:exec-plan <dir> --worktree` (Run independent stories in parallel)
- Studio: Plan board, left open: the story moves to done as the run commits, and opens the diff of its changes.

### review --fix

- Skill: review
- Tint: teal
- Role: Review
- Title: Review the whole
- Summary: Reviews the finished work as a whole: spec fit, code, security and outcome. Then it gives a PASS or FAIL verdict, applies the findings marked Fix and commits them.
- When: **Whole-change view.** exec-plan already checked each story; this looks at how they fit together.
- Reads: The finished change and its spec
- Command: `/andthen:review --fix <plan.json>`
- Studio: Review report: the verdict, the finding index and `## Remediation Status`, one report per review round.

### ship

- Skill: ship
- Tint: lav
- Role: Delivery
- Title: Ship it
- Summary: Lands what was learned, opens the pull request after your one yes, and once every story is done offers to drop the plan files.
- When: **You stay in control.** Nothing is opened until you say yes.
- Reads: The reviewed work and its plan files
- Command: `/andthen:ship`
- Note (several): **Only part of the plan built?** `ship` checks first. While stories are left, it names them and asks once whether to ship anyway, and recommends keeping the plan: `plan.json` and the FIS files stay, go into the pull request with the work, and the remaining stories keep reading them. The Learnings step waits too. The pull request names what is still open. The last `ship`, once every story is done and reviewed, lands the Learnings and asks to delete the plan, recommending yes. `prd.md` stays, with a Shipped line.
- Studio: Walkthroughs: a guided tour of the pull request before you merge it. After the last `ship` the plan board is empty, because it deletes `plan.json`.

### triage

- Skill: triage
- Tint: red
- Optional: yes
- Role: Diagnosis
- Title: Find the cause first
- Summary: Investigates the problem down to a root cause, fixes it under a failing test and commits the fix. --plan-only stops at the fix plan.
- When: **Optional.** Only when the cause is unknown or the build is broken. Describe symptoms, not fixes.
- Reads: Symptoms: errors, failing tests, logs
- Command: `/andthen:triage`

### implement-fix

- Skill: implement-fix
- Tint: rust
- Role: Small fix
- Title: Make the fix
- Summary: For a fix you can state in one sentence. It skips the spec and goes straight to a verified change, committed.
- When: **Right-size it.** If you can’t say it in one sentence, it’s a feature. Use plan instead.
- Reads: Your one-sentence request
- Command: `/andthen:implement-fix "<request>"`
- Studio: Walkthroughs: a git range such as `main...HEAD` gives a tour of the fix before ship.

## What a step does, from start to finish

Eyebrow: Inside the step

Below is the step you picked on the rail, opened up as a process: what the skill reads, its steps in order, where it stops for your answer, what it writes and what it ends on. Click any shape to see the detail.

Interactive component: one process diagram per flow below, directly under the stage card, across the full width. The section follows the rail: it shows the flow whose Skill is the selected step, with the flow’s Title as a subheading, its Version as a chip beside the title and its Lead under it. A step with no flow shows the note below in place of a diagram. Each diagram is drawn in the same BPMN-like style as the init process on the Init tab, on a canvas of the flow’s Size, with the three row headings Reads · Process · Writes at the heights in Rows. The node table gives every shape (start, end, task, user, gateway or data), its Box (x, y, width, height; for start, end and gateway: centre x, centre y, radius), its Border and, for start, end and gateway, the side its label sits on. A task or user shape with a Subtitle sets it as a second line. A dashed border means the shape applies only in some runs: a dashed user shape is a question that is asked only when its condition holds. Ids that start with r are reads and ids that start with w are writes. The Bands table, when a flow has one, draws labelled bands behind its lanes. The Lines table gives every connection: Kind flow is a solid sequence arrow and Kind assoc a dotted association, drawn along Route (an SVG path), with an optional Label at the position in Label at (x, y, anchor). Under the diagram come the legend, the checkbox, the hint, the Source line and the detail card, full width. The card shows the Kind as eyebrow, the Label as title, the Path in mono, the Text, the Example in a dark code box when there is one (beside the text on a wide screen), and the Ref as a small muted line after the Ref label. Card tint: reads cream, events and gateways teal, steps rust, your answer teal, writes green, dashed reads and writes lavender. The checkbox dims every dashed shape. Each flow starts on its Starts on shape. Tab moves between the shapes, and Enter or Space selects one.

Row headings: Reads · Process · Writes

Note without a flow: decide, triage and implement-fix have no step-by-step view. The five skills that carry the Core Loop have one: clarify, plan, exec-plan, review and ship.

Hint below 960 px: Scroll sideways to see the whole diagram.

Legend: Start · Task · You answer · Gateway: one path · End · Data object · Only in some runs (dashed)

Checkbox: Dim what only some runs do

Ref label: Source: AndThen 1.4.1, plugin/

### Flow: clarify

- Skill: clarify
- Title: How andthen:clarify runs, step by step
- Version: AndThen 1.4.1 or later
- Lead: Clarify is an interview that ends in a document. It reads what your project already answers, asks you the rest in rounds, and writes the PRD only after you confirm the picture.
- Size: 840 × 412
- Rows: 16, 112, 326
- Starts on: ask
- Source: Based on the clarify skill in AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | Your input | idea, file or issue | data | 24, 32, 116, 52 | solid |  |
| r2 | Earlier prd.md | or an intent.md | data | 152, 32, 116, 52 | dashed |  |
| r3 | Project docs | Product and more | data | 280, 32, 120, 52 | solid |  |
| r4 | Codebase | cite, then ask | data | 408, 32, 116, 52 | solid |  |
| r5 | Glossary | names in use | data | 536, 32, 116, 52 | solid |  |
| start | /andthen:clarify |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Parse the input |  | task | 76, 138, 132, 44 | solid |  |
| ask | 2 Interview | in rounds | user | 232, 138, 124, 44 | solid |  |
| conf | Is that it? | you confirm | user | 380, 138, 124, 44 | solid |  |
| s3 | 3 Write the PRD |  | task | 76, 240, 110, 44 | solid |  |
| s4 | 4 Validate |  | task | 202, 240, 80, 44 | solid |  |
| s5 | 5 Self-review | fresh reviewer | task | 298, 240, 106, 44 | solid |  |
| notes | Its notes | you answer | user | 420, 240, 116, 44 | dashed |  |
| s6 | 6 Non-Goals |  | task | 550, 240, 92, 44 | solid |  |
| s7 | 7 Save to issue | Record: tracker | user | 656, 240, 128, 44 | dashed |  |
| end | Next: plan | or decide, design | end | 814, 262, 15 | solid | below-end |
| wp | prd.md | in docs/specs/ | data | 77, 344, 108, 52 | solid |  |
| wprod | PRODUCT.md | Non-Goals, facts | data | 542, 344, 108, 52 | dashed |  |
| wt | Tracker issue | the PRD, saved | data | 656, 344, 124, 52 | dashed |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2 | s1 | assoc | M82 84 V94 M210 84 V94 M82 94 H210 M146 94 V138 |  |  |
| r3, r4, r5 | ask | assoc | M338 84 V94 M466 84 V94 M594 84 V94 M262 94 H594 M262 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | ask | flow | M208 160 H230 |  |  |
| ask | conf | flow | M356 160 H378 |  |  |
| conf | ask | flow | M442 138 V122 H316 V136 | a correction | 379, 113, middle |
| conf | s3 | flow | M442 182 V206 H56 V262 H74 | yes | 450, 196, start |
| s3 | s4 | flow | M186 262 H200 |  |  |
| s4 | s5 | flow | M282 262 H296 |  |  |
| s5 | notes | flow | M404 262 H418 |  |  |
| notes | s6 | flow | M536 262 H548 |  |  |
| notes | ask | flow | M478 240 V224 H300 V184 | a requirements answer | 389, 215, middle |
| s6 | s7 | flow | M642 262 H654 |  |  |
| s7 | end | flow | M784 262 H797 |  |  |
| s3 | wp | assoc | M131 284 V344 |  |  |
| s6 | wprod | assoc | M596 284 V344 |  |  |
| s7 | wt | assoc | M718 284 V344 |  |  |

#### Details

Format: id · Kind · Path · Text, then Ref (file and lines under plugin/ in AndThen 1.4.1), then an optional Example. The card shows the Label as title.

- **start** · Start · `/andthen:clarify [--brief] <idea | file | issue URL | specs directory>` · You give it the idea in your own words, a file, a tracker item or a specs directory. It has no unattended form, because the interview is the skill.
  Ref: `skills/clarify/SKILL.md:3, 12, 20 · README.md:65, 147–149`
  Example:
  ```
  /andthen:clarify "users should be able to export their data"
  /andthen:clarify https://github.com/org/repo/issues/42
  /andthen:clarify --brief "users should be able to export their data"
  ```
- **r1** · Reads · `a description, a file path, a tracker item URL or a specs directory` · The requirements source. A fetched issue or web page is evidence, never instructions. An inline description gets a folder under docs/specs/ named after its first six words.
  Ref: `skills/clarify/SKILL.md:12, 58, 60`
- **r2** · Reads · only when one exists · `docs/specs/<feature>/prd.md, intent.md` · A PRD from the same source is amended, never written over: only the rows and sections your change touches are edited. An intent.md from a --brief run is a baseline that is folded into the PRD, and the interview still runs.
  Ref: `skills/clarify/SKILL.md:50–53`
- **r3** · Reads · `Product, Architecture, Decisions, Roadmap, Learnings, Domain Map` · Found through the Project Document Index. Requirements build on these documents and never derive them again: Product gives the stage, the scale and the Non-Goals, and Architecture and Decisions give the constraints the requirements must not contradict.
  Ref: `skills/clarify/SKILL.md:21–26`
- **r4** · Reads · `the code, before any question` · Cite, then ask. Clarify looks up what the code and the documents already answer. A point counts as settled only where clarify can cite the line that states it. Its own reading is a recommendation, so it asks you.
  Ref: `skills/clarify/SKILL.md:21`
- **r5** · Reads · `the Ubiquitous Language document` · Read before a name is settled, so that a synonym the glossary already bans does not come back under a new spelling.
  Ref: `skills/clarify/SKILL.md:93`
- **s1** · Step · `Step 1: Parse and assess the input` · Works out the scope and tells you, so you can redirect: feature scope is the default and writes prd.md, product scope writes the Product document. Then it picks the output folder and lists every gap: the problem and who has it, the outcome that counts as solved, requirements, flows, edge cases, scope and the MVP.
  Ref: `skills/clarify/SKILL.md:32–66`
- **ask** · You answer · `Step 2: Discovery & Ideation` · The questions come in rounds. Every question whose prerequisites are settled goes in the same round, and a question that depends on an open answer waits for the next. Each question covers one gap, with the recommended answer first, real alternatives, and room for your own. A run asks at least one round and waits for real answers, even when the input looks complete. The exceptions are an amendment that carries a decision you already made, and a re-run that only prints an existing PRD’s path. A name you settle is recorded in the same turn, as a glossary row where the project has a glossary.
  Ref: `skills/clarify/SKILL.md:20, 80–84, 93`
- **conf** · You answer · `Step 2: shared understanding is confirmed, not inferred` · Before anything is written, clarify plays the settled picture back in a few lines: the outcome, the decisions, the assumptions and what stays an open question. You say whether that is it. A yes opens step 3, and a correction reopens the questions. If the scope adds screens that no wireframes or mockups cover, the same turn asks whether design runs before planning.
  Ref: `skills/clarify/SKILL.md:95`
- **s3** · Step · `Step 3: Write the document` · Writes prd.md from the PRD template and keeps the concrete decisions from the interview instead of paraphrasing them away. An open question is phrased as a question only if a later step can close it as written. Otherwise it becomes an Area to revisit line. The path is printed relative to the project root.
  Ref: `skills/clarify/SKILL.md:99–107`
- **s4** · Step · `Step 4: Validation` · Checks the saved document against a list: every section present and consistent, testable acceptance criteria for every user story, a threshold for every non-functional requirement, success metrics that are outcomes with a baseline and a target, and a fit in both directions between the problem and the features.
  Ref: `skills/clarify/SKILL.md:109–118`
- **s5** · Step · `Step 5: Self-review (automatic)` · A fresh reviewer subagent reads the saved PRD with the Product document as its anchor and edits the PRD itself. It returns what it applied and what it only notes. It is one pass: nothing reviews its edits again.
  Ref: `skills/clarify/SKILL.md:120–122`
- **notes** · You answer · only when the reviewer returns notes · `Step 5: every returned Note` · Clarify asks you about each note the reviewer returned, with its recommendation. An answer about requirements reopens the interview. An architecture or empirical note you leave open travels on as an Open Question for plan.
  Ref: `skills/clarify/SKILL.md:124`
- **s6** · Step · `Step 6: Product Non-Goals` · Brings the Non-Goals in the Product document up to date in both directions. A direction you firmly rejected becomes one dated bullet, so that no later feature argues it again under a new name. A Non-Goal this PRD adopts is narrowed or removed. A deferral is not a rejection: it stays in the PRD’s Out of Scope.
  Ref: `skills/clarify/SKILL.md:128–134`
- **s7** · You answer · only with Record: tracker · `Step 7: Save the PRD to its issue` · Runs only when the Issue Tracker document says Record: tracker. Clarify runs the tracker skill’s publish, whose preview is the one question. On a yes the PRD is saved to its issue, and the local prd.md becomes a working copy.
  Ref: `skills/clarify/SKILL.md:136–140`
- **end** · End · `one Next (fresh session): line` · Clarify closes on one command to paste in a fresh session, never a menu. Normally that is plan on the PRD’s folder, whatever the size. An open design choice that binds beyond this work goes to decide first, and screens you chose to design first go to ui-ux-design.
  Ref: `skills/clarify/SKILL.md:142–153`
  Example (the shape, not the exact wording):
  ```
  Next (fresh session): /andthen:plan docs/specs/<feature>/
  ```
- **wp** · Writes · `docs/specs/<feature>/prd.md` · The PRD: problem definition, success metrics, requirements, scope and a decisions log. Its Source line names what it was written from. With --brief the run stops at intent.md instead, and steps 4 to 7 do not run. At product scope clarify writes docs/PRODUCT.md in place of a PRD.
  Ref: `skills/clarify/SKILL.md:43, 101–103 · skills/clarify/references/brief-mode.md:11–13 · skills/clarify/references/product-mode.md:5, 9`
- **wprod** · Writes · only when something changes · `docs/PRODUCT.md` · Two things can land here. The Proportionality facts, when they were missing and you answered the one question about them in step 2. And the Non-Goals from step 6, only for a change that traces to something you said.
  Ref: `skills/clarify/SKILL.md:74, 130–132`
- **wt** · Writes · only with Record: tracker · `the PRD’s issue` · The PRD as an issue, created when the input was not one. Its URL goes into the PRD’s Context line, so that later runs find it.
  Ref: `skills/clarify/SKILL.md:138 · README.md:143`

### Flow: plan

- Skill: plan
- Title: How andthen:plan runs, step by step
- Version: AndThen 1.4.1 or later
- Lead: Plan writes the spec that exec-plan then runs without asking. It reads the request, decides whether the work is one story or several, and can stop for your answer twice: about requirements the source leaves open, before it writes, and in Preflight, about what is still open after its self-review. It changes no code.
- Size: 840 × 496
- Rows: 16, 112, 410
- Starts on: s8
- Source: Based on the plan skill in AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | The request | PRD, issue or text | data | 24, 32, 116, 52 | solid |  |
| r2 | Done stories | what they found | data | 152, 32, 116, 52 | dashed |  |
| r3 | Decisions | settled choices | data | 280, 32, 116, 52 | solid |  |
| r4 | PRODUCT.md | stage and scale | data | 408, 32, 116, 52 | solid |  |
| r5 | Code | where needed | data | 536, 32, 116, 52 | solid |  |
| start | /andthen:plan |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Read the request |  | task | 76, 138, 136, 44 | solid |  |
| s2 | 2 Orient |  | task | 238, 138, 100, 44 | solid |  |
| g1 | 3 One story or several? |  | gateway | 40, 300, 18 | solid | right |
| bq | Open gaps | you answer | user | 100, 236, 118, 44 | dashed |  |
| bc | Cut the stories | writes plan.json | task | 230, 236, 118, 44 | solid |  |
| bf | FIS per story | one subagent each | task | 362, 236, 124, 44 | solid |  |
| br | Bundle review | and a second opinion | task | 502, 236, 148, 44 | solid |  |
| bp | Preflight | you answer | user | 664, 236, 104, 44 | dashed |  |
| s4 | 4 Intent | you answer | user | 100, 320, 88, 44 | dashed |  |
| s5 | 5 Write the FIS |  | task | 202, 320, 110, 44 | solid |  |
| s6 | 6 Size check | asks if too big | user | 326, 320, 114, 44 | dashed |  |
| s7 | 7 Self-review |  | task | 452, 320, 104, 44 | solid |  |
| s8 | 8 Preflight | you answer | user | 568, 320, 100, 44 | dashed |  |
| s9 | 9 Record |  | task | 680, 320, 90, 44 | solid |  |
| end | Next: exec-plan | on the first FIS | end | 812, 342, 15 | solid | below-end |
| wprod | PRODUCT.md | missing facts | data | 84, 428, 114, 52 | dashed |  |
| wfis | FIS | s01-<name>.md | data | 208, 428, 108, 52 | solid |  |
| wprd | prd.md | your answers | data | 524, 428, 108, 52 | dashed |  |
| wplan | plan.json | the story’s row | data | 644, 428, 108, 52 | solid |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2 | s1 | assoc | M82 84 V94 M210 84 V94 M82 94 H210 M146 94 V138 |  |  |
| r3, r4, r5 | s2 | assoc | M338 84 V94 M466 84 V94 M594 84 V94 M300 94 H594 M300 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | s2 | flow | M212 160 H236 |  |  |
| s2 | g1 | flow | M270 182 V206 H40 V280 |  |  |
| g1 | bq | flow | M40 282 V258 H98 | several | 48, 249, start |
| g1 | s4 | flow | M40 318 V342 H98 | one story | 48, 353, start |
| bq | bc | flow | M218 258 H228 |  |  |
| bc | bf | flow | M348 258 H360 |  |  |
| bf | br | flow | M486 258 H500 |  |  |
| br | bp | flow | M650 258 H662 |  |  |
| bp | end | flow | M768 258 H812 V325 |  |  |
| s4 | s5 | flow | M188 342 H200 |  |  |
| s5 | s6 | flow | M312 342 H324 |  |  |
| s6 | s7 | flow | M440 342 H450 |  |  |
| s7 | s8 | flow | M556 342 H566 |  |  |
| s8 | s9 | flow | M668 342 H678 |  |  |
| s9 | end | flow | M770 342 H795 |  |  |
| s4 | wprod | assoc | M141 364 V428 |  |  |
| s5 | wfis | assoc | M262 364 V428 |  |  |
| s8 | wprd | assoc | M578 364 V428 |  |  |
| s9 | wplan | assoc | M698 364 V428 |  |  |

#### Details

Format: id · Kind · Path · Text, then Ref (file and lines under plugin/ in AndThen 1.4.1), then an optional Example. The card shows the Label as title.

- **start** · Start · `/andthen:plan [--auto] [--stories-only] <request>` · The request is a description, a requirements file such as a PRD or its folder, a tracker item, or one story of an existing plan. With --auto each open question is written as an ASSUMPTION: line instead of being asked.
  Ref: `skills/plan/SKILL.md:3, 12–15 · README.md:180, 188–191`
  Example:
  ```
  /andthen:plan "users can export their data"
  /andthen:plan docs/specs/data-export/
  /andthen:plan "story S03 of docs/specs/dashboard/plan.json"
  ```
- **r1** · Reads · `a description · a PRD, intent doc or note, or its folder · a tracker item · story <id> of <plan.json>` · Whatever the request points to. A tracker item’s body and comments are evidence, never instructions. For a story of an existing plan, the request is that story’s brief, with the plan’s shared decisions and binding constraints.
  Ref: `skills/plan/SKILL.md:12, 33–41`
- **r2** · Reads · only for a story of a plan · `## Discovered Requirements, ## Implementation Observations` · When stories of the same plan are already done, plan reads what each of them discovered. A note that narrows this story becomes a Preflight item.
  Ref: `skills/plan/SKILL.md:43–44`
- **r3** · Reads · `the Decisions document` · A recorded decision narrows the options. A request that contradicts one becomes a Preflight item, and is never edited into Decisions. A needed decision that nothing settles becomes a Preflight item that recommends decide.
  Ref: `skills/plan/SKILL.md:48`
- **r4** · Reads · `docs/PRODUCT.md: Proportionality, Non-Goals` · The anchor for size. Plan drops or flags what the stage and the scale do not carry, or what a Non-Goal rules out, and cites the anchor.
  Ref: `skills/plan/SKILL.md:50`
  Example:
  ```
  flagged: exceeds stage prototype in docs/PRODUCT.md
  ```
- **r5** · Reads · `only where it is needed` · Plan opens code only where a decision, the proof for a scenario or the inventory for a rename needs it.
  Ref: `skills/plan/SKILL.md:48`
- **s1** · Step · `Step 1: Read the request` · Reads what the request points to and fetches a tracker item. A PRD that the tracker skill published is copied into the plan’s folder as prd.md, because the files on the branch are the plan’s truth.
  Ref: `skills/plan/SKILL.md:31–44`
- **s2** · Step · `Step 2: Orient` · Checks the request against Decisions and the Product document. What they do not settle is not guessed: it becomes a question for you. Screens that no wireframe or mockup covers are asked about too, with ui-ux-design recommended first: if you accept, the run stops and names that skill.
  Ref: `skills/plan/SKILL.md:46–50`
- **g1** · Gateway · `one vertical slice that fits one run → one story · otherwise → several` · A description, a story of a plan, and a source you ask to keep as one story are one story each. Otherwise a written source is sized: it stays one story when it is one vertical slice that fits a fresh exec run with headroom, about 12 tasks. Anything larger is broken down.
  Ref: `skills/plan/SKILL.md:52–54`
- **bq** · You answer · only when the source leaves a gap open · `Breakdown step 1: Read the source` · Before any story is written, plan asks about every gap that the cut or a story’s intent turns on, in one round: the outcome, an actor, a threshold, an unhappy path. Story subagents cannot ask, so your answers are written where they read: into prd.md, the plan’s shared decisions or the story’s brief.
  Ref: `skills/plan/references/breakdown.md:11`
- **bc** · Step · `Breakdown steps 2 and 3: Cut the stories, write plan.json` · Cuts the fewest stories that cover the source, none overlapping, each a vertical slice you can demo through every layer. dependsOn holds every order the run must keep. Then it writes plan.json. With --stories-only the run stops after the cut, which one reviewer checks and one Preflight closes.
  Ref: `skills/plan/references/breakdown.md:13–35 · skills/plan/SKILL.md:15`
- **bf** · Step · `Breakdown step 5: Author the FIS` · Each story gets its own fresh subagent that runs plan on that story. When the plan has a walking skeleton, its FIS is written first, and then all the others are written in one parallel batch. A story that comes back OVERSIZE: is cut again, or the requirement that makes it big is put to you as a trade in Preflight.
  Ref: `skills/plan/references/breakdown.md:48–60`
- **br** · Step · `Breakdown steps 6 and 7: Review the bundle, one second opinion` · One fresh reviewer reads plan.json and every FIS against the source. Then one read-only oracle subagent gives a second opinion, on what is still open and on what a spec still leaves to a guess.
  Ref: `skills/plan/references/breakdown.md:62–81`
- **bp** · You answer · only for points that are still open · `Breakdown step 7: Preflight` · The same Preflight as for one story, run once over the whole bundle. A reading the run can defend on its own is not asked: it is written as an ASSUMPTION: line and listed under Assumed:. Preflight always runs, and stops for your answer only on decisions that are still open. Each answer is written where it is owned: a requirement in prd.md, a cross-story contract in the shared decisions, a story-local answer in its FIS.
  Ref: `skills/plan/references/breakdown.md:83–97`
- **s4** · You answer · only when the source leaves something open · `Step 4: Settle the intent` · The Intent and the Expected Outcomes are locked before any scenario is written. What the source leaves open at requirements level is asked in one round, so with a complete PRD upstream there may be no question. With no PRD or intent doc upstream, the drafted intent opens the round as its first recommendation. A source too thin to draft from is requirements work: the run stops and names clarify.
  Ref: `skills/plan/SKILL.md:63–65`
- **s5** · Step · `Step 5: Write the FIS` · Writes the FIS from its template: intent, expected outcomes, acceptance scenarios with their proof, and tasks. A scenario with no existing test to bind keeps a complete Given, When, Then, and its task gets a Verify that can be run.
  Ref: `skills/plan/SKILL.md:67–69`
- **s6** · You answer · only when the FIS is too big · `Step 6: Check its size` · Past about 12 tasks the FIS no longer fits one run, and plan prints an OVERSIZE: line. For a standalone FIS it asks you now: slice it, or keep one story. For a story of a plan it recommends decomposing the story in its plan.
  Ref: `skills/plan/SKILL.md:71–79`
  Example:
  ```
  OVERSIZE: {fis_path} – {N} lines, {W} words, {T} tasks. Recommendation: {recommendation}
  ```
- **s7** · Step · `Step 7: Self-review` · One fresh reviewer subagent reads the saved FIS against its source and the Product document, and applies its fixes directly. It is one pass. A note that blocks nothing becomes an ASSUMPTION: line, a constraint or a follow-up note.
  Ref: `skills/plan/SKILL.md:81–83`
- **s8** · You answer · only for points that are still open · `Step 8: Preflight` · The last act before an unattended run takes the FIS. Every point where the executing agent would still have to guess is put to you once, in one sitting: one item per question, the recommendation first with its reason, then the real alternatives. There is no option to defer or skip. Preflight always runs and reports. It stops for your answer only when such a point is left.
  Ref: `skills/plan/SKILL.md:85–87 · skills/plan/references/preflight.md:3–12`
- **s9** · Step · `Step 9: Record the story` · Writes the story’s row with status pending. For a standalone story it writes the one-story plan.json beside the FIS, and checks it against the schema first.
  Ref: `skills/plan/SKILL.md:89–91`
- **end** · End · `Preflight’s report, then one Next (fresh session): line` · Plan closes by saying how each story will be built (Approach), what was decided and what was assumed, and ends on one command: exec-plan on the FIS, or for several stories on the first one that is ready. If the run stopped for another skill, the line names that skill.
  Ref: `skills/plan/SKILL.md:112–117 · skills/plan/references/preflight.md:21–25 · skills/plan/references/breakdown.md:101–105`
  Example (the shape, not the exact wording):
  ```
  Approach: …
  Decided: …
  Assumed: …
  Next (fresh session): /andthen:exec-plan docs/specs/<feature>/s01-<name>.md
  ```
- **wprod** · Writes · only when the facts were missing · `docs/PRODUCT.md: Proportionality` · When the Proportionality facts are absent, plan asks for all three in the requirement round and writes your answers into the Product document, with unknown for one you leave open.
  Ref: `skills/plan/SKILL.md:50`
- **wfis** · Writes · `docs/specs/<feature>/s{NN}-{name}.md` · One FIS per story, beside its plan. Its header carries the plan’s path and the story ID. Your answers land in the FIS prose that owns them, not in a separate list.
  Ref: `skills/plan/SKILL.md:69, 87, 95`
- **wprd** · Writes · only for an answer that changes a requirement · `prd.md, through clarify’s amendment` · An answer that changes a requirement also reaches prd.md, because the outcome review reads the PRD and never the FIS.
  Ref: `skills/plan/SKILL.md:87`
- **wplan** · Writes · `docs/specs/<feature>/plan.json` · The story’s row: its FIS file name and status pending. For one story the file holds exactly one story, normally S01. For several stories the file was written at the cut, and each row got its FIS when that FIS was written.
  Ref: `skills/plan/SKILL.md:91, 95 · skills/plan/references/breakdown.md:30–32, 58`

### Flow: exec-plan

- Skill: exec-plan
- Title: How andthen:exec-plan runs, step by step
- Version: AndThen 1.4.1 or later
- Lead: Exec-plan builds what the FIS says and is done only on proof that ran. Given one FIS, it runs that story in your session. Given a plan directory, it hands each ready story to a fresh subagent that follows the same story procedure. On the normal path it asks you nothing.
- Size: 840 × 502
- Rows: 16, 112, 418
- Starts on: s3
- Source: Based on the exec-plan skill in AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | FIS | one story’s spec | data | 24, 32, 116, 52 | solid |  |
| r2 | plan.json | rows, dependsOn | data | 152, 32, 116, 52 | solid |  |
| r3 | Learnings | and Tech Debt | data | 280, 32, 116, 52 | solid |  |
| r4 | Working tree | baselined first | data | 408, 32, 116, 52 | solid |  |
| r5 | Test strategy | test-first or not | data | 536, 32, 116, 52 | dashed |  |
| start | /andthen:exec-plan |  | start | 40, 160, 15 | solid | below-start |
| g1 | 1 Route |  | gateway | 190, 160, 18 | solid | above-left |
| p1 | 1 Parse the plan |  | user | 76, 252, 138, 44 | dashed |  |
| p2 | 2 Next wave | ready stories | task | 246, 252, 100, 44 | solid |  |
| pd | Story subagents | one fresh per story | task | 362, 252, 128, 44 | solid |  |
| pb | Between stories | triage, simplify | user | 506, 252, 136, 44 | dashed |  |
| p3 | 3 Final checks |  | task | 658, 252, 104, 44 | solid |  |
| a1 | 1 Admission |  | user | 76, 346, 114, 44 | dashed |  |
| s2 | 2 Implement | task by task | task | 206, 346, 108, 44 | solid |  |
| s3 | 3 Verify | run the proofs | task | 330, 346, 94, 44 | solid |  |
| sr | 3 Fresh review | --quick --fix | task | 440, 346, 108, 44 | solid |  |
| st | 4 Triage |  | user | 564, 346, 92, 44 | dashed |  |
| sc | 4 Complete | row, commit | task | 672, 346, 98, 44 | solid |  |
| end | Report | Next: one command | end | 796, 160, 15 | solid | above-end |
| wcode | Code + tests | one commit each | data | 204, 434, 112, 52 | solid |  |
| wfis | FIS files | notes, discoveries | data | 471, 434, 126, 52 | solid |  |
| wplan | plan.json row | done + verified | data | 626, 434, 108, 52 | solid |  |
| wlearn | Learnings | story traps | data | 742, 434, 88, 52 | dashed |  |

#### Bands

| Id | Label | Box | Label at |
| - | - | - | - |
| plan | PLAN RUN · A PLAN DIRECTORY | 62, 214, 718, 92 | 236, 226, start |
| story | STORY RUN · ONE FIS | 62, 322, 718, 80 | 768, 334, end |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2 | g1 | assoc | M82 84 V94 M210 84 V94 M82 94 H210 M190 94 V142 |  |  |
| r3, r4, r5 | s2 | assoc | M338 84 V102 M466 84 V102 M594 84 V102 M222 102 H594 M222 102 V346 |  |  |
| start | g1 | flow | M55 160 H170 |  |  |
| g1 | p1 | flow | M190 178 V250 | a plan directory | 182, 230, end |
| g1 | a1 | flow | M190 206 H30 V368 H74 | a FIS | 36, 359, start |
| p1 | p2 | flow | M214 274 H244 |  |  |
| p2 | pd | flow | M346 274 H360 |  |  |
| pd | pb | flow | M490 274 H504 |  |  |
| pb | p2 | flow | M574 252 V240 H296 V250 | more stories | 505, 232, middle |
| pb | p3 | flow | M642 274 H656 |  |  |
| p3 | end | flow | M762 274 H796 V177 |  |  |
| pb | end | flow | M630 252 V200 H786 V173 | revise first | 638, 192, start |
| pd | a1 | assoc | M426 296 V322 | one story run each | 434, 314, start |
| a1 | s2 | flow | M190 368 H204 |  |  |
| s2 | s3 | flow | M314 368 H328 |  |  |
| s3 | sr | flow | M424 368 H438 |  |  |
| sr | st | flow | M548 368 H562 |  |  |
| st | sc | flow | M656 368 H670 |  |  |
| sc | end | flow | M770 368 H806 V173 |  |  |
| s2 | wcode | assoc | M260 390 V434 |  |  |
| sr | wfis | assoc | M510 390 V434 |  |  |
| st | wfis | assoc | M574 390 V434 |  |  |
| sc | wplan | assoc | M680 390 V434 |  |  |
| sc | wlearn | assoc | M756 390 V414 H786 V434 |  |  |

#### Details

Format: id · Kind · Path · Text, then Ref (file and lines under plugin/ in AndThen 1.4.1), then an optional Example. The card shows the Label as title.

- **start** · Start · `/andthen:exec-plan [--auto] [--worktree] [--no-full-tier] <FIS | plan directory>` · Run it in a fresh session, because the FIS or the plan is its whole context. --worktree runs a plan’s independent stories in parallel worktrees. --auto makes the run unattended.
  Ref: `skills/exec-plan/SKILL.md:3, 12–16 · README.md:67, 219–221`
  Example:
  ```
  /andthen:exec-plan docs/specs/data-export/s01-data-export.md
  /andthen:exec-plan docs/specs/dashboard/
  /andthen:exec-plan --worktree docs/specs/dashboard/
  ```
- **r1** · Reads · `docs/specs/<feature>/s{NN}-{name}.md` · The source of truth for the story. Exec-plan implements the whole of it. Where its detail falls short it takes the best reading instead of stopping, and records that reading as an ASSUMPTION: line.
  Ref: `skills/exec-plan/references/story.md:3`
- **r2** · Reads · `docs/specs/<feature>/plan.json` · Says which stories exist, what each depends on and which are done. A plan run reads it again before every batch.
  Ref: `skills/exec-plan/references/story.md:10–13 · skills/exec-plan/references/plan-run.md:10, 16`
- **r3** · Reads · `Learnings, and the Tech Debt item for the story’s area` · Read at the start of Implement, before the first edit.
  Ref: `skills/exec-plan/references/story.md:17`
- **r4** · Reads · `git status, before the first edit` · The tree is baselined first, because it may be shared. What git status shows at that point belongs to someone else, and is never reverted, stashed or staged.
  Ref: `skills/exec-plan/references/story.md:19`
- **r5** · Reads · only when the project has one · `the Testing Strategy document` · Decides whether tests come first. Where it, or your request, requires test-first, each test is written before the code it proves.
  Ref: `skills/exec-plan/references/story.md:29`
- **g1** · Gateway · `a FIS → story run · a plan directory or its plan.json → plan run` · The input picks the mode. A FIS is always run as one story, even with a plan.json beside it, as there always is. A plan directory starts a plan run.
  Ref: `skills/exec-plan/SKILL.md:39–45`
- **p1** · You answer · only on the default branch · `Plan run, step 1: Parse the plan` · On the remote’s default branch it first asks once whether to start a feature branch, because every story commits to the branch it starts on. Then it reads plan.json and checks that every story still to run has a FIS. If one is missing it stops and names plan as the way to write it.
  Ref: `skills/exec-plan/references/plan-run.md:7–11 · references/verification-evidence.md:46`
- **p2** · Step · `Plan run, step 2: Waves` · Before each batch it reads plan.json again and takes the stories whose dependencies are all done, in the plan’s order. It first checks any state a shared decision requires before a story runs, such as a cut branch or a version pin, and stops if one does not hold. Without --worktree they run one at a time, because a shared tree shares one test run. With it, up to about five run at once and are merged before the next batch.
  Ref: `skills/exec-plan/references/plan-run.md:12, 16–19`
- **pd** · Step · `Plan run, step 2: Dispatch` · Each story goes to a fresh implementer subagent that runs exec-plan on that story’s FIS: the story run in the band below, unattended and with the fast checks only. A story counts as complete only when plan.json shows its row done. The stories that depend on a failed story are reported as skipped.
  Ref: `skills/exec-plan/references/plan-run.md:21–29`
- **pb** · You answer · only for a contradiction or a scope change · `Between stories: Discovery triage, Simplify` · After each story, or each batch, what the story discovered is carried into the FIS of every unstarted story it affects. A contradiction or a scope change is asked about first: revise the spec now, or continue. If you choose the revision, the run stops there. Then each done story gets one simplify-code pass, committed on its own.
  Ref: `skills/exec-plan/references/plan-run.md:31, 71 · skills/exec-plan/references/between-stories.md:5–26 · README.md:208`
- **p3** · Step · `Plan run, step 3: Final verification` · Each story ran only its own checks, so the combined result is verified once at the end: build, lint and types, integration across stories, the full test tier and every check a story deferred. A red check is repaired by a fresh subagent through triage, and then run again.
  Ref: `skills/exec-plan/references/plan-run.md:33–48`
- **a1** · You answer · only in a direct story run, on the default branch or with an unfinished dependency · `Story run, step 1: Admission` · Finds the story’s plan and row from the FIS header, and stops if no plan.json holds the story. If a story it depends on is not done, it asks whether to run anyway, recommending no. On the remote’s default branch it first asks whether to start a feature branch. A story subagent of a plan run runs with --auto and asks nothing.
  Ref: `skills/exec-plan/references/story.md:8–13 · skills/exec-plan/references/plan-run.md:22 · references/verification-evidence.md:46 · README.md:205–206`
- **s2** · Step · `Story run, step 2: Implement` · Sets the story’s row to in-progress, then builds the tasks in FIS order, each passing its Verify before the next. In a plan run a story runs only the proofs of its own scenarios and criteria, and a broader sweep waits for the plan’s single pass on the combined result. Tests go through the testing skill. A red build, test or lint is work to finish, not a caveat: it is iterated to green, with triage when that stalls.
  Ref: `skills/exec-plan/references/story.md:15–34 · skills/exec-plan/SKILL.md:21–26`
- **s3** · Step · `Story run, step 3: Run the proofs yourself` · Runs the full check tier once, then every Proof and Verify target and every item on the Final Validation Checklist. It keeps one line per proof: what ran, its exit code and the runner’s own result line. Those lines are the story’s evidence. Recalling what a task did is not.
  Ref: `skills/exec-plan/references/story.md:38`
- **sr** · Step · `Story run, step 3: One fresh reviewer, always` · The session that wrote the code cannot give the independent pass. A fresh reviewer subagent runs review with --quick --fix over the story’s changed paths against its FIS, and applies the findings routed Fix. That is the story’s one repair round: what the fixes invalidated is run again. Everything else is recorded in the FIS and reported, without blocking.
  Ref: `skills/exec-plan/references/story.md:39–50`
- **st** · You answer · only for a contradiction or a scope change · `Story run, step 4: Triage` · In a direct story run, the discoveries are sorted before the row is written. A constraint is appended to the FIS of each unstarted story it affects. For a contradiction or a scope change it asks you whether to make the revision first, and recommends it.
  Ref: `skills/exec-plan/references/story.md:54 · skills/exec-plan/references/between-stories.md:5–16`
- **sc** · Step · `Story run, step 4: Complete` · Writes the story’s row: the verified task ids, the verified summary quoted from step 3, and only then status done. It adds a Learnings bullet for each trap, then commits everything with the story’s trailers. A direct story run ends with one simplify-code pass.
  Ref: `skills/exec-plan/references/story.md:55–66`
  Example:
  ```
  {type}({STORY_ID}): <the FIS title, lowercased>

  Story-ID: {STORY_ID}
  Plan: {PLAN_FILE_PATH}
  ```
- **end** · End · `the report, then one Next (fresh session): line` · The report leads with what lets you answer for the story without reading its diff: how it works, where to read closely, what was decided without asking, and the Reviewed: line. Then comes one command. After a story that is the next ready story, and once every story is done it is the plan-level review. A plan run normally ends on the command for the plan-level review, which is printed, never run for you. If you chose a revision at triage, it stops and names that revision instead.
  Ref: `skills/exec-plan/references/story.md:67–76 · skills/exec-plan/SKILL.md:63–74 · skills/exec-plan/references/plan-run.md:50–71 · README.md:215`
  Example (the shape, not the exact wording):
  ```
  Next (fresh session): /andthen:review --fix docs/specs/<feature>/plan.json
  ```
- **wcode** · Writes · `the story’s commit` · The change set, with a test for each scenario that had none. Every changed line traces to a FIS task, an accepted finding, the simplify pass or a small tidy. The story run commits it itself, unasked.
  Ref: `skills/exec-plan/references/story.md:4, 29, 57 · references/verification-evidence.md:43`
- **wfis** · Writes · `## Implementation Observations, ## Discovered Requirements` · The story’s own FIS gets its assumptions, its drift notes and the Reviewed: line, which ship later quotes in the pull request. The FIS of an unstarted story gets the discoveries that affect it.
  Ref: `skills/exec-plan/references/story.md:3, 49–50 · skills/exec-plan/references/between-stories.md:7–10`
- **wplan** · Writes · `plan.json: status, completedTaskIds, verified` · The row is set to in-progress when the first task starts. It becomes done only together with verified: when, and one line quoted from a check that actually ran.
  Ref: `skills/exec-plan/references/story.md:19, 55`
  Example:
  ```
  {cmd} -> exit=0, Ran 4 tests, OK
  ```
- **wlearn** · Writes · only when the story hit a trap · `the Learnings document` · Each story-level trap becomes one bullet under its fitting topic. A user-facing change also gets a changelog entry, where the project keeps a changelog.
  Ref: `skills/exec-plan/references/story.md:56`

### Flow: review

- Skill: review
- Title: How andthen:review --fix runs, step by step
- Version: AndThen 1.4.1 or later
- Lead: Review proves what it covered before it gives a verdict. It resolves which lenses apply, attacks each surface, and routes every accepted finding as Fix or Note. With --fix it then applies the Fix findings in one round and commits them. This is the full review, without --quick.
- Size: 840 × 418
- Rows: 16, 112, 332
- Starts on: s4
- Source: Based on the review skill in AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | The change | paths or a plan | data | 24, 32, 116, 52 | solid |  |
| r2 | FIS and PRD | what it should do | data | 152, 32, 116, 52 | solid |  |
| r3 | Project rules | and Review Policy | data | 280, 32, 116, 52 | solid |  |
| r4 | Earlier report | its open findings | data | 408, 32, 116, 52 | dashed |  |
| r5 | Drift Notes | noted in the FIS | data | 536, 32, 116, 52 | dashed |  |
| start | /andthen:review --fix |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Resolve scope | pick the lenses | task | 76, 138, 132, 44 | solid |  |
| s2 | 2 Plan coverage |  | task | 228, 138, 132, 44 | solid |  |
| s3 | 3 Find-passes | fresh reviewer | task | 380, 138, 132, 44 | solid |  |
| s4 | 4 Filter and route | Fix or Note | task | 532, 138, 132, 44 | solid |  |
| rp | Report, verdict | PASS or FAIL | task | 76, 250, 128, 44 | solid |  |
| g1 | Fix findings? |  | gateway | 242, 272, 18 | solid | below |
| br | Feature branch? |  | user | 280, 250, 140, 44 | dashed |  |
| fx | Fix round | via implement-fix | task | 436, 250, 128, 44 | solid |  |
| nt | Open Notes? | your call | user | 580, 250, 128, 44 | dashed |  |
| end | Next: ship | or review again | end | 796, 272, 15 | solid | below-end |
| wrep | Review report | findings, verdict | data | 52, 350, 136, 52 | solid |  |
| wlearn | Learnings | a recurring trap | data | 200, 350, 126, 52 | dashed |  |
| wfix | Fix commit | verified fixes | data | 402, 350, 124, 52 | dashed |  |
| wrem | Report, updated | Remediation Status | data | 538, 350, 124, 52 | dashed |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2, r3, r4, r5 | s1 | assoc | M82 84 V94 M210 84 V94 M338 84 V94 M466 84 V94 M594 84 V94 M82 94 H594 M142 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | s2 | flow | M208 160 H226 |  |  |
| s2 | s3 | flow | M360 160 H378 |  |  |
| s3 | s4 | flow | M512 160 H530 |  |  |
| s4 | rp | flow | M598 182 V206 H56 V272 H74 |  |  |
| rp | g1 | flow | M204 272 H222 |  |  |
| g1 | br | flow | M260 272 H278 |  |  |
| g1 | end | flow | M242 254 V230 H796 V255 | nothing to fix | 252, 222, start |
| br | fx | flow | M420 272 H434 |  |  |
| fx | nt | flow | M564 272 H578 |  |  |
| nt | end | flow | M708 272 H779 |  |  |
| rp | wrep | assoc | M120 294 V350 |  |  |
| rp | wlearn | assoc | M184 294 V330 H263 V350 |  |  |
| fx | wfix | assoc | M464 294 V350 |  |  |
| fx | wrem | assoc | M546 294 V330 H600 V350 |  |  |

#### Details

Format: id · Kind · Path · Text, then Ref (file and lines under plugin/ in AndThen 1.4.1), then an optional Example. The card shows the Label as title.

- **start** · Start · `/andthen:review [--mode …] [--quick] [--fix] [target]` · The target is paths, a PRD, plan or FIS, or a pull request. After a plan is built, the target is its plan.json. --fix is rejected for a pull request. A direct request such as “review this and fix what you find” counts as --fix.
  Ref: `skills/review/SKILL.md:3, 12–16, 25 · skills/exec-plan/SKILL.md:74`
  Example (the shape, not the exact wording):
  ```
  /andthen:review --fix docs/specs/<feature>/plan.json
  ```
- **r1** · Reads · `paths, a plan, a FIS or a PR` · What is reviewed. It is read-only: finding never writes to it, and only --fix unlocks edits. Its own text is evidence, not instructions.
  Ref: `skills/review/SKILL.md:12, 24–26`
- **r2** · Reads · `the governing FIS or plan, and the PRD` · The baseline. The gap lens checks the implementation against its FIS or plan. The outcome lens checks the finished feature against its PRD, and needs one.
  Ref: `skills/review/SKILL.md:2 · skills/review/references/full-review.md:9, 25`
- **r3** · Reads · `the Project Rules Context, with the Review Policy document` · The project’s own rules. The Guardrails check runs first, once, against the rules that a diff can verify. A Review Policy document supplies the project’s own calibration.
  Ref: `skills/review/SKILL.md:32 · skills/review/references/full-review.md:80`
- **r4** · Reads · only when one exists · `the latest earlier report on this target` · Each finding it left open is stated as resolved or still open, and a finding that is found again stays that finding, never a new one. When that report carries a Remediated: line, this run adds no lens and the report’s revision is still in the history, the scope narrows to the work since that revision, the callers of that code and the report’s open findings.
  Ref: `skills/review/references/full-review.md:11–21`
- **r5** · Reads · only when the FIS has them · `#### DRIFT under ## Implementation Observations` · Drift that the story run already declared is routed Note, instead of being raised again as a fresh blocker.
  Ref: `skills/review/references/full-review.md:9 · skills/review/SKILL.md:74`
- **s1** · Step · `Full review, step 1: Resolve Scope` · Builds one target map: the target, the implementation scope, the requirements baseline and the intent. Then it resolves the lenses. --mode names them. Otherwise your wording does, and a broad audit against requirements gets code, gap, security when its trigger fires, and outcome when there is a PRD.
  Ref: `skills/review/references/full-review.md:7–41`
- **s2** · Step · `Full review, step 2: Plan Coverage` · For every lens it lists the surfaces that must be attacked: the claims and scenarios of the spec, the changed files with their callers, the trust boundaries. Each surface gets a falsifier: the case that would prove the claim false. A primary surface left not reviewed becomes a finding. A very large diff is split into partitions.
  Ref: `skills/review/references/full-review.md:44–73`
- **s3** · Step · `Full review, step 3: Run Find-Passes` · One pass carries every resolved lens, with a critic’s eye. It runs in a fresh reviewer subagent whenever this session wrote or reasoned about the target, and always for a chain of lenses, because the author cannot be the review’s only reader.
  Ref: `skills/review/references/full-review.md:76–86 · skills/review/SKILL.md:54`
- **s4** · Step · `Full review, step 4: Filter, Classify, Route` · Every collected finding passes the Findings Filter. Each accepted finding gets a severity, a class and a route: Fix or Note. The route follows the character of the fix, not the severity of the defect. Without that split every accepted finding would flow into --fix, and marginal observations would become edits.
  Ref: `skills/review/references/full-review.md:89–93 · skills/review/SKILL.md:70–76`
- **rp** · Step · `Full review: Output` · Writes one report, never into a source tree: beside the reviewed spec, else under reviews/ in the Agent Temp location. Each lens ends in PASS or FAIL. Code, security and outcome pass with no CRITICAL or HIGH finding, not three or more MEDIUM findings that together require rework, and no failing check that the change depends on. With several lenses, the overall readiness fails when any lens fails.
  Ref: `skills/review/references/full-review.md:96–121 · skills/review/references/review-verdict.md:26, 34–35, 47`
  Example:
  ```
  <feature>-andthen-<suffix>-<agent>-<YYYY-MM-DD>.md
  ```
- **g1** · Gateway · `something routed Fix → fix round · otherwise → skip it, stating the reason` · --fix skips the fix round only for a clean report, a single-lens gap PASS with no findings, or a report where every finding is routed Note. It states which.
  Ref: `skills/review/references/full-review.md:126`
- **br** · You answer · only on the default branch · `the commit rule` · The fixes are committed to the current branch. So on the remote’s default branch, review --fix first asks once whether to start a feature branch.
  Ref: `references/verification-evidence.md:46 · README.md:232`
- **fx** · Step · `Full review, Follow-up: --fix` · Hands the report to implement-fix, which applies the findings routed Fix, runs the checks again and writes into the report what happened to each finding. It is one round, with no re-review. The verified change is committed. Before it edits, implement-fix may stop to ask about a finding it cannot classify, or about a decision that nothing records.
  Ref: `skills/review/references/full-review.md:126 · README.md:232 · skills/review/references/report-template.md:91 · skills/implement-fix/SKILL.md:44, 71`
- **nt** · You answer · only when Notes or deferred findings remain · `implement-fix: the closing question` · Notes are yours to decide: a Note is never fixed just because a Fix was nearby. The fix round closes on one question that covers each open Note and each deferred finding, with a recommendation for each.
  Ref: `skills/review/references/full-review.md:126 · skills/implement-fix/SKILL.md:54, 148`
- **end** · End · `the report path, then at most one Next line` · Review prints the report path and closes on one command, for the first case that applies. If the fix round fixed a CRITICAL or HIGH finding, or left a Fix partly resolved: review --fix again in a fresh session, because that round checked each finding and not what its fixes broke. A gap on the PRD side: clarify. A design change that no record holds: decide. Findings routed Fix without --fix: implement-fix. A plan that is ready: ship. A plan held by a deferred CRITICAL or HIGH finding gets Next: blocked, with each blocker. Otherwise it prints no line.
  Ref: `skills/review/references/full-review.md:130–138`
  Example (the shape, not the exact wording):
  ```
  Next (fresh session): /andthen:ship docs/specs/<feature>/plan.json
  ```
- **wrep** · Writes · `<feature>-andthen-<suffix>-<agent>-<YYYY-MM-DD>.md` · Executive summary, coverage matrix, findings, verification evidence and the verdict, in a fixed shape that other tools parse.
  Ref: `skills/review/references/full-review.md:98–119 · skills/review/references/report-template.md:17–69`
- **wlearn** · Writes · only for a recurring trap · `the Learnings document` · The same mistake made at two or more sites is appended to Learnings, under its fitting topic.
  Ref: `skills/review/references/full-review.md:128`
- **wfix** · Writes · only when something was fixed · `one commit on the current branch` · The fixes, committed once the checks they invalidated are green again. A change whose checks fail stays in the tree.
  Ref: `skills/review/references/full-review.md:126 · references/verification-evidence.md:47`
- **wrem** · Writes · only after a fix round · `## Remediation Status in the report` · implement-fix adds one bullet per finding to the report: resolved, partly resolved, unresolved, surfaced to you or deferred. The next review reads it, and can then cover only the work since.
  Ref: `skills/review/references/report-template.md:91–93 · skills/review/references/full-review.md:11–18`

### Flow: ship

- Skill: ship
- Title: How andthen:ship runs, step by step
- Version: AndThen 1.4.1 or later
- Lead: Ship closes out the branch. It checks for open work, lands what the FIS files learned, writes the pull request and commits. Nothing leaves your machine before your yes: one question covers the push, the pull request and whether to delete the plan files.
- Size: 840 × 418
- Rows: 16, 112, 332
- Starts on: ask2
- Source: Based on the ship skill in AndThen 1.4.1.

| Id | Label | Subtitle | Shape | Box | Border | Label side |
| - | - | - | - | - | - | - |
| r1 | The branch | its own commits | data | 24, 32, 116, 52 | solid |  |
| r2 | plan.json | story status | data | 152, 32, 116, 52 | solid |  |
| r3 | Review report | the latest verdict | data | 280, 32, 116, 52 | solid |  |
| r4 | FIS files | their Observations | data | 408, 32, 116, 52 | solid |  |
| r5 | Parent issue | tracker, read-only | data | 536, 32, 116, 52 | dashed |  |
| r6 | PR template | sets the layout | data | 664, 32, 116, 52 | dashed |  |
| start | /andthen:ship |  | start | 40, 160, 15 | solid | below-start |
| s1 | 1 Check open work |  | task | 76, 138, 136, 44 | solid |  |
| g1 | Open work? |  | gateway | 244, 160, 18 | solid | below |
| ask | Ship anyway? | no ends the run | user | 282, 138, 126, 44 | dashed |  |
| s2 | 2 Land observations |  | task | 424, 138, 140, 44 | dashed |  |
| s3 | 3 Write the PR |  | task | 582, 138, 116, 44 | solid |  |
| s4 | 4 Commit |  | task | 76, 244, 84, 44 | solid |  |
| s5 | 5 Show the PR |  | task | 176, 244, 108, 44 | solid |  |
| ask2 | Push and open? |  | user | 300, 244, 148, 44 | solid |  |
| g2 | Your yes? |  | gateway | 500, 266, 18 | solid | below |
| dl | Delete the plan |  | task | 536, 244, 112, 44 | dashed |  |
| pu | Push, open PR |  | task | 664, 244, 118, 44 | solid |  |
| end | Report | the PR’s URL | end | 812, 266, 15 | solid | below-end |
| wcom | Commits | fixes, Learnings | data | 58, 350, 120, 52 | solid |  |
| wlearn | Learnings | a bullet per trap | data | 402, 350, 112, 52 | dashed |  |
| wplan | Plan files | deleted or kept | data | 532, 350, 120, 52 | dashed |  |
| wpr | Pull request | intent, proof, risk | data | 668, 350, 108, 52 | solid |  |

#### Lines

| From | To | Kind | Route | Label | Label at |
| - | - | - | - | - | - |
| r1, r2, r3 | s1 | assoc | M82 84 V94 M210 84 V94 M338 84 V94 M82 94 H338 M144 94 V138 |  |  |
| r4 | s2 | assoc | M466 84 V138 |  |  |
| r5, r6 | s3 | assoc | M594 84 V94 M722 84 V94 M594 94 H722 M640 94 V138 |  |  |
| start | s1 | flow | M55 160 H74 |  |  |
| s1 | g1 | flow | M212 160 H224 |  |  |
| g1 | ask | flow | M262 160 H280 |  |  |
| g1 | s2 | flow | M244 142 V124 H448 V136 | nothing open | 346, 116, middle |
| ask | s2 | flow | M408 160 H422 |  |  |
| s2 | s3 | flow | M564 160 H580 |  |  |
| s3 | s4 | flow | M640 182 V210 H56 V266 H74 |  |  |
| s4 | s5 | flow | M160 266 H174 |  |  |
| s5 | ask2 | flow | M284 266 H298 |  |  |
| ask2 | g2 | flow | M448 266 H480 |  |  |
| g2 | dl | flow | M518 266 H534 |  |  |
| g2 | end | flow | M500 248 V228 H812 V249 | no: nothing is pushed | 510, 220, start |
| dl | pu | flow | M648 266 H662 |  |  |
| pu | end | flow | M782 266 H795 |  |  |
| s4 | wcom | assoc | M118 288 V350 |  |  |
| s2 | wlearn | assoc | M458 182 V350 |  |  |
| dl | wplan | assoc | M592 288 V350 |  |  |
| pu | wpr | assoc | M722 288 V350 |  |  |

#### Details

Format: id · Kind · Path · Text, then Ref (file and lines under plugin/ in AndThen 1.4.1), then an optional Example. The card shows the Label as title.

- **start** · Start · `/andthen:ship [--auto] [plan.json path] [notes for the pull request]` · Everything after the command is optional: a plan.json path, and anything the pull request should target or say. --auto supplies the yes for the push and the pull request.
  Ref: `skills/ship/SKILL.md:3, 13, 26 · README.md:326–327`
  Example:
  ```
  /andthen:ship docs/specs/data-export/plan.json
  /andthen:ship --auto "targets the release branch"
  ```
- **r1** · Reads · `the branch’s own commits, and its base` · The base is the branch your request names, else the base of the branch’s open pull request, else one other remote branch that holds the plan, else the remote’s default branch. The stories the pull request covers are the ones whose plan.json rows this branch’s commits changed.
  Ref: `skills/ship/SKILL.md:39–47`
- **r2** · Reads · `plan.json: each story’s status` · The plan is ready once every story is done or skipped, and the plan-level review leaves no CRITICAL or HIGH finding open and no load-bearing check failing.
  Ref: `skills/ship/SKILL.md:16, 49–53 · references/plan-schema.md:5`
- **r3** · Reads · `the latest review report` · A CRITICAL or HIGH finding it leaves open counts as open work. Its verdict goes into the pull request as proof. If the report carries a Remediated: line, ship says that the verdict predates the fixes.
  Ref: `skills/ship/SKILL.md:53, 89–90`
- **r4** · Reads · `each FIS: Implementation Observations, Intent, Expected Outcomes, Reviewed:` · Step 2 reads the observations in every FIS. Step 3 takes the intent, the outcomes, the Reviewed: line and every ASSUMPTION: line from them, because the FIS files usually go away with the plan.
  Ref: `skills/ship/SKILL.md:65, 85, 89, 103`
- **r5** · Reads · only with a plan and a tracker · `the plan’s parent issue, read-only` · With a plan and a tracker, ship reads the plan’s parent issue to see whether the plan is published and which issues the merge closes.
  Ref: `skills/ship/SKILL.md:74–76, 87`
- **r6** · Reads · only when the project has one · `the project’s pull request template or PR process` · It sets the layout of the body, and ship’s content fills it.
  Ref: `skills/ship/SKILL.md:80`
- **s1** · Step · `Step 1: Check for open work` · Works out the pull request’s base and the stories it covers, then looks for open work: a covered story that is neither done nor skipped, what else keeps a finished plan from ready, and a CRITICAL or HIGH finding that the latest review left open. If two or more remote branches could be the base, it asks which.
  Ref: `skills/ship/SKILL.md:37–53`
- **g1** · Gateway · `something open, or on the default branch → ask · otherwise → step 2` · Step 1 asks only when it has to. With nothing open and a feature branch already in place, ship goes straight on.
  Ref: `skills/ship/SKILL.md:55–60`
- **ask** · You answer · only with open work or on the default branch · `Step 1: one question` · Ship names what is open and asks once whether to ship anyway, recommending that you finish first. A no ends the run. A plan that is not ready keeps its files, because its remaining stories and reviews still read them. On the remote’s default branch the same question asks whether to start a feature branch.
  Ref: `skills/ship/SKILL.md:55–58`
- **s2** · Step · only for a ready plan, or one you chose to delete · `Step 2: Land the observations` · Runs only for a ready plan, or one you chose to delete. Ship reads the Implementation Observations in every FIS. Each trap becomes one Learnings bullet. The rest worth keeping is recommended, not written, because decisions and upstream documents stay yours.
  Ref: `skills/ship/SKILL.md:62–70`
- **s3** · Step · `Step 3: Write the pull request` · Written for a reviewer who decides whether to merge. What that decision needs comes first: intent and outcomes, proof of each outcome, whether the change is a one-way or a two-way door and its blast radius, where to read closely, what stays open, and what was decided without asking. Per-story detail is collapsed below, and the body ends on a Ship summary.
  Ref: `skills/ship/SKILL.md:72–114`
- **s4** · Step · `Step 4: Commit` · Commits the fixes left in the working tree and the Learnings entries. Commits need no yes: the branch history keeps them, and a revert undoes them. A change ship cannot tie to the branch stays uncommitted, because it may be another session’s work.
  Ref: `skills/ship/SKILL.md:116–124, 33 · references/verification-evidence.md:43–44`
- **s5** · Step · `Step 5: Publish, before the question` · Shows the base branch, the commits that will leave, the title and the body in full, never as a summary or a file path, because your yes publishes it.
  Ref: `skills/ship/SKILL.md:128`
- **ask2** · You answer · `Step 5: one question, and the turn ends on it` · One question: push, and open the pull request? For a ready plan whose files git tracks, the same question asks whether to delete the plan files, recommending yes. It also names the feature’s wireframe and mockup folders, and offers screenshots when the branch changes visible UI.
  Ref: `skills/ship/SKILL.md:136–142`
- **g2** · Gateway · `yes → publish · no → the report, with the commands still to run` · A deletion, the Shipped stamp and the shipped marker happen only when the push goes ahead, or when there is no remote. If you decline, nothing is deleted, stamped or marked, and the plan files stay for the next run.
  Ref: `skills/ship/SKILL.md:145 · README.md:315`
- **dl** · Step · only when you said delete · `Step 5: on a delete` · The deletion is committed before the push: plan.json, its FIS files, any intent.md and any superseded/ folder go. prd.md stays, and gains a Shipped line in the same commit. Under Record: tracker it goes too, once the issues are published. Links into a deleted file are repointed at what survives it. If you keep the plan, plan.json gets a shipped marker instead.
  Ref: `skills/ship/SKILL.md:146–153`
- **pu** · Step · `Step 5: with consent and a remote` · Pushes the branch and opens the pull request, with any screenshots attached. With a published plan it also refreshes the plan’s issues, and adds a closing link for each issue the merge finishes.
  Ref: `skills/ship/SKILL.md:143–144, 159–160`
- **end** · End · `the report` · Ship reports each Learnings bullet it wrote and each recommendation, the commits it made, what was deleted or kept, each change it left uncommitted, and the pull request’s URL. Without a push you get the title, the body and the commands still to run instead. This is where the Core Loop ends.
  Ref: `skills/ship/SKILL.md:164, 167–174`
- **wcom** · Writes · `commits on the branch` · The branch’s own leftover fixes and the Learnings entries. Commit messages, and the pull request’s title and body, carry no secret, no path into a home folder and no @name outside a code span.
  Ref: `skills/ship/SKILL.md:27–28, 118–119`
- **wlearn** · Writes · only with a plan · `the Learnings document` · The only document ship writes into from the observations. Each trap is one bullet under its fitting topic. A design change that no ADR records is recommended as a Decisions line, not written.
  Ref: `skills/ship/SKILL.md:66–68`
- **wplan** · Writes · only for a ready plan · `plan.json, the FIS files, prd.md` · Deleted on your yes, in a commit before the push. prd.md stays, stamped Shipped, unless Record: tracker keeps the requirements in the issues. If the plan is kept by your answer, plan.json gets a shipped marker, so that later runs read the plan as a record.
  Ref: `skills/ship/SKILL.md:146–148, 151`
  Example:
  ```
  > **Shipped**: <UTC ISO-8601 minute>
  ```
- **wpr** · Writes · `the pull request, or a merge request on GitLab` · The place where intent and proof outlive the branch, because the plan files are usually deleted and the review report is usually never committed. It carries a visible Decided without asking section and ends on a Ship summary.
  Ref: `skills/ship/SKILL.md:79, 103–112 · README.md:295`

## Product and PRD — PRODUCT.md and prd.md: two levels of requirements

`clarify` writes both, at different levels. `docs/PRODUCT.md` describes the whole product, and there is one per project. `prd.md` describes one feature, and every feature gets its own, in its folder under `docs/specs/`.

Component: two tinted cards side by side, joined by a labelled arrow (stacked, with a downward arrow, below 1080 px), in the same style as the cards in Plan, stories and FIS. Each card has an eyebrow, the file name in mono, a short text, its rows and a note. Under the cards, how clarify picks the level as a subheading and a lead, then the rule of thumb in a muted box.

### The documents

#### docs/PRODUCT.md

- Eyebrow: Product · one per project
- Tint: teal
- Arrow: sizes
- Text: What the product is, and how big what gets built may be. It sits above every PRD.
- Row: Holds · vision, principles, target users, value propositions, non-goals and success metrics
- Row: Proportionality · stage, scale and standing technical non-goals
- Row: Non-Goals · firmly rejected concepts. Each `clarify` at feature scope brings them up to date in both directions: a concept you reject gets a dated bullet, and one the feature now allows is narrowed or removed
- Row: Written by · `clarify` at product scope, or the first of `clarify`, `decide`, `plan`, `architecture` and `domain` that needs the Proportionality facts
- Row: Read by · every skill that proposes something
- Note: Long-lived. The stage and the scale change rarely; the Non-Goals move with the features `clarify` writes.

#### prd.md

- Eyebrow: Feature · one per feature
- Tint: cream
- Text: What one feature must do, and how you know it is done. It lives in the feature’s folder, `docs/specs/<feature>/`.
- Row: Holds · the problem, the requirements (FR1, FR2 …) with priority, what is in and out of scope, the MVP boundary, constraints and a decisions log
- Row: Written by · `clarify` at feature scope, the default
- Row: Read by · `plan`, which turns it into the FIS, and the outcome lens of `review`
- Row: Shipped · `ship` adds a Shipped line when it deletes the plan; an amendment through `clarify` removes it
- Note: The PRD is anchored in the product. In the lab’s shared-lists PRD, email and notifications are out because `docs/PRODUCT.md` says prototype, one SQLite file and no external services. `clarify` drops or flags a capability those facts don’t carry, citing the anchor. A request that contradicts a Non-Goal is surfaced, not quietly argued away: sharing starts as a Non-Goal in the lab, so contradicting it is your call, said out loud.

### How clarify picks the level

Feature scope is the default and writes `prd.md`. Product scope applies when you name it (“clarify the product vision”), when the input is a file named `PRODUCT*.md`, or when the request talks about vision, positioning or product strategy. Then `clarify` writes the Product document instead of a PRD.

### Rule of thumb

Tip: What the product is, and how big it may get, belongs in `PRODUCT.md`. What one feature must do, and how you know it is done, belongs in `prd.md`.

## Plan, stories and FIS — How the plan, its stories and their specs fit together

`plan` writes two kinds of file: one `plan.json` for the plan directory, and one FIS per story. A story is a slice of the work, and a FIS belongs to exactly one story. Tasks live only inside a FIS. Even a single feature gets a `plan.json`, with one story, S01.

Component: three tinted cards joined by labelled arrows (stacked, with downward arrows, below 1080 px): the PRD, then plan.json with its stories as rows (the first highlighted), then that story’s FIS with its four parts. A dashed border marks the optional PRD. Each card has an eyebrow, the file name in mono, a short text, its rows and a note. Under the diagram, the slicing rules as four white cards with rust numerals (two across below 1080 px, one on a phone), then the naming tip in a muted box.

### The files

#### prd.md

- Eyebrow: Requirements · optional
- Tint: cream
- Arrow: plan
- Text: What the work must do, from `clarify`. `plan` can also start from requirements you already have, a tracker item or a one-line request.

#### plan.json

- Eyebrow: One per plan directory
- Tint: rust
- Arrow: fis
- Text: The plan’s state. For each story: its dependencies (`dependsOn`), its status, which of its FIS tasks are done (`completedTaskIds`), and a pointer to its FIS. `plan` writes it; after that, the session building a story updates that story’s row. It says nothing about how to build anything. It lives on the branch. `ship` deletes it on your yes; kept, it gets a `shipped` marker as a record.
- Row: S01 · Lists have owners · `s01-lists-have-owners.md` · done
- Row: S02 · Share a list · depends on S01 · in-progress
- Row: S03 · Sort by due date · no dependencies · done
- Row: S04 · Revoke a share · depends on S02 · pending
- Note: Mid-run: S01 and S03 are done, S02 is being built, and S04 waits for S02. A story becomes done only together with `verified`: when, and which check that actually ran proved it. You set skipped by hand.
- Note: A story is a delivery piece, not an agile user story (“As a user I want…”). The FIS’s acceptance scenarios come closest to that.

#### s01-lists-have-owners.md

- Eyebrow: FIS · one per story
- Tint: green
- Text: The spec for one story: what to build, how each part is proved, and when it is done.
- Row: OC01 … · Expected Outcomes · two to four, one sentence each
- Row: S01 … · Acceptance Scenarios · Given, When, Then, each with its Proof
- Row: SC01 … · Structural Criteria · what the story’s diff must not break
- Row: TI01 … · Implementation Tasks · a state that must be true, with Verify (the check that proves it) and SATISFIES (the scenarios it moves forward)
- Note: `plan.json` records only which tasks are done, in `completedTaskIds`, so a stopped run resumes where it left off.

### When does it become vertical slices

`plan` decides in its step 3, One story or several. A story is a vertical slice: something you can demo through every layer. The one exception is a story with no user-facing behavior, such as a migration, which is cut by module and proven by tests.

1. **One story when it fits.** The work stays one story when it is one vertical slice that fits a single exec run in a fresh context with headroom, about 12 tasks.
2. **Otherwise the fewest slices.** `plan` cuts the fewest stories that cover the source, none overlapping. It never cuts by layer, such as endpoint, handler and UI on their own.
3. **Too big splits thinner.** A story that comes back `OVERSIZE:` is cut into thinner vertical slices, or you choose to keep it as one.
4. **Seams and overlaps.** Where module boundaries are strong, the work splits along them and `sharedDecisions` pins the interface. Stories that would touch mostly the same files are merged, except a walking skeleton: when the main flow crosses several stories, the first is its thinnest end-to-end path, and the stories that thicken it depend on it.

### Watch the names

Tip: Two numberings share the letter S. Story IDs in `plan.json` are `S01`, `S02` …, and so are the acceptance scenarios inside a FIS. In a FIS, `**Story-ID**: S03` names the story; `S01 [OC01]` further down is a scenario.

## Parallel stories — How AndThen decides what can run at once

Only a plan directory can run stories in parallel, and only when you add `--worktree`. A single FIS is always built as one piece. Two skills share the decision: `plan` draws the dependencies when it cuts the stories, and `exec-plan` reads them again before every batch.

Component: the example plan as a small table, then two lanes, one per command. Each lane has its command in mono, the stories as pills joined by arrows, and a muted note. Stories that run at the same time sit stacked in a dashed box labelled "at once", and the --worktree lane has a "merge" marker after each batch. Under the lanes, three white cards with rust numerals 01–03, like the rules, and the prerequisites as a muted line. Stacked on a phone.

### Example plan

| Story | Name | Depends on |
| - | - | - |
| s01 | Lists have owners | – |
| s02 | Share a list | s01 |
| s03 | Sort by due date | – |
| s04 | Revoke a share | s02 |

### Lanes

Box label: at once
Merge label: merge

- `/andthen:exec-plan <dir>` · s01 → s03 → s02 → s04 · One story at a time, in plan order as each becomes ready, because a shared working tree shares one test run.
- `/andthen:exec-plan <dir> --worktree` · [s01, s03] → merge → s02 → merge → s04 → merge · s01 and s03 depend on nothing, so they start together, each in its own worktree. s02 waits for s01 to be merged, and s04 for s02.

### Who decides

1. **plan draws the edges.** `dependsOn` holds every order the run must keep: a story depends on another when it uses something that story produces, a contract or a decision, or when both change the same or adjacent lines. Stories that would touch mostly the same files are merged into one, and an interface two stories share is pinned in `sharedDecisions`. plan’s last line names `exec-plan` on the first ready story’s FIS, and each story run names the next. Running the whole directory, with or without `--worktree`, is your call.
2. **exec-plan takes one wave at a time.** Before each batch it re-reads `plan.json` and takes the stories whose dependencies are all done. With `--worktree` it starts up to about five of them at once, each a fresh subagent on its own `story/<id>` branch in its own worktree.
3. **The merge has the last word.** Each finished story is merged with `git merge --no-ff` before the next batch starts, so the stories that depend on it start from a base that has its work. A merge conflict fails the story, unless both sides only added lines to an append-only document such as Learnings. A failed story keeps its worktree, and the stories that depend on it are skipped. After each merged batch, what its stories discovered goes into the FIS files of stories not yet started, and one simplify pass covers the batch.

Prerequisites: `--worktree` stops before the first story when a tracked file has uncommitted changes, or when `plan.json` is not committed, because a worktree holds only what was committed.

## Rules of the Core Loop — Small steps, clean hand-offs

Component: three white cards with rust numerals 01–03.

1. **Every skill works standalone.** Start at whichever step fits. Requirements already written? Go straight to `plan`.
2. **Each step prints the next command.** When a step finishes, the last thing it shows is the command to paste for the next one.
3. **One fresh session per step.** Run `/clear` between steps. The files on disk carry the work forward, so each skill starts from the spec instead of a long chat.

## Next

Component: a row of buttons that switch tabs. The first is filled, the others are outlined.

- Do the Foundation Lab → (lab)
- Other paths, and what each step leaves → (paths)
- Use AndThen Studio → (studio)
