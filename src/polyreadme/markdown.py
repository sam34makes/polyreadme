"""Pull the facts out of a Markdown file: commands, code, links and versions.

This is not a full Markdown parser. It reads only what survives translation:
the parts a translator, human or machine, should have left alone.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from urllib.parse import unquote

SHELL = {
    "bash",
    "sh",
    "shell",
    "zsh",
    "fish",
    "powershell",
    "ps1",
    "pwsh",
    "cmd",
    "bat",
    "batch",
}
SESSION = {"console", "terminal", "shell-session", "shellsession"}
PLAIN = {"", "text", "txt", "plaintext", "plain", "md", "markdown"}
TOOLS = set(
    """apt apt-get aws az brew bun bunx bundle cargo cd chmod choco cmake composer conda cp
    crontab curl deno docker docker-compose dnf dotnet echo export flutter gcloud gem gh git go
    gradle helm iex irm java kubectl make mamba mkdir mvn mv nix node npm npx nvm ollama openssl
    pacman pip pip3 pipenv pipx pixi pnpm podman poetry pwsh python python3 pytest rm rsync
    Rscript ruby rustup scoop set snap source ssh sudo swift systemctl tar terraform touch unzip
    uv uvx vcpkg wget winget yarn yum""".split()
)

_FENCE = re.compile(r"^\s*(?:>\s?)*\s*(`{3,}(?!.*`)|~{3,})\s*\{?\.?([\w+#-]*)")
_LIST_MARK = re.compile(r"^\s*(?:>\s?)*\s*(?:(?:[-*+]|\d{1,9}[.)])\s+)+(?=`{3}|~{3})")
_HEADING = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_HTML_HEADING = re.compile(r"<h([1-6])[^>]*>(.*?)</h\1>", re.IGNORECASE)
_INLINE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
_MD_LINK = re.compile(r"\]\(\s*<?((?:[^\s()<>]|\([^\s()]*\))+)>?(?:\s+[\"'(][^)]*)?\s*\)")
_REF_LINK = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)")
_HTML_LINK = re.compile(r"\b(?:href|src|srcset)\s*=\s*[\"']([^\"'\s]+)", re.IGNORECASE)
_BARE_LINK = re.compile(r"(?<![\"'(\[<=\w/])<?(https?://[^\s<>\"'`)\]|，。；、）】》]+)")
_VERSION = re.compile(
    r"(?<![\w./-])([A-Za-z][A-Za-z.+#]*[A-Za-z+#])[\s:]{0,2}(?:>=|≥|=>|\^|~|>)?\s?"
    r"v?(\d+(?:\.\d+){1,3})(?![\w.]*\d|[a-z%]|\s?(?:tok|t/s|ms\b|s\b|x\b|×|[GMK]i?B\b|fps|\|))"
)
_NOT_NAMES = set(
    """a about above after and around as at before below between by for from in is least of on
    only or over requires since than the to under until up upto using v version versions
    with""".split()
)
_COMMENT = re.compile(r"(?:^|\s)(?:#(?!!)|//|--\s|;;|<!--).*$")
_SHELL_COMMENT = re.compile(r"(?:^|\s)(?:#(?!!)|//|;;|<!--).*$")
"""Not --, which passes the rest of a line on: npm run dev -- --port 80."""
_PROMPT = re.compile(r"^(?:(\$|PS [^>]*>|C:\\[^>]*>|❯|➜)|%|>)\s+")
"""Group 1 is a sure sign of a command. The others also occur in output."""


@dataclass(frozen=True)
class Fact:
    """Something a translation should keep, and where it was found."""

    kind: str
    """command, code, inline, link or version"""
    text: str
    line: int
    key: str
    """What is compared. Two facts with the same key say the same thing."""
    section: int = 0
    in_block: bool = False


@dataclass
class Document:
    path: str
    text: str = ""
    facts: list[Fact] = field(default_factory=list)
    headings: list[tuple[int, int, str]] = field(default_factory=list)
    """(line, level, title) for each heading. Section 0 is the text before any."""

    def of(self, kind: str) -> list[Fact]:
        return [f for f in self.facts if f.kind == kind]

    def says(self, text: str, *, whole_line: bool = False) -> bool:
        """True when the words appear anywhere, however they are marked up."""
        words = r"\s+".join(re.escape(w) for w in text.split())
        if whole_line:
            line = rf"(?m)^[\s>$%`*+-]*{words}[\s`;,\\]*(?:#.*)?$"
            return re.search(line, self.text) is not None
        return re.search(rf"(?<![\w-]){words}(?![\w-])", self.text) is not None


def latin_digits(text: str) -> str:
    """Turn ۳٫۱۰ and ３.１０ into 3.10, so translated digits still compare."""
    out = (str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() else c for c in text)
    return "".join(out).replace("٫", ".").replace("．", ".")


def read(text: str, path: str = "") -> Document:
    """Collect the facts of one Markdown document."""
    doc = Document(path, text)
    fence = language = ""
    comment = continued = False
    for number, raw in enumerate(text.lstrip("\ufeff").splitlines(), 1):
        match = _FENCE.match(raw if fence else _LIST_MARK.sub("", raw))
        if fence:
            if match and match[1][0] == fence[0] and len(match[1]) >= len(fence) and not match[2]:
                fence = ""
            else:
                continued = _code_line(doc, raw, language, number, continued)
            continue
        if match:
            fence, language, continued = match[1], match[2].lower(), False
            continue
        line, comment = _without_comments(raw, comment)
        heading = _HEADING.match(line)
        html = _HTML_HEADING.search(line)
        if heading:
            doc.headings.append((number, len(heading[1]), heading[2]))
        elif html:
            title = re.sub(r"<[^>]+>", "", html[2]).strip()
            if title:
                doc.headings.append((number, int(html[1]), title))
        _prose_line(doc, line, number)
    return doc


def _without_comments(line: str, inside: bool) -> tuple[str, bool]:
    """Drop HTML comments, which may span lines."""
    kept = ""
    while line:
        if inside:
            _, end, line = line.partition("-->")
            if not end:
                return kept, True
            inside = False
        else:
            before, start, line = line.partition("<!--")
            kept += before
            inside = bool(start)
    return kept, inside


def _add(
    doc: Document, kind: str, text: str, line: int, key: str, *, in_block: bool = False
) -> None:
    doc.facts.append(Fact(kind, text, line, key, len(doc.headings), in_block))


def _code_line(doc: Document, raw: str, language: str, number: int, continued: bool) -> bool:
    """Add one line of a code block. True when its command goes on in the next line."""
    shell = language in SHELL | SESSION | PLAIN
    line = re.sub(r"^\s*(?:>\s)*", "", raw)
    prompt = _PROMPT.match(line)
    line = _PROMPT.sub("", line)
    line = (_SHELL_COMMENT if shell else _COMMENT).sub("", line).strip()
    goes_on = shell and line.endswith("\\")
    bare = line.rstrip("\\").strip()
    # Translators may translate strings and output, so only plain ASCII is compared.
    # Digits are the exception: a command with ۲.۴ in it does not run.
    if len(bare) < 4 or not latin_digits(bare).isascii():
        return continued and goes_on
    if not continued and not re.search(r"[A-Za-z]{2}", bare):
        return False
    program = _program(bare)
    marked = language in SHELL or (shell and prompt is not None and prompt[1] is not None)
    if continued or (
        (shell and program in TOOLS)
        or (marked and re.fullmatch(r"[a-z0-9_./~-][\w./~-]*", program))
    ):
        kind = "command"
    elif shell:
        return False  # Output, diagrams and lists: often translated, rightly.
    else:
        kind = "code"
    _add(
        doc,
        kind,
        bare.rstrip(",;"),
        number,
        _code_key(bare.rstrip(",;")),
        in_block=True,
    )
    return goes_on


def _code_key(code: str) -> str:
    """Ignore quote marks, spacing, and which language's README a path points to."""
    code = re.sub(
        r"(readme)[-_.][a-z]{2}(?:[-_][a-z]{2,4})?(\.md)",
        r"\1\2",
        code,
        flags=re.IGNORECASE,
    )
    code = re.sub(r"\s*([<>|&;]+)\s*", r" \1 ", re.sub(r"[\"'`]", "", code))
    return " ".join(code.replace("/path/to/", "").split())


