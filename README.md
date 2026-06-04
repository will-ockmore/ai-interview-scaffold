# Interview Scaffold

A Python scaffold for AI-assisted pair coding under time pressure. Design
philosophy: **neutral core + staged feature templates**. The always-on code makes
no architecture assumptions (web vs library vs pipeline); optional features live
outside `src/` and are added only when you explicitly ask for them, so they don't
bias the AI's context up front.

## Quickstart
```sh
uv sync          # create the env + install dev deps (Python 3.14)
just test        # run the test suite (should be green out of the box)
just check       # format check + lint + typecheck + tests
```

## Neutral core
The always-on source tree is deliberately minimal — and there's no umbrella
package, so you import straight from it (`from core import ...`):
```
src/
  core/      # domain/problem logic — start here
  services/  # orchestration
  models/    # plain dataclasses/value objects (not ORM)
conftest.py  # `clock` (injectable FakeClock) + `make_record` (builder) fixtures
```
No web framework, no database, no persistence — until a problem needs it. Time is
controlled via an injectable `Clock` (no time-mocking library); inject the
`FakeClock` fixture in tests and call `clock.advance(seconds)`.

## Strict tooling harness
Linting (ruff, with annotations enforced) and typing (mypy `--strict`) are on by
default to keep AI-assisted code high-quality. `just check` runs format check,
lint, typecheck, and tests together — make that green before you trust a change.

## Staged features: `just add <feature>`
Each feature is a minimal, deliberately-incomplete drop-in. `just add <feature>`
copies its files into `src/`, installs its deps, and prints what to wire
up next. Reach for one only when the problem calls for it:

| `just add ...`   | When to reach for it |
|------------------|----------------------|
| `cli`            | The problem needs a command-line entrypoint. Enables `just run`. |
| `fastapi`        | The problem needs an HTTP/external interface. |
| `persistence`    | The problem needs durable state (SQLAlchemy + SQLite). |
| `worker`         | You need a producer/consumer / background-processing backbone (in-memory). |
| `concurrency`    | A runnable reference card for picking asyncio vs threads vs processes. |
| `observability`  | You want structured JSON logging and a `@timed` decorator. |

Adding a feature is non-destructive: it refuses to clobber files that already
exist. To see valid names, run `just add` with a bogus feature.

## Layout & conventions
See `AGENTS.md` for the rules the AI follows (scoping protocol, code standards,
where code goes).
