import pytest

from polyreadme import read
from polyreadme.markdown import link_key


def facts(text, kind):
    return [f.text for f in read(text).of(kind)]


def block(text, language="bash"):
    return f"```{language}\n{text}\n```\n"


@pytest.mark.parametrize(
    "code,found",
    [
        ("pip install foo  # install it", ["pip install foo"]),
        ("$ npm ci", ["npm ci"]),
        ("PS C:\\x> winget install foo", ["winget install foo"]),
        ("docker run \\\n  --rm image", ["docker run", "--rm image"]),
        ("mytool --fast", ["mytool --fast"]),
        ("npm run dev -- --port 80  # hi", ["npm run dev -- --port 80"]),
        ("docker run \\\n  -p 80:80 \\\n  x.io/a:2.4", ["docker run", "-p 80:80", "x.io/a:2.4"]),
        ("pip install foo==۲.۴", ["pip install foo==۲.۴"]),
        ("# only a comment", []),
        ("echo سلام", []),
    ],
)
def test_commands_in_shell_blocks(code, found):
    assert facts(block(code), "command") == found


def test_plain_blocks_hold_only_known_commands():
    text = block("npm ci\nDone in 3 seconds\nsrc/\n  app.py", "")
    assert facts(text, "command") == ["npm ci"]
    assert facts(text, "code") == []


def test_a_prompt_marks_a_command_of_any_tool():
    text = block("$ mytool add --v2\nadded 1 item\n$ mytool run \\\n  img:2.4", "console")
    assert facts(text, "command") == ["mytool add --v2", "mytool run", "img:2.4"]


def test_double_dash_is_a_comment_outside_the_shell():
    assert facts(block("SELECT 1 -- why", "sql"), "code") == ["SELECT 1"]


def test_code_blocks():
    assert facts(block("x = load('a b')  # hi", "python"), "code") == ["x = load('a b')"]


def test_nested_fences_and_quotes():
    text = "````md\n```bash\nnpm ci\n```\n````\n> ```sh\n> npm test\n> ```\n"
    assert facts(text, "command") == ["npm ci", "npm test"]


def test_a_short_fence_does_not_close_a_long_one():
    assert facts("````md\n```\n````\n`foo-z`\n", "inline") == ["foo-z"]


def test_code_on_one_line_between_three_backticks_opens_no_block():
    text = "```npm ci```\n\nPython 3.12\n" + block("mytool --v2")
    assert facts(text, "version") == ["Python 3.12"]
    assert facts(text, "command") == ["npm ci", "mytool --v2"]


@pytest.mark.parametrize("marker", ["- ", "1. ", "> * "])
def test_a_block_that_starts_on_a_list_line(marker):
    quote = "> " if marker.startswith(">") else "  "
    text = f"{marker}```bash\n{quote}mytool --v2\n{quote}```\n\nPython 3.12\n"
    assert facts(text, "command") == ["mytool --v2"]
    assert facts(text, "version") == ["Python 3.12"]


def test_inline_code():
    text = "Set `API_KEY`, run `npm run dev`, or ``a`b``. Not `سلام`."
    assert facts(text, "inline") == ["API_KEY"]
    assert facts(text, "command") == ["npm run dev"]


@pytest.mark.parametrize(
    "text,links",
    [
        ("[a](https://x.io/a_(b) 'title')", ["https://x.io/a_(b)"]),
        ("[![b](https://x.io/i.png)](https://x.io)", ["https://x.io/i.png", "https://x.io"]),
        ("[a]: https://x.io/ref", ["https://x.io/ref"]),
        ('<a href="https://x.io/h"><img src="https://x.io/i.png"></a>',
         ["https://x.io/h", "https://x.io/i.png"]),
        ("See https://x.io/bare. OK", ["https://x.io/bare"]),
        ("<!-- https://x.io/hidden\nhttps://x.io/more --> https://x.io/shown",
         ["https://x.io/shown"]),
        ("[a](docs/a.md) [b](#top)", []),
    ],
)  # fmt: skip
def test_links(text, links):
    assert facts(text, "link") == links


@pytest.mark.parametrize(
    "a,b",
    [
        ("https://x.io/en/guide", "http://www.x.io/fa/guide/"),
        ("https://en.wikipedia.org/wiki/A", "https://de.wikipedia.org/wiki/A"),
        ("https://x.io/a?hl=en", "https://x.io/a?hl=pt-br"),
        ("https://x.io/a#install", "https://x.io/a#instalar"),
        ("https://x.io/zh-Hans/a", "https://x.io/a"),
    ],
)
def test_translated_links_are_the_same(a, b):
    assert link_key(a) == link_key(b) != ""


@pytest.mark.parametrize("a,b", [("https://x.io/v1/a", "https://x.io/v2/a")])
def test_different_links_stay_different(a, b):
    assert link_key(a) != link_key(b)


@pytest.mark.parametrize(
    "url",
    [
        "https://img.shields.io/badge/a-b",
        "https://github.com/someone",
        "https://github.com/a/b/blob/main/README.fa.md",
        "docs/a.md",
    ],
)
def test_links_that_may_differ(url):
    assert link_key(url) == ""


@pytest.mark.parametrize(
    "text,versions",
    [
        ("Python 3.12 or newer", ["Python 3.12"]),
        ("Python >= 3.12", ["Python 3.12"]),
        ("Python ۳.۱۲ یا بالاتر", ["Python 3.12"]),
        ("Python ۳٫۱۲", ["Python 3.12"]),
        ("Node.js v20.1.3", ["Node.js 20.1.3"]),
        ("Node：18.2", []),
        ("from 3.2 to 4.5", []),
        ("Ubuntu 22", []),
        ("[Go 1.2](https://x.io/go1.9)", ["Go 1.2"]),
    ],
)
def test_versions(text, versions):
    assert facts(text, "version") == versions


def test_sections_and_lines():
    doc = read("a `foo-x`\n# One\n<h2 align='center'><b>Two</b></h2>\n`foo-z`\n```\n# no\n```\n")
    assert [(h[0], h[2]) for h in doc.headings] == [(2, "One"), (3, "Two")]
    assert [(f.text, f.line, f.section) for f in doc.facts] == [("foo-x", 1, 0), ("foo-z", 4, 2)]
