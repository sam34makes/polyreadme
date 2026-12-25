# polyreadme

**Your translated README still tells people to run last year's commands.**

[فارسی](README.fa.md) · [Italiano](README.it.md)

LLMs made it easy to publish a README in 20 languages. Nobody checks them afterwards. The English
one gets a new install command, a new minimum version and a security section, and the translations
quietly keep the old ones.

polyreadme compares each translation with its source and reports the **facts** that differ:
commands, versions, links, code and whole sections. It doesn't judge the wording, calls no model,
needs no API key and has no dependencies.

```console
$ pip install git+https://github.com/sam34makes/polyreadme
$ polyreadme
README.fa.md: 4 errors
  keeps 1/4 commands, 0/1 versions, 1/2 links, 1/2 inline code
      8  error  command differs: `pip install lamp-cli==1.9`, but README.md:8 says `pip install lamp-cli==2.4`
      9  error  command differs: `export LAMP_API="your-key"`, but README.md:9 says `export LAMP_API_KEY="your-key"`
     16  error  command differs: `lamp run --color warm`, but README.md:16 says `lamp run --color warm --timeout 30`
      3  error  version differs: `Python 3.8`, but README.md:3 says `Python 3.12`
      -  note   section "Security" (README.md:21) seems to be missing
```

That is the [example](tests/example) in this repository. The Persian file says `۳.۸`: digits in any
script are understood.

## Use it on GitHub

```yaml
# .github/workflows/translations.yml
name: Translations
on: [pull_request]
permissions:
  contents: read
jobs:
  polyreadme:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: sam34makes/polyreadme@v0.1.0
        with:
          fail: false   # remove this line to make errors block the pull request
```

Errors appear next to the lines in the pull request, and a table goes to the job summary. Start with
`fail: false`: a project with old translations will have some catching up to do.

## Use it on your computer

```console
$ polyreadme                              # README.md and every translation near it
$ polyreadme docs/guide.md docs/guide.fr.md
$ polyreadme --all --format json
$ polyreadme --ignore 'example\.com'      # skip facts that match, can be repeated
```

It finds `README.fa.md`, `README_zh-CN.md`, `docs/README.it.md`, `i18n/de/README.md` and similar.
The exit code is 1 when there are errors, and 0 otherwise. `--strict` also fails on notes.

If you translate with an LLM, run it on the result before you commit.

## Errors and notes

- **Error:** a command in a code block, or a version, differs from the one in the same place in the
  source. Someone who follows the translation does something the source no longer says.
- **Note:** something is missing, extra, or differs where it matters less, such as a link.

What a translator should change is left alone: comments, `your-branch-name`, `<your name>`, quoted
words, `/en/` to `/fr/` in links, `guide-en.md` to `guide-fr.md`, badges and contributor lists.

## How well does it work?

I tested version 0.1.0 on 80 public projects that I hadn't used while building it, with 361
translations. Later versions read more commands, and this test hasn't been repeated with them.

- **It finds planted errors.** I put one wrong command or version at a time into real translations. It
  reported 343 of 366 (94%).
- **About half of its alerts are real problems.** It raised 20 different errors. An independent AI judge
  called 11 real, 6 harmless and 3 mismatched. So read each alert before you fix it.
- **9 of the 80 projects** had a translation that contradicts its own English README. In
  [one](https://github.com/Zfinix/eleven/tree/86779a6964e8c7f7ac350da19423987e2be341be), all 18
  translations still give an old address for the install script.

The [results](results/RESULTS.md) list every alert with links, and the two earlier tests that went worse.

## What it does not do

- It doesn't check whether the translation is good, or whether it says the opposite of the source.
- It assumes that the source is right. Sometimes the translation is the correct one.
- It compares facts by their place in the file. If a translation was reordered, a wrong command can
  become a note instead of an error.
- It doesn't open links, and it doesn't compare relative ones.
- It reads code between ` ``` ` or `~~~` lines. Code that is only indented, or inside `<pre>`, is not
  checked.
- It checks versions with a dot next to a capitalised name, such as `Python 3.12`. It skips `Node 18`,
  `node 18.2`, "Python version 3.12" and versions at the end of a table cell.
- A command that was rewritten beyond recognition is reported as one missing and one extra note.

## Related work

- [Adejumo et al.](https://arxiv.org/abs/2508.02497) translated 50 READMEs into German with two LLMs.
  They found errors in URLs in 14% and 32% of them, and in code in 2% and 18%. In large projects, the
  English README got a median of 8.5 commits in six months, and its translations got 0.
- [readme-i18n-sentinel](https://github.com/sugurutakahashi-1234/readme-i18n-sentinel) checks that a
  translation has the same sections, line positions and line count, and with an option that code blocks
  are identical. Use it if you want translations that match line by line.
- [Co-op Translator](https://github.com/Azure/co-op-translator) translates Markdown with an LLM service
  and stores a hash of the source, so it can say which of its translations are stale. polyreadme needs no
  stored state, so it also works on translations made by hand or with another tool.

## About

Made by [Amir Hashemi](https://github.com/sam34makes), a medical student in Naples who reads READMEs
in Persian, English and Italian, with AI coding tools. MIT licence. See
[CONTRIBUTING.md](CONTRIBUTING.md): reports of false alarms are the most useful contribution.
