"""Instantiate a feature template into src/.

Usage: uv run python scripts/add.py <feature>   (or: just add <feature>)

Reads templates/manifest.toml, copies the feature's files into src/
(preserving sub-structure), runs `uv add` for its deps, and prints the note.
Refuses to clobber files that already exist.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / "templates"
MANIFEST = TEMPLATES / "manifest.toml"
DEST = ROOT / "src"


def load_manifest() -> dict[str, Any]:
    with MANIFEST.open("rb") as fh:
        return tomllib.load(fh)


def fail(msg: str) -> int:
    print(f"error: {msg}", file=sys.stderr)
    return 1


def add(feature: str) -> int:
    manifest = load_manifest()

    if feature not in manifest:
        valid = ", ".join(sorted(manifest)) or "(none)"
        return fail(f"unknown feature {feature!r}. valid features: {valid}")

    entry = manifest[feature]
    src_dir = TEMPLATES / entry["files"]
    if not src_dir.is_dir():
        return fail(f"template dir missing: {src_dir}")

    # Map every source file to its destination, and refuse to clobber.
    sources = [p for p in src_dir.rglob("*") if p.is_file()]
    planned: list[tuple[Path, Path]] = []
    clashes: list[Path] = []
    for src in sources:
        rel = src.relative_to(src_dir)
        dst = DEST / rel
        if dst.exists():
            clashes.append(dst)
        planned.append((src, dst))

    if clashes:
        listing = "\n  ".join(str(p.relative_to(ROOT)) for p in clashes)
        print(
            f"warning: {feature!r} looks already added; refusing to clobber:\n  {listing}",
            file=sys.stderr,
        )
        return 1

    # Copy files, creating sub-directories as needed.
    for src, dst in planned:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        print(f"  + {dst.relative_to(ROOT)}")

    # Install deps (if any) via uv.
    deps = entry.get("deps", [])
    if deps:
        print(f"running: uv add {' '.join(deps)}")
        result = subprocess.run(["uv", "add", *deps], cwd=ROOT)
        if result.returncode != 0:
            return fail("uv add failed; files were copied but deps did not install")

    note = entry.get("note", "")
    print(f"\nadded {feature!r}.")
    if note:
        print(f"next: {note}")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        manifest = load_manifest()
        valid = ", ".join(sorted(manifest))
        return fail(f"usage: add.py <feature>\nvalid features: {valid}")
    return add(argv[0])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
