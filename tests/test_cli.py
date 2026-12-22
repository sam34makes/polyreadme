import json
from pathlib import Path

import pytest

from polyreadme.cli import main
from polyreadme.discover import find_translations, translation_language

EXAMPLE = Path(__file__).parent / "example"


@pytest.mark.parametrize(
    "path,language",
    [
        ("README.fa.md", "fa"),
        ("README_zh-CN.md", "zh-CN"),
        ("README-pt_BR.md", "pt_BR"),
        ("docs/es/README.md", "es"),
        ("i18n/it.md", "it"),
        ("README.md", ""),
        ("README.dev.md", ""),
        ("docs/README.md", ""),
        ("docs/it.md", ""),
        ("CONTRIBUTING.fr.md", ""),
    ],
)
def test_language(path, language):
    assert translation_language(Path(path)) == language


def test_find(tmp_path):
    good = ["README.fa.md", "docs/README.it.md", "docs/i18n/de/README.md"]
    bad = [
        "README.md",
        "packages/a/README.fr.md",
        "node_modules/x/README.es.md",
        "docs/a.md",
        ".cache/README.ja.md",
    ]
    for name in good + bad:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("x")
    found = find_translations(tmp_path / "README.md")
    assert sorted(p.relative_to(tmp_path).as_posix() for p in found) == sorted(good)


def test_example(capsys, monkeypatch):
    monkeypatch.chdir(EXAMPLE)
    assert main([]) == 1
    out = capsys.readouterr().out
    assert "4 errors" in out
    assert "`pip install lamp-cli==1.9`, but README.md:8 says `pip install lamp-cli==2.4`" in out
    assert "`export LAMP_API=" in out
    assert "`Python 3.8`, but README.md:3 says `Python 3.12`" in out
    assert "`lamp run --color warm`, but" in out
    assert "nam-e-shoma" not in out
    assert 'section "Security" (README.md:21) seems to be missing' in out


def test_formats(capsys, monkeypatch):
    monkeypatch.chdir(EXAMPLE)
    assert main(["--format", "json", "--exit-zero"]) == 0
    [result] = json.loads(capsys.readouterr().out)
    assert result["errors"] == 4
    assert result["kept"]["link"] == {"kept": 1, "total": 2}
    main(["--format", "github"])
    out = capsys.readouterr().out
    assert "::error file=README.fa.md,line=8,title=polyreadme::command differs" in out
    main(["--format", "md"])
    assert "| README.fa.md | 4 |" in capsys.readouterr().out


def test_annotations_cannot_be_injected(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("README.md").write_text("```bash\nnpm run a%0A::error::x\n```")
    Path("README.fa.md").write_text("```bash\nnpm run b%0A::error::x\n```")
    main(["--format", "github"])
    lines = capsys.readouterr().out.splitlines()
    assert "%250A" in lines[0]
    assert sum(line.startswith("::") for line in lines) == 1


def test_exit_codes(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("README.md").write_text("`foo-a` `foo-c`")
    assert main([]) == 0
    Path("README.fa.md").write_text("`foo-a`")
    assert main([]) == 0
    assert main(["--strict"]) == 1
    assert main(["--strict", "--ignore", "foo-c"]) == 0
    with pytest.raises(SystemExit, match="cannot read"):
        main(["nope.md"])
    with pytest.raises(SystemExit):
        main(["--ignore", "("])
