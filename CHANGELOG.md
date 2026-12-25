# Changelog

## Unreleased

Fixed: some wrong commands and unchecked files passed without a word.

- Everything after `--` was ignored, as in `npm run dev -- --port 3000`.
- Lines of a long command that ends in `\` were skipped when they hold no known word, such as an image tag or
  `-p 80:80`.
- A `$` before a command of an unknown tool did not mark it as a command in `console` and unlabelled blocks.
- ` ```npm ci``` ` on one line, or a block that starts on a list line, made the rest of the file unreadable.
- A command with non-Latin digits, such as `foo==۲.۴`, was only a note.
- The Action checked only the first line of `translations`. It now also warns when it finds no translation.
- UTF-16 files were read as empty text. They are now read, and files that are not text are refused.

## 0.1.0 (2026-12-22)

First release: command line tool and GitHub Action.
