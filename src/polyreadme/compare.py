"""Compare a translation with its source, fact by fact."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass
from difflib import SequenceMatcher

from .discover import CODES
from .markdown import Document, Fact

# Words that mark a value the reader has to replace, which translators may translate.
_PLACEHOLDER = re.compile(
    r"<[^<>]+>|\{\w+\}|\[[\w -]+\]|(?<![a-z])(?:your?|my|some|any|this-is-you|example|placeholder"
    r"|folder|directory|amazing\w*"
    r"|xxx+|user-?name|path/to|(?:new|repo|branch|project|file|folder|dir|image|container)[-_]?name)"
    r"(?![a-z])|(?:some|my)(?:file|dir|project|app)",
    re.IGNORECASE,
)
_TOKEN = re.compile(r"[^\s/=:@\"'(){}|&;,]+|[^\s]")
_PROSE = re.compile(r"#?[^\W\d_]{3,}|[^\W\d_][\w'<>.,:!?+-]*(?: [\w'<>.,:!?+-]+)+")

_LANGUAGE = re.compile(
    rf"(?:^|[-_.])(?:en|{'|'.join(sorted(CODES))})(?:[-_][A-Za-z]{{2,4}})?(?=$|\.)"
)

KINDS = ("command", "version", "code", "link", "inline")
SIMILAR = 0.6
CLOSE = 0.8
NEARBY = 12
"""With more unshared facts than this between two anchors, only close matches count."""


@dataclass(frozen=True)
class Finding:
    """One difference between a translation and its source."""

    rule: str
    """changed, extra, missing or missing-section"""
    kind: str
    line: int
    """Line in the translation, or in the source when something is missing."""
    source_line: int
    text: str
    """What the translation says, or what it left out."""
    expected: str = ""
    """What the source says instead, for a changed fact."""
    in_place: bool = False
    """Both facts stand in the same place, and a command stands in a code block."""

    @property
    def is_error(self) -> bool:
        """A reader who follows this line does something the source no longer says."""
        return self.rule == "changed" and self.in_place


@dataclass
class Comparison:
    source: Document
    translation: Document
    findings: list[Finding]
    kept: dict[str, tuple[int, int]]
    """For each kind: how many distinct source facts the translation kept, of how many."""

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.is_error]


def compare(source: Document, translation: Document, ignore: Iterable[str] = ()) -> Comparison:
    """Find commands, versions, code and links that differ."""
    patterns = [re.compile(p) for p in ignore]

    def wanted(fact: Fact) -> bool:
        return not any(p.search(fact.text) for p in patterns)

    twins = _twins_in_place(source, translation)
    findings: list[Finding] = []
    kept: dict[str, tuple[int, int]] = {}
    lost: list[Fact] = []
    # A command may move between a code block and running text.
    everywhere_ours = {f.key for f in source.facts}
    everywhere_theirs = {f.key for f in translation.facts}
    for kind in KINDS:
        ours = _distinct(f for f in source.of(kind) if wanted(f))
        theirs = _distinct(f for f in translation.of(kind) if wanted(f))
        missing = [
            f
            for k, f in ours.items()
            if k not in everywhere_theirs and not translation.says(f.text)
        ]
        extra = [
            f
            for k, f in theirs.items()
            if k not in everywhere_ours
            and _is_telling(f, source)
            and not source.says(f.text, whole_line=f.in_block)
        ]
        kept_count = len(ours) - len(missing)
        in_place = [(f, twins[f.key]) for f in extra if f.key in twins]
        taken = {twin.key for _, twin in in_place}
        rest = [f for f in extra if f.key not in twins]
        pairs = in_place + _pair(kind, rest, [f for f in missing if f.key not in taken])
        for fact, twin in pairs:
            if twin is None:
                findings.append(Finding("extra", kind, fact.line, 0, fact.text))
                continue
            same = _only_placeholders_differ(fact.text, twin.text)
            if twin in missing:
                missing.remove(twin)
                kept_count += same
            if not same:
                findings.append(
                    Finding(
                        "changed",
                        kind,
                        fact.line,
                        twin.line,
                        fact.text,
                        twin.text,
                        in_place=twins.get(fact.key) == twin,
                    )
                )
        kept[kind] = kept_count, len(ours)
        lost += missing
    findings += _missing(source, lost)
    order = {"changed": 0, "missing-section": 1, "missing": 2, "extra": 3}
    findings.sort(key=lambda f: (not f.is_error, order[f.rule], KINDS.index(f.kind), f.line))
    return Comparison(source, translation, findings, kept)


def _twins_in_place(source: Document, translation: Document) -> dict[str, Fact]:
    """Line up both documents and match commands and versions that stand in the same place.

    Facts that both documents share act as anchors. Only what lies between the same two
    anchors is compared, so a line is never judged against a different part of the source.
    """
    ours, theirs = source.facts, translation.facts
    matcher = SequenceMatcher(
        None, [(f.kind, f.key) for f in ours], [(f.kind, f.key) for f in theirs], autojunk=False
    )
    known = {f.key for f in ours}
    twins: dict[str, Fact] = {}
    for tag, i, j, k, m in matcher.get_opcodes():
        if tag != "replace":
            continue
        enough = SIMILAR if j - i <= NEARBY else CLOSE
        for kind in ("command", "version"):
            a = [f for f in theirs[k:m] if _can_err(f, kind) and f.key not in known]
            b = [f for f in ours[i:j] if _can_err(f, kind)]
            if kind == "version" and j - i > NEARBY:
                continue
            for fact, twin in _pair(kind, a, b, enough):
                if twin is not None:
                    twins.setdefault(fact.key, twin)
    return twins


def _can_err(fact: Fact, kind: str) -> bool:
    return fact.kind == kind and (fact.in_block or kind == "version")


def _is_telling(fact: Fact, source: Document) -> bool:
    """Skip facts that translators add for good reasons."""
    if fact.kind == "version":  # "siehe 6.6" is a sentence, not a product.
        return any(f.key.split()[0] == fact.key.split()[0] for f in source.of("version"))
    if fact.kind == "inline":  # Backticks around a plain word are a matter of style.
        return re.search(r"[^\w ]", fact.text) is not None
    return True


def _distinct(facts: Iterable[Fact]) -> dict[str, Fact]:
    out: dict[str, Fact] = {}
    for fact in facts:
        out.setdefault(fact.key, fact)
    return out


def _pair(
    kind: str, extra: list[Fact], missing: list[Fact], enough: float = SIMILAR
) -> list[tuple[Fact, Fact | None]]:
    """Match each fact only the translation has with the source fact it came from."""
    scored = []
    for i, theirs in enumerate(extra):
        for j, ours in enumerate(missing):
            score = _similarity(kind, theirs, ours)
            if score >= enough:
                scored.append((-score, i, j))
    twins: dict[int, int] = {}
    for _, i, j in sorted(scored):
        if i not in twins and j not in twins.values():
            twins[i] = j
    return [(f, missing[twins[i]] if i in twins else None) for i, f in enumerate(extra)]


def _similarity(kind: str, a: Fact, b: Fact) -> float:
    if kind == "version":
        return float(a.key.split()[0] == b.key.split()[0])
    # A long command may have an image and its tag, such as app:1.9, on a line of its own.
    if kind == "command" and a.key.split()[0].split(":")[0] != b.key.split()[0].split(":")[0]:
        return 0.0
    if kind == "command" and b.key.startswith(a.key + " "):
        return 0.9  # The end of the command was lost.
    if kind == "link" and a.key.split("/")[0] != b.key.split("/")[0]:
        return 0.0
    return SequenceMatcher(None, a.key, b.key, autojunk=False).ratio()


def _only_placeholders_differ(theirs: str, ours: str) -> bool:
    """True for ``git push origin dein-name`` against ``git push origin your-name``.

    Quoted words, such as a commit message, and language codes may change too.
    """
    if [_blank(q) for q in _quoted(theirs)] == [_blank(q) for q in _quoted(ours)]:
        theirs, ours = (re.sub(r"\"[^\"]*\"|'[^']*'", _keep_code, t) for t in (theirs, ours))
    a, b = (_TOKEN.findall(_group_placeholders(t)) for t in (theirs, ours))
    for tag, i, j, k, m in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag != "replace" or j - i != m - k:
            return False
        if not all(
            _PLACEHOLDER.search(y) or _without_language(x) == _without_language(y)
            for x, y in zip(a[i:j], b[k:m], strict=True)
        ):
            return False
    return True


def _without_language(word: str) -> str:
    """Make guide-en.md and guide-ja.md, or en and zh_CN, compare as equal."""
    return _LANGUAGE.sub("", word)


def _quoted(text: str) -> list[str]:
    return [m[0][1:-1] for m in re.finditer(r"\"[^\"]*\"|'[^']*'", text)]


def _blank(text: str) -> str:
    return "" if _PROSE.fullmatch(text.strip()) else text


def _keep_code(match: re.Match[str]) -> str:
    return match[0] if _blank(match[0][1:-1]) else '""'


def _group_placeholders(text: str) -> str:
    """Make <your new name> one word, so that it compares as one."""
    return re.sub(r"<[^<>|&;]+>", lambda m: m[0].replace(" ", "-").replace("/", "-"), text)


def _missing(source: Document, lost: list[Fact]) -> list[Finding]:
    """Report lost facts, or the whole section when it lost everything."""
    total = Counter(f.section for f in {(f.section, f.key): f for f in source.facts}.values())
    gone = Counter(f.section for f in lost)
    whole = {s for s, n in gone.items() if s and n == total[s] and n >= 2}
    findings = []
    for section in sorted(whole):
        line, _, title = source.headings[section - 1]
        findings.append(Finding("missing-section", _main_kind(lost, section), 0, line, title))
    findings += (
        Finding("missing", f.kind, 0, f.line, f.text) for f in lost if f.section not in whole
    )
    return findings


def _main_kind(lost: list[Fact], section: int) -> str:
    return min((f.kind for f in lost if f.section == section), key=KINDS.index)
