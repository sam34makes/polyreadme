"""Run polyreadme over a corpus folder and print or save the findings.

python scripts/study.py CORPUS dev|test|all [out.json]
"""

import json
import sys
from collections import Counter
from pathlib import Path

from polyreadme import compare, read

root, split = Path(sys.argv[1]), sys.argv[2]
index = json.loads((root / "index.json").read_text("utf-8"))
rows, rules = [], Counter()
for repo in index:
    if split not in ("all", repo["split"]):
        continue
    folder = root / "files" / repo["repo"].replace("/", "__")
    source = read((folder / repo["source"]).read_text("utf-8", "replace"), repo["source"])
    for t in repo["translations"]:
        text = (folder / t["path"]).read_text("utf-8", "replace")
        c = compare(source, read(text, t["path"]))
        rules.update((f.rule, f.kind) for f in c.findings)
        rows.append(
            {
                "repo": repo["repo"], "sha": repo["sha"], "path": t["path"], "lang": t["lang"],
                "kept": c.kept, "errors": [vars(f) for f in c.errors],
                "notes": [vars(f) for f in c.findings if not f.is_error],
            }
        )  # fmt: skip
print(len(rows), "translations of", len({r["repo"] for r in rows}), "repos;",
      sum(bool(r["errors"]) for r in rows), "with errors")  # fmt: skip
print(*rules.most_common(), sep="\n")
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps(rows, ensure_ascii=False, indent=1), "utf-8")
