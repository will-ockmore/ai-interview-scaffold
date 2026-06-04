"""CLI entrypoint. `just run` -> `python -m scaffold.cli`.

GOTCHA: keep this thin. Parse args, call a service/core function, print the
result. No problem logic here — it should be runnable from a test too.
"""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="scaffold", description="Interview scaffold CLI.")
    parser.add_argument("name", nargs="?", default="world", help="who to greet")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # GOTCHA: delegate to scaffold.core / scaffold.services here.
    print(f"hello, {args.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
