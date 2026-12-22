# Contributing

The most useful report is a **false alarm**: a translation that is fine, but polyreadme calls it an
error. Please open an issue with both lines.

Also welcome: a wrong command that it missed, and corrections to the Persian or Italian README. Both were
written with an AI tool and still need a careful read by a native speaker.

```console
$ uv sync
$ uv run pytest
$ uv run ruff check . && uv run ruff format --check . && uv run mypy
```

`scripts/study.py` and `scripts/plant.py` measure changes on a folder of real READMEs.
