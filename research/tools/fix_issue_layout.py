"""Normalize issue-body encoding and planned-status layout; write per-issue files."""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\tmp"
OUTDIR = os.path.join(HERE, "fixed_issue_bodies")
os.makedirs(OUTDIR, exist_ok=True)

ENCODING = [
    ("├é┬╖", "·"),
    ("┬╖", "·"),
    ("├óΓé¼ΓÇ¥", "—"),
    ("├óΓÇáΓÇÖ", "→"),
    ("ΓåÆ", "→"),
    ("ΓÇö", "—"),
    ("â€”", "—"),
    ("â†’", "→"),
    ("Â·", "·"),
]

LAYOUT = [
    (
        "> **Plan update (2026-11-30):** `` is removed from the planned presence line.",
        "> **Plan update (2026-11-30):** `· {score}` is removed from the planned presence line.",
    ),
    ("`Fighting {Boss} · `", "`Fighting {Boss}`"),
    ("`{location} · {mode} · `", "`{location} · {mode}`"),
    ("`jackson · holdout · 1,240 pts`", "`jackson · holdout`"),
    ("`jackson · capture · 1,240 pts`", "`jackson · capture`"),
    ("`jackson · hunted · 1,240 pts`", "`jackson · hunted`"),
    ("`jackson · assault · 1,240 pts`", "`jackson · assault`"),
    (
        "Kills and `Fighting {Boss}` are removed.",
        "Kills are removed; `Fighting {Boss}` is allowed only from confirmed map→boss lookups (#40).",
    ),
]


def fix(body):
    body = body.replace("\r\n", "\n")
    for old, new in ENCODING:
        body = body.replace(old, new)
    for old, new in LAYOUT:
        body = body.replace(old, new)
    return body


issues = json.load(open(os.path.join(HERE, "all_issues.json"), encoding="utf-8-sig"))
changed = []
for issue in issues:
    original = (issue.get("body") or "").replace("\r\n", "\n")
    fixed = fix(original)
    if fixed != original:
        changed.append(issue["number"])
        with open(os.path.join(OUTDIR, f"issue{issue['number']}.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(fixed)

print("changed issues:", ", ".join("#" + str(n) for n in changed))
print("count:", len(changed))
