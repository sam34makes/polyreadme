"""Show findings as text, JSON, Markdown or GitHub annotations."""

from __future__ import annotations

import json
from typing import Any

from .compare import Comparison, Finding

NAMES = {
    "command": "command",
    "version": "version",
    "code": "code line",
    "link": "link",
    "inline": "inline code",
}


def message(f: Finding, source: str) -> str:
    """Say what is wrong in one sentence."""
    where = f"{source}:{f.source_line}"
    if f.rule == "changed":
        return f"{NAMES[f.kind]} differs: `{f.text}`, but {where} says `{f.expected}`"
    if f.rule == "missing-section":
        return f'section "{f.text}" ({where}) seems to be missing'
    if f.rule == "missing":
        return f"{NAMES[f.kind]} missing: `{f.text}` ({where})"
    return f"{NAMES[f.kind]} not in the source: `{f.text}`"


def summary(c: Comparison) -> str:
    plural = {k: name if k == "inline" else name + "s" for k, name in NAMES.items()}
    parts = [f"{kept}/{total} {plural[k]}" for k, (kept, total) in c.kept.items() if total]
    return "keeps " + ", ".join(parts) if parts else "nothing to compare"


def as_text(comparisons: list[Comparison], limit: int = 10) -> str:
    lines = []
    for c in comparisons:
        lines += [f"{c.translation.path}: {len(c.errors)} errors", f"  {summary(c)}"]
        shown = c.findings if not limit else c.errors + _rest(c)[: max(0, limit - len(c.errors))]
        for f in shown:
            place = f"{f.line}" if f.line else "-"
            level = "error" if f.is_error else "note"
            lines.append(f"  {place:>5}  {level:5}  {message(f, c.source.path)}")
        if len(shown) < len(c.findings):
            lines.append(f"         and {len(c.findings) - len(shown)} more notes (--all)")
        lines.append("")
    return "\n".join(lines).rstrip()


def _rest(c: Comparison) -> list[Finding]:
    return [f for f in c.findings if not f.is_error]


def as_json(comparisons: list[Comparison], limit: int = 0) -> str:
    def one(c: Comparison) -> dict[str, Any]:
        return {
            "source": c.source.path,
            "translation": c.translation.path,
            "errors": len(c.errors),
            "kept": {k: {"kept": a, "total": b} for k, (a, b) in c.kept.items()},
            "findings": [
                {
                    "level": "error" if f.is_error else "note",
                    "rule": f.rule,
                    "kind": f.kind,
                    "line": f.line or None,
                    "source_line": f.source_line or None,
                    "text": f.text,
                    "expected": f.expected or None,
                }
                for f in c.findings
            ],
        }

    return json.dumps([one(c) for c in comparisons], ensure_ascii=False, indent=1)


def as_markdown(comparisons: list[Comparison], limit: int = 10) -> str:
    lines = ["| Translation | Errors | Commands kept | Links kept | Sections missing |"]
    lines.append("|---|---|---|---|---|")
    for c in comparisons:
        cells = ["{}/{}".format(*c.kept[k]) for k in ("command", "link")]
        missing = sum(f.rule == "missing-section" for f in c.findings)
        lines.append(
            f"| {c.translation.path} | {len(c.errors)} | {cells[0]} | {cells[1]} | {missing} |"
        )
    for c in comparisons:
        if c.errors:
            lines += ["", f"**{c.translation.path}**", ""]
            lines += [f"- line {f.line}: {message(f, c.source.path)}" for f in c.errors]
    return "\n".join(lines)


def as_github(comparisons: list[Comparison], limit: int = 10) -> str:
    """Annotations that GitHub Actions shows next to the changed lines."""
    lines = []
    for c in comparisons:
        shown = c.errors + _rest(c)[: max(0, limit - len(c.errors))]
        for f in shown:
            level = "error" if f.is_error else "notice"
            text = _escape(message(f, c.source.path))
            path = _escape(c.translation.path).replace(",", "%2C").replace(":", "%3A")
            lines.append(f"::{level} file={path},line={f.line or 1},title=polyreadme::{text}")
        lines.append(f"{c.translation.path}: {len(c.errors)} errors, {summary(c)}")
    return "\n".join(lines)


def _escape(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
