import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\tmp"
issues = json.load(open(os.path.join(HERE, "all_issues.json"), encoding="utf-8-sig"))

PAT = [
    ("empty-code", re.compile(r"``")),
    ("pts", re.compile(r"pts", re.I)),
    ("score-line", re.compile(r"score", re.I)),
    ("boss-trailing-dot", re.compile(r"\{Boss\}\s*·\s*`")),
    ("dot-trailing", re.compile(r"·\s*`")),
]

for issue in issues:
    hits = []
    for i, line in enumerate((issue.get("body") or "").replace("\r\n", "\n").split("\n"), 1):
        labels = [name for name, rx in PAT if rx.search(line)]
        if labels:
            hits.append((i, labels, line))
    if hits:
        print(f"\n#{issue['number']} {issue['title']}")
        for i, labels, line in hits:
            print(f"  L{i} [{','.join(labels)}] {line}")
