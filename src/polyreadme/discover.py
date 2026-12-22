"""Find translated READMEs next to their source."""

from __future__ import annotations

import re
from pathlib import Path

CODES = set(
    """af am ar az be bg bn bs ca cs cy da de el eo es et eu fa fi fil fr ga gl gu he hi hr hu hy
    id is it ja ka kk km kn ko ku lo lt lv mk ml mn mr ms my nb ne nl no pa pl ps pt ro ru si sk
    sl sq sr sv sw ta te tg th tk tl tr ug uk ur uz vi zh cn tw jp kr br ua""".split()
)
NAMES = {"chinese", "japanese", "korean", "spanish", "french", "german", "persian", "farsi",
         "arabic", "italian", "portuguese", "russian", "turkish", "vietnamese"}  # fmt: skip
_CODE = re.compile(r"^([a-z]{2,3})(?:[-_](?:[a-z]{2}|[a-z]{4}|\d{3}))?$", re.IGNORECASE)


def language(text: str) -> str:
    """Return the text when it is a language code or name, else an empty string."""
    match = _CODE.match(text)
    if (match and match[1].lower() in CODES) or text.lower() in NAMES:
        return text
    return ""


def translation_language(path: Path) -> str:
    """Return the language of a translated README, or an empty string."""
    match = re.match(r"^readme(?:[._-](.+?))?\.(?:md|markdown)$", path.name, re.IGNORECASE)
    if match:
        return language(match[1]) if match[1] else language(path.parent.name)
    match = re.match(r"^(.+?)\.md$", path.name, re.IGNORECASE)
    if match and re.search(r"readme|i18n|translat|locale", path.parent.name, re.IGNORECASE):
        return language(match[1])
    return ""


def find_translations(source: Path) -> list[Path]:
    """Look for translations of a README in its folder and three levels below."""
    found = []
    root = source.resolve().parent
    pattern = ["*.md", "*/*.md", "*/*/*.md", "*/*/*/*.md"]
    for path in sorted({p for g in pattern for p in root.glob(g)}):
        parts = path.relative_to(root).parts[:-1]
        if any(p.startswith(".") and p != ".github" for p in parts):
            continue
        if path != source.resolve() and _belongs_here(parts) and translation_language(path):
            found.append(path)
    return found


def _belongs_here(parts: tuple[str, ...]) -> bool:
    """A README in packages/foo/ is about foo, so only follow folders for documents."""
    return all(
        re.search(
            r"docs?$|documentation|readme|i18n|translat|locale|lang|assets|github",
            p,
            re.IGNORECASE,
        )
        or language(p)
        for p in parts
    )
