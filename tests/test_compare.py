import pytest

from polyreadme import compare, read


def check(source, translation, **options):
    return compare(read(source), read(translation), **options)


def commands(source, translation):
    result = check(f"```bash\n{source}\n```", f"```bash\n{translation}\n```")
    return [(f.text, f.expected) for f in result.errors]


@pytest.mark.parametrize(
    "source,translation",
    [
        ("pip install foo==1.4", "pip install foo==1.2"),
        ("npm run dev --host", "npm run dev"),
        ("git clone https://github.com/a/b.git", "git clone"),
        ("docker run -p 80:80 img", "docker run -p 8080:80 img"),
        ("export API_KEY=x-1", "export API=x-1"),
        ("pip install foo-bar", "pip install foo-baz"),
        ("npm run dev:all", "npm run dev:old"),
        ("npm run dev -- --port 3000", "npm run dev -- --port 9999"),
        ("cargo run -- --config a.toml", "cargo run -- --delete a.toml"),
        ("pip install foo==2.4", "pip install foo==۱.۹"),
        ("pip install foo==2.4", "pip install foo==۲.۴"),  # pip rejects these digits
    ],
)
def test_changed_command_is_an_error(source, translation):
    assert commands(source, translation) == [(translation, source)]


def test_a_changed_line_of_a_long_command_is_an_error():
    source = "docker run -d \\\n  -p 80:80 \\\n  ghcr.io/a/b:2.4"
    text = "docker run -d \\\n  -p 8080:80 \\\n  ghcr.io/a/b:1.9"
    assert commands(source, text) == [
        ("-p 8080:80", "-p 80:80"),
        ("ghcr.io/a/b:1.9", "ghcr.io/a/b:2.4"),
    ]


@pytest.mark.parametrize(
    "source,translation",
    [
        ("git push origin your-branch", "git push origin dein-zweig"),
        ("git push origin <your branch>", "git push origin <tu rama>"),
        ('git commit -m "Add a file"', 'git commit -m "Aggiungi un file"'),
        ('app -m "What is 2+2?"', 'app -m "Quanto fa 2+2?"'),
        ("cp some-dir x", "cp ein-ordner x"),
        ("git push origin feature/AmazingFeature", "git push origin feature/TolleFunktion"),
        ("tool --lang zh", "tool --lang ja"),
        ("cp guide-en.md a", "cp guide-ja.md a"),
        ("mkdir skills/pua", "mkdir skills/pua-ja"),
        ("bash setup.sh -l en", "bash setup.sh -l zh_CN"),
        ('tool search "phrase" --all', 'tool search "ifade" --all'),
        ("docker logs > a.log", "docker logs >a.log"),
        ('set /p id="Enter ID: "', 'set /p id="Ingresa el ID: "'),
        ("pip install 'foo'", 'pip install "foo"'),
        ("pip install foo  # now", "pip install foo  # الان"),
        ("$ npm ci", "npm ci"),
        ("cat README.md", "cat README.fa.md"),
    ],
)
def test_fair_translation_is_not_an_error(source, translation):
    assert commands(source, translation) == []


def test_a_placeholder_does_not_hide_a_real_change():
    assert commands("git push origin your-branch", "git push origin --force dein-zweig")
    assert commands("foo --key your-key --v2", "foo --key dein-key --v1")


def test_one_bad_copy_of_a_repeated_command_is_found():
    source = "```bash\nnpm run build:all\n```\n`foo-a`\n```bash\nnpm run build:all\n```"
    text = "```bash\nnpm run build:all\n```\n`foo-a`\n```bash\nnpm run build:old\n```"
    assert [(f.line, f.expected) for f in check(source, text).errors] == [(6, "npm run build:all")]


def test_lines_from_different_places_are_not_compared():
    source = "```sh\nfoo add x -y\n```\n`foo-a`\nPython 3.12\n`foo-b`\n```sh\nfoo add z -y\n```"
    text = "```sh\nfoo add z -y\n```\n`foo-a`\n`foo-b`\nPython 3.9\n```sh\nfoo add z -y\n```"
    assert [f.expected for f in check(source, text).errors] == []


def test_benchmarks_are_not_versions():
    assert check("Vulkan 1.2 and Vulkan 9.1 tok/s", "Vulkan 1.2, Vulkan 214.1 tok/s").findings == []


def test_an_unrecognisable_command_is_a_note_not_an_error():
    """A known limit: too little is left to say which source command it came from."""
    source, text = (
        "```sh\ngit push origin your-branch\n```",
        "```sh\ngit pull origin dein-zweig\n```",
    )
    assert [f.rule for f in check(source, text).findings] == ["missing", "extra"]


def test_versions():
    [error] = check("Needs Python 3.12", "نیاز به Python ۳.۸").errors
    assert (error.text, error.expected, error.line) == ("Python 3.8", "Python 3.12", 1)
    assert check("Python 3.8 and Python 3.12", "Python 3.12").errors == []
    assert check("Python 3.12", "siehe 6.6").findings[0].rule == "missing"


def test_command_in_running_text_is_only_a_note():
    result = check("Run `npm run dev:a`.", "`npm run dev:b`")
    assert result.errors == []
    assert result.findings[0].rule == "changed"


def test_missing_section_is_one_finding():
    source = "# A\n`foo-a`\n## Security\n`foo-x` `foo-z` https://x.io/p\n## End\n`foo-e`"
    result = check(source, "# A\n`foo-a`\n## Ende\n`foo-e`")
    assert [(f.rule, f.text, f.source_line) for f in result.findings] == [
        ("missing-section", "Security", 3)
    ]


def test_one_lost_fact_does_not_make_a_missing_section():
    result = check("# A\n`foo-a`\n## B\n`foo-x`\n", "# A\n`foo-a`\n## C\n")
    assert [(f.rule, f.text) for f in result.findings] == [("missing", "foo-x")]


def test_words_kept_without_markup_are_not_missing():
    assert check("Set `API_KEY`.", "API_KEY را تنظیم کنید").findings == []


def test_same_document_has_no_findings():
    text = "# A\nPython 3.12 `foo-x` https://x.io/a\n```bash\nnpm ci\n```\n"
    result = check(text, text)
    assert result.findings == []
    assert result.kept["command"] == (1, 1)


def test_kept_counts():
    result = check("`foo-a` `foo-c` `foo-e`", "`foo-a` `foo-c`")
    assert result.kept["inline"] == (2, 3)


def test_ignore():
    source, text = "```sh\nnpm ci --a1\n```", "```sh\nnpm ci --b2\n```"
    assert check(source, text).errors
    assert check(source, text, ignore=["npm ci"]).findings == []
