# Interview Scaffold

A Python scaffold for AI-assisted pair coding under time pressure. Design
philosophy: **a neutral core**. The always-on code makes no architecture
assumptions (web vs library vs pipeline); add only what the problem in front of
you needs, so nothing biases the AI's context up front.

## Quickstart
```sh
uv sync          # create the env + install dev deps (Python 3.14)
just test        # run the test suite (should be green out of the box)
just check       # format check + lint + typecheck + tests
```

## Neutral core
Deliberately minimal.

```
src/
  core/      # domain/problem logic — start here
  services/  # orchestration
  models/    # plain dataclasses/value objects (not ORM)
conftest.py  # `clock` (injectable FakeClock) + `make_record` (builder) fixtures
```

## Strict tooling harness
Linting (ruff, with annotations enforced) and typing (mypy `--strict`) are on by
default to keep AI-assisted code high-quality. `just check` runs format check,
lint, typecheck, and tests together — make that green before you trust a change.

## Layout & conventions
See `AGENTS.md` for the rules the AI follows (scoping protocol, code standards,
where code goes).
