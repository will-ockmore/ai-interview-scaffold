"""CLI entrypoint. `just run` -> `python src/cli.py`.

GOTCHA: keep this thin. Parse args, call a service/core function, print the
result. No problem logic here — it should be runnable from a test too.
"""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="app", description="CLI entrypoint.")
    parser.add_argument("name", nargs="?", default="world", help="who to greet")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # GOTCHA: delegate to core/ / services/ here.
    print(f"hello, {args.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
