# Key Development Commands

<!-- Keep commands up to date as the project evolves.
     All rows run from the project root (`todo-app/`) and work in PowerShell, CMD and bash. -->

## Setup

| Command | Description |
|---------|-------------|
| `uv sync` | Install/sync dependencies |

## Running the Application

| Command | Description |
|---------|-------------|
| `uv run uvicorn app.main:app --reload` | Start development server with reload |

Application URL: http://localhost:8000. Demo login: see `README.md`. `./run.sh` is a bash-only convenience that syncs and runs on 0.0.0.0.

## Code Quality (Formatting, Linting, Type Checking)

No linter, formatter or type checker is configured for this app.

## Testing

| Tier | Command | Description |
|------|---------|-------------|
| fast | `uv run pytest -q -x tests/<test_file>.py` | Per-story: the test module for the area touched (`tests/test_auth.py`, `test_todos.py`, `test_todo_lists.py`, `test_models.py`, `test_utils.py`, `test_integration.py`) |
| full | `uv run pytest -q` | Integrated sweep: 136 tests, under 3 s, verified passing 2026-12-03 |
| run one test | `uv run pytest tests/{file}::{test} -q` | One test, by file and name (e.g. `tests/test_todos.py::<test_name>`) |

## Build & Deployment

No build step, deployment or CI is configured for this app.
