# Agentic Software Engineering 2026 – Lab

Hands-on lab for practicing the **end-to-end workflow for structured use of AI coding agents**, with spec-driven development (via **[AndThen](https://github.com/IT-HUSET/andthen)**) as the backbone.

New to AndThen? Start with the **[AndThen Guide](https://it-huset.github.io/agentic-engineering-2026/)**, in English and Swedish.

The days, the gates and what is assessed are on the **[course page](https://it-huset.github.io/agentic-engineering-2026/course.html)**, in Swedish.

## Prerequisites

- A personal **GitHub account**; a free one works. Your copy of this repo, your pull requests and any codespace live there.
- **Claude Code**, with a Claude subscription that has room for three days of agent runs. IT-HUSET staff use the company's Claude team seat; other participants bring their own subscription.
- Basic command-line comfort.
- The prep session, live or recorded, before the course.

## Install the tools

Pick **one** of four paths. Don't set up two.

| Path | For whom | What you install on your machine |
|------|----------|----------------------------------|
| **A. Local install** | macOS or Linux | `git`, `gh`, `uv`, Claude Code: the three steps below |
| **B. Local install in WSL2** | Windows | [WSL2](https://learn.microsoft.com/windows/wsl/install) first, then `git`, `gh`, `uv` and Claude Code **inside** WSL2: the three steps below, run in the WSL2 terminal. Claude Code has no sandbox on native Windows |
| **C. Dev container, local** | Any machine that already runs Docker | Docker and VS Code with the Dev Containers extension. Everything else is in the container: [dev container README](.devcontainer/README.md) |
| **D. GitHub Codespaces** | A machine you cannot install on, or when A to C fail | `gh`, nothing else. The container runs at GitHub: [dev container README](.devcontainer/README.md) |

- **A or B is the main road.** The course is run and supported there.
- **D is the fallback.** If an install fails, your company laptop blocks it, or its network inspects TLS traffic, switch to a codespace instead of fighting the machine. It needs no admin rights beyond installing `gh`.
- **Admin rights:** installing WSL2 or Docker needs them. `uv` and Claude Code install into your home folder and do not.
- **You don't need:** Python (see step 2), Node, or an IDE on paths A and B.

On paths C and D the container has all of the tools below, with AndThen already installed, so skip ahead to [Get started](#get-started). In a codespace there is nothing to clone: create your repo in step 1, then start the codespace as the dev container README shows. Skip step 2, and [sign in inside the container](.devcontainer/README.md#sign-in-inside-the-container) before step 3.

Paths A and B, three steps:

1. **`gh`**, signed in. AndThen's `ship` step uses it to push and open your pull request. Install it with `brew install gh` on macOS. On Ubuntu and WSL2, follow [GitHub's Linux instructions](https://github.com/cli/cli/blob/trunk/docs/install_linux.md), because Ubuntu's own package can be years old. Other systems: [cli.github.com](https://cli.github.com). Then sign in:
   ```bash
   gh auth login
   ```
2. **`uv`**, which runs the setup check and the `todo-app`:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
   Or `brew install uv`, see [uv's installation guide](https://docs.astral.sh/uv/getting-started/installation/). **You don't need to install Python yourself:** `todo-app` needs Python 3.11 or later, and `uv` downloads one the first time it runs if your machine has no such version. An existing Python 3.11+ is used as it is.
3. **Claude Code**, signed in:
   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```
   See [Claude Code's setup guide](https://code.claude.com/docs/en/setup) for other ways to install. Then run `claude` and sign in with your Claude account when it asks.

<details>
<summary>Using Codex CLI or GitHub Copilot CLI instead?</summary>

The course assumes Claude Code: the labs show its commands, and facilitators help with Claude Code. AndThen also runs in [Codex CLI](https://learn.chatgpt.com/docs/codex/cli) and [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli), so you can follow along there if you translate the commands yourself. Install AndThen with:

```bash
# Codex CLI
codex plugin marketplace add IT-HUSET/andthen
codex plugin add andthen@andthen

# GitHub Copilot CLI
copilot plugin marketplace add IT-HUSET/andthen
copilot plugin install andthen@andthen
```

In Codex, ask for a skill by name: *Run the `andthen:init` skill*.

</details>

## Get started

1. **Create your own repo from this one and clone it.** On GitHub choose **Use this template → Create a new repository**, pick your **personal** account as owner, name the repo `agentic-engineering-2026`, and tick **Include all branches**. Then clone it:
   ```bash
   gh repo clone <your-account>/agentic-engineering-2026
   ```
   Your own repo keeps your Day 1 work and gives the pull request at the end of the foundation (F7) a place to go: a clone of the course repo has nowhere for you to push. **Include all branches** brings the `bug-hunt` branch, four planted bugs that X7 and X13 use as a fallback. A personal account lets you start a codespace without an organization admin, and the dev container instructions assume that repo name.
2. **Install AndThen.** Start `claude` and run:
   ```
   /plugin marketplace add IT-HUSET/andthen
   /plugin install andthen@andthen
   ```
   This installs the latest AndThen release. The course runs AndThen 1.4.1 or later; a release after that may differ from the lab texts in details. You run its skills as `/andthen:<name>`, for example `/andthen:now-what`.
   <details>
   <summary>AndThen already installed?</summary>

   Update it with `claude plugin update andthen@andthen`. If you added it from a tag or `@develop`, run `/plugin marketplace remove andthen` (which removes the plugin too) and add it again as above, because a marketplace stays on the ref it was added with.

   </details>
3. **Check your setup** from the repo root:
   ```bash
   uv run check.py
   ```
   It checks `git`, `gh`, Claude Code (signed in, AndThen installed) and the `todo-app` tests, and ends with a `GREEN` or `RED` line. Fix every `FAIL` before Day 1, and **send that last line to your facilitator before Day 1**: a `RED` you report in advance gets fixed in advance. Everyone runs it again when Day 1 starts.
4. **Start the app once** to see what you'll work on:
   ```bash
   cd todo-app && ./run.sh
   ```
   Open http://localhost:8000 (in a codespace, the forwarded port 8000) and sign in as `demo@example.com` / `demo123`. Stop it with `Ctrl-C`.
5. Read [CLAUDE.md](CLAUDE.md) for the workflow you'll practice, then follow [`labs/README.md`](labs/README.md): the foundation lab first, then the case work.

## What's in this repo

| Path | What it is |
|------|------------|
| [`labs/`](labs/README.md) | The foundation lab, the case work gates and the exercise catalog |
| [`todo-app/`](todo-app/) | The lab's brownfield base: an existing FastAPI app you evolve by running the loop on a real feature |
| [`solutions/`](solutions/README.md) | What one run of the foundation lab produced, step by step: compare with yours, or catch up |
| [`check.py`](check.py) | The setup check |
| [`CLAUDE.md`](CLAUDE.md) | The workflow and conventions; your agent reads it too |
| [`.devcontainer/`](.devcontainer/README.md) | The dev container, for Docker or GitHub Codespaces |
| [`course/`](course/README.md) | The course page in Swedish, published at [it-huset.github.io/agentic-engineering-2026/course.html](https://it-huset.github.io/agentic-engineering-2026/course.html) |
| [`ruminations/`](ruminations/README.md) | AndThen Guide, an interactive page about AndThen in English and Swedish, published at [it-huset.github.io/agentic-engineering-2026](https://it-huset.github.io/agentic-engineering-2026/) |

## How the course runs

- **Foundation (Day 1).** The loop for one feature, once, on `todo-app/`: [`labs/foundation.md`](labs/foundation.md).
- **Case work.** The same loop on a case, with the amount of structure you choose written down and a gate at each artifact.
- **Exercise catalog.** Optional deepening (X1–X13): at the end of Day 3 if there is time, or earlier when your case calls for one. X9, X10 and X12 are for teams that already run Claude Code and AndThen daily. X11 is individual, on a remote VM your facilitator prepares. Details in [`labs/README.md`](labs/README.md#3-exercise-catalog).

## Getting updates from the course repo

A repo created from a template shares no history with the course repo. GitHub offers no **Sync fork**, and `git merge` refuses with `refusing to merge unrelated histories`. So create your repo at the prep session, not weeks before.

If your facilitator announces a change to the course material after that, fetch only the files they name. Commit your own work first, because this overwrites those paths. Once:

```bash
git remote add upstream https://github.com/IT-HUSET/agentic-engineering-2026.git
```

Then for each update, with `labs/` replaced by the paths your facilitator names:

```bash
git fetch upstream
git checkout upstream/main -- labs/
git commit -m "Update labs from the course repo"
```

## The one idea

The differentiator in AI-assisted development isn't the model or the tool – it's the **workflow you run it through.** Most AI coding goes straight from idea to code; fine for small fixes, but complex features drift and miss requirements. The fix is a repeatable loop – clarify, plan, implement, review, ship – and the judgment to right-size it. This lab is where that clicks.
