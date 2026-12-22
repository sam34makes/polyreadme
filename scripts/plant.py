"""Plant one known error at a time in real translations and count what is caught.

python scripts/plant.py CORPUS test
"""

import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

from polyreadme import compare, read

root, split = Path(sys.argv[1]), sys.argv[2]
rng = random.Random(7)


def version(text):
    """1.4 becomes 1.3, and 2.0 becomes 2.9."""
    spots = list(re.finditer(r"\d+(?=(?:\.\d+)*(?!\.?\d))(?<=\.\d)", text))
    spot = spots[-1] if spots else None
    return spot and text[: spot.start()] + str((int(spot[0]) - 1) % 10) + text[spot.end() :]


def flag(text):
    spots = re.findall(r" --[a-z][\w-]+", text)
    return spots and text.replace(rng.choice(spots), " --old-option", 1)


def package(text):
    m = re.search(r"\b(?:install|run|add|clone|pull|exec) (?:-\S+ )*([\w@/.:-]{4,})", text)
    return m and text[: m.start(1)] + "old-" + m[1] + text[m.end(1) :]


def drop_word(text):
    words = text.split()
    return len(words) > 2 and " ".join(words[:-1])


PLANTS = {
    "command: older version": ("command", version),
    "command: other flag": ("command", flag),
    "command: other package": ("command", package),
    "command: last word lost": ("command", drop_word),
    "text: older version": ("version", version),
}
caught, planted = defaultdict(int), defaultdict(int)
removed = [0, 0]
for repo in json.loads((root / "index.json").read_text("utf-8")):
    if repo["split"] != split:
        continue
    folder = root / "files" / repo["repo"].replace("/", "__")
    source = read((folder / repo["source"]).read_text("utf-8", "replace"))
    # At most three translations per project, so that no project dominates.
    for t in rng.sample(repo["translations"], min(3, len(repo["translations"]))):
        text = (folder / t["path"]).read_text("utf-8", "replace")
        lines = text.splitlines()
        doc = read(text)
        before = {(f.text, f.expected) for f in compare(source, doc).errors}
        for name, (kind, change) in PLANTS.items():
            keys = {f.key for f in source.facts}
            good = [f for f in doc.of(kind) if f.key in keys and (f.in_block or kind == "version")]
            good = [f for f in good if change(f.text) and f.text in lines[f.line - 1]]
            if not good:
                continue
            fact = rng.choice(good)
            broken = list(lines)
            broken[fact.line - 1] = broken[fact.line - 1].replace(fact.text, change(fact.text), 1)
            after = compare(source, read("\n".join(broken))).errors
            planted[name] += 1
            caught[name] += any((f.text, f.expected) not in before for f in after)
        # Remove a whole section that has at least two facts the source also has.
        sections = [
            s for s in range(1, len(doc.headings))
            if len({f.key for f in doc.facts if f.section == s} & {f.key for f in source.facts}) > 1
        ]  # fmt: skip
        if sections:
            s = rng.choice(sections)
            start, end = doc.headings[s - 1][0], doc.headings[s][0]
            after = compare(source, read("\n".join(lines[: start - 1] + lines[end - 1 :])))
            baseline = compare(source, doc)
            removed[1] += 1
            removed[0] += len(after.findings) > len(baseline.findings) or sum(
                f.rule == "missing-section" for f in after.findings
            ) > sum(f.rule == "missing-section" for f in baseline.findings)
print("| Planted error | Caught |\n|---|---|")
for name in PLANTS:
    print(f"| {name} | {caught[name]}/{planted[name]} |")
print(f"| whole section removed | {removed[0]}/{removed[1]} |")