def _program(line: str) -> str:
    words = [w for w in line.split() if not re.match(r"^[A-Z_]+=", w)]
    return words[0] if words else ""


def _prose_line(doc: Document, line: str, number: int) -> None:
    def inline(match: re.Match[str]) -> str:
        text = match[2].strip()
        if text.isascii() and re.search(r"[A-Za-z]{2}", text):
            words = text.split()
            is_command = len(words) > 1 and _program(text) in TOOLS
            _add(
                doc,
                "command" if is_command else "inline",
                text,
                number,
                _code_key(text),
            )
        return " "

    prose = _INLINE.sub(inline, line)
    found: list[str] = []
    for pattern in (_MD_LINK, _REF_LINK, _HTML_LINK, _BARE_LINK):
        found += (m[1].rstrip(".,;:!?*_") for m in pattern.finditer(prose))
    for url in dict.fromkeys(found):
        key = link_key(url)
        if key:
            _add(doc, "link", url, number, key)
    visible = re.sub(r"<[^>]*>|\]\([^)]*\)|https?://\S+", " ", latin_digits(prose))
    for name, version in _VERSION.findall(visible):
        if name.lower() not in _NOT_NAMES and name != name.lower():
            _add(doc, "version", f"{name} {version}", number, f"{name.lower()} {version}")


_LOCALE = r"(?:[a-z]{2}|zh-(?:hans|hant|cn|tw|hk)|pt-(?:br|pt)|[a-z]{2}-[a-z]{2})"
_BADGES = (
    "shields.io",
    "badge",
    "star-history",
    "contrib.rocks",
    "trendshift",
    "komarev",
)


def link_key(url: str) -> str:
    """Reduce a link to what must survive translation. Empty when nothing must.

    Links to a translated page, in-page anchors, badges and links to another
    language's README are expected to differ.
    """
    if not url.lower().startswith(("http://", "https://")):
        return ""  # Relative paths change when the translation lives elsewhere.
    url = unquote(url).split("#")[0]
    lowered = url.lower()
    if any(b in lowered for b in _BADGES) or re.search(r"readme[^/]*\.md$", lowered):
        return ""
    host, _, path = re.sub(r"^https?://(?:www\.)?", "", lowered).partition("/")
    path = re.sub(r"[?&](?:hl|lang|locale|language|utm_\w+|ref)=[^&]*", "", path)
    parts = [p for p in path.split("/") if p and not re.fullmatch(_LOCALE, p)]
    if host == "github.com" and len(parts) == 1:
        return ""  # Somebody's profile, usually in a list of contributors.
    host = re.sub(rf"^{_LOCALE}\.(?=[^.]+\.[^.]+)", "", host)
    return "/".join([host, *parts]).removesuffix("/index.html").removesuffix(".git")
