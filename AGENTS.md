# AGENTS.md

Rules for working in this repo. Keep the core neutral: no web/persistence/architecture
assumptions until the problem demands them.

## Layout — where things go
- `src/core/` — domain/problem logic. **Default home for new code.** (`from core import ...`)
- `src/services/` — orchestration; wires core logic to IO/the outside world.
- `src/models/` — plain dataclasses/value objects (not assumed ORM).
- `tests/` — tests live here, named `test_*.py`, alongside the feature they cover.
- `conftest.py` — shared fixtures: `clock` (injectable FakeClock), `make_record` (builder).

Import directly from the package (`from core.foo import Foo`); there is no umbrella
package. `src/` is on the path for both pytest and mypy.

## Commands
- `just test` — run pytest.
- `just lint` — ruff check (strict rule set).
- `just typecheck` — mypy in strict mode.
- `just check` — format check + lint + typecheck + tests (run before declaring done).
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

## Strong typing (non-negotiable)
This repo runs a strict tooling harness on purpose — strict types and strict lint
catch bugs before tests do and make AI-generated code reviewable. Bias toward the
strictest option that still passes.
- Annotate EVERYTHING: every function/method gets parameter types and a return type
  (`-> None` included). `just typecheck` (mypy `--strict`) and ruff `ANN` enforce this.
- No `Any` as an escape hatch. Reach for `Protocol`, generics, `TypedDict`,
  `Literal`, or overloads first; only fall back to `Any` for genuinely dynamic data
  (e.g. parsed TOML/JSON) and keep it contained at the boundary.
- Model domain state with precise types (dataclasses, enums, `Literal`) so illegal
  states are unrepresentable, rather than passing loose dicts/strings around.
- Prefer `Protocol` for injected dependencies (see `Clock`) over concrete classes.
- A change is not done until `just check` is green. Do not loosen the config or add
  blanket `# type: ignore` / `# noqa` to get there — fix the types, or justify a
  narrow, specific ignore in a comment.

## Code standards
- Keep logic OUT of handlers/entrypoints — they parse, delegate, and shape output.
- Small, single-purpose functions over large ones.
- Tests alongside features; every behaviour change gets a test.
- Never mock time with a library; depend on a `Clock` and inject `FakeClock` in tests.
