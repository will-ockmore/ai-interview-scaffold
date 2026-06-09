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

# Type-check with mypy (strict).
typecheck:
    uv run mypy

# Format the codebase with ruff.
fmt:
    uv run ruff format .

# Format the codebase with ruff.
fix: fmt
    uv run ruff check --fix .

# Run everything CI would: format check, lint, types, tests.
check: lint typecheck test
    uv run ruff format --check .

# Run the CLI entrypoint (create src/cli.py first).
run *ARGS:
    uv run python src/cli.py {{ARGS}}
