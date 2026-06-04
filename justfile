# Task runner for the interview scaffold. Run `just` to list recipes.

# Show available recipes.
default:
    @just --list

# Run the test suite.
test:
    uv run pytest

# Lint (and import-sort check) with ruff.
lint:
    uv run ruff check .

# Format the codebase with ruff.
fmt:
    uv run ruff format .

# Run the CLI entrypoint. Requires `just add cli` first.
run *ARGS:
    uv run python -m scaffold.cli {{ARGS}}

# Instantiate a feature template into src/scaffold/ (see scripts/add.py).
add FEATURE:
    uv run python scripts/add.py {{FEATURE}}
