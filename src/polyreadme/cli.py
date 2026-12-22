"""Command line for polyreadme."""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections.abc import Sequence
from pathlib import Path

from . import __version__
from .compare import Comparison, compare
from .discover import find_translations
from .markdown import Document, read
from .report import as_github, as_json, as_markdown, as_text

FORMATS = {"text": as_text, "json": as_json, "md": as_markdown, "github": as_github}


def _read(path: Path) -> Document:
    try:
        shown = os.path.relpath(path).replace(os.sep, "/")
    except ValueError:  # another drive on Windows
        shown = str(path)
    try:
        return read(path.read_text("utf-8", errors="replace"), shown)
    except OSError as exc:
        raise SystemExit(f"polyreadme: cannot read {path}: {exc.strerror}") from None


def _pattern(text: str) -> str:
    try:
        re.compile(text)
    except re.error as exc:
        raise argparse.ArgumentTypeError(f"not a valid pattern: {exc}") from None
    return text


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="polyreadme",
        description="Find commands, versions and links that a translated README got wrong.",
    )
    parser.add_argument("source", nargs="?", type=Path, default=Path("README.md"))
    parser.add_argument(
        "translations",
        nargs="*",
        type=Path,
        help="default: every translation found near the source",
    )
    parser.add_argument("--format", choices=FORMATS, default="text")
    parser.add_argument(
        "--all", action="store_true", help="show every note, not only the first ten"
    )
    parser.add_argument("--strict", action="store_true", help="also fail on notes")
    parser.add_argument(
        "--exit-zero", action="store_true", help="exit 0 even when errors are found"
    )
    parser.add_argument(
        "--ignore", action="append", default=[], type=_pattern, metavar="REGEX",
        help="skip facts that match, can be repeated",
    )  # fmt: skip
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    source = _read(args.source)
    paths = args.translations or find_translations(args.source)
    if not paths:
        print(f"polyreadme: no translations of {args.source} found", file=sys.stderr)
        return 0
    results: list[Comparison] = [compare(source, _read(p), args.ignore) for p in paths]
    print(FORMATS[args.format](results, 0 if args.all else 10))
    failed = any(c.findings if args.strict else c.errors for c in results)
    return int(failed and not args.exit_zero)
