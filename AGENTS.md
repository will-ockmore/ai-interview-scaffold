# AGENTS.md

Rules for working in this repo. Keep the core neutral: no web/persistence/architecture
assumptions until the problem demands them.

## Layout — where things go
- `src/scaffold/core/` — domain/problem logic. **Default home for new code.**
- `src/scaffold/services/` — orchestration; wires core logic to IO/the outside world.
- `src/scaffold/models/` — plain dataclasses/value objects (not assumed ORM).
- `tests/` — tests live here, named `test_*.py`, alongside the feature they cover.
- `conftest.py` — shared fixtures: `clock` (injectable FakeClock), `make_record` (builder).

## Commands
- `just test` — run pytest.
- `just lint` — ruff check.
- `just fmt` — ruff format.
- `just run` — run the CLI entrypoint.
- `uv run <cmd>` — run anything inside the project env (e.g. `uv run pytest -k clock`).
- `uv add <pkg>` — add a dependency.

## Scoping protocol (do this BEFORE writing code)
1. Restate the problem in one or two sentences.
2. List your assumptions explicitly.
3. Propose a scope with explicit CUTS (what you are deliberately not doing).
4. Confirm with the user before implementing.
5. Prefer in-memory; only add persistence when the problem requires durable state.
6. Do NOT add a web layer unless the problem needs an external interface.
7. Write a FAILING test before implementing the behaviour.
8. Inject dependencies (clock, IO, sessions) rather than reaching for globals,
   so behaviour is deterministic and testable. Use the `clock` fixture for time.

## Code standards
- Type-hint public functions and signatures.
- Keep logic OUT of handlers/entrypoints — they parse, delegate, and shape output.
- Small, single-purpose functions over large ones.
- Tests alongside features; every behaviour change gets a test.
- Never mock time with a library; depend on a `Clock` and inject `FakeClock` in tests.
