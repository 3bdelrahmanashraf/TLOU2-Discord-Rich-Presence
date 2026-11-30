import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\tmp"
issues = json.load(open(os.path.join(HERE, "all_issues.json"), encoding="utf-8-sig"))
BAD = ("├", "┬", "Γ", "Ã", "Â", "â€", "â", "Ã©")

for issue in issues:
    for i, line in enumerate((issue.get("body") or "").replace("\r\n", "\n").split("\n"), 1):
        if any(b in line for b in BAD):
            print(f"#{issue['number']} L{i}: {line}")
