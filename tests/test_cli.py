import json
import os
import shutil
import subprocess
import sys
import textwrap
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


@pytest.mark.parametrize("encoding", ["utf-8-sig", "utf-16"])
def test_encodings_that_windows_tools_write(encoding, capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("README.md").write_text("```sh\nnpm ci --v2\n```", encoding)
    Path("README.fa.md").write_text("```sh\nnpm ci --v1\n```")
    assert main([]) == 1


def test_a_file_that_is_not_text_is_refused(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("README.md").write_bytes("```sh\nnpm ci\n```".encode("utf-16-le"))
    Path("README.fa.md").write_text("```sh\nnpm ci\n```")
    with pytest.raises(SystemExit, match="not UTF-8"):
        main([])


def test_github_warns_when_there_is_nothing_to_check(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    Path("README.md").write_text("x")
    assert main(["--format", "github"]) == 0
    assert capsys.readouterr().out.startswith("::warning title=polyreadme::no translations")


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("bash"), reason="needs bash")
@pytest.mark.parametrize("separator", [" ", "\n"])
def test_the_action_checks_every_listed_file(separator, tmp_path):
    root = Path(__file__).parent.parent
    script = textwrap.dedent((root / "action.yml").read_text("utf-8").split("run: |\n")[1])
    (tmp_path / "README.md").write_text("```sh\nnpm ci --v2\n```")
    names = ["README.fa.md", "README.it.md", "README.fr.md"]
    for name in names:
        (tmp_path / name).write_text("```sh\nnpm ci --v1\n```")
    env = {
        "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"],
        "PYTHONPATH": str(root / "src"),
        "GITHUB_STEP_SUMMARY": str(tmp_path / "summary.md"),
        "SOURCE": "README.md",
        "TRANSLATIONS": separator.join(names) + separator,
        "STRICT": "false",
        "FAIL": "true",
    }
    command = ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script]
    done = subprocess.run(command, cwd=tmp_path, env=env, capture_output=True, text=True)
    assert done.returncode == 1
    for name in names:
        assert f"::error file={name}," in done.stdout
