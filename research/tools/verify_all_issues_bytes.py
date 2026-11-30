import json
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = "3bdelrahmanashraf/TLOU2-Discord-Rich-Presence"
BAD = ("├", "┬", "Γ", "Ã", "Â", "â€", "â")
SEP = re.compile(r"^:?-{3,}:?$")


def cells(line):
    s = line.strip()
    if not s.startswith("|"):
        return None
    s = s.replace(r"\|", "\x00")
    parts = s.split("|")
    if parts and parts[0].strip() == "":
        parts = parts[1:]
    if parts and parts[-1].strip() == "":
        parts = parts[:-1]
    return [p.replace("\x00", r"\|").strip() for p in parts]


p = subprocess.run(
    ["gh", "issue", "list", "--repo", REPO, "--state", "all", "--limit", "200",
     "--json", "number,title,body"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
issues = json.loads(p.stdout.decode("utf-8", errors="replace"))
mojibake = []
empty_banner = []
table_problems = []
tables = 0
for issue in issues:
    lines = (issue.get("body") or "").replace("\r\n", "\n").split("\n")
    for i, line in enumerate(lines, 1):
        if any(b in line for b in BAD):
            mojibake.append((issue["number"], i, line))
        if "`` is removed from the planned presence line" in line:
            empty_banner.append((issue["number"], i, line))
    cur = []
    blocks = []
    for i, line in enumerate(lines, 1):
        row = cells(line)
        if row is not None:
            cur.append((i, row))
        elif cur:
            blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    for block in blocks:
        tables += 1
        n = len(block[0][1])
        if any(len(row) != n for _, row in block):
            table_problems.append((issue["number"], block[0][0], "column mismatch"))
        if len(block) < 2 or not all(SEP.match(c) for c in block[1][1]):
            table_problems.append((issue["number"], block[0][0], "bad separator"))

print("issues=%d tables=%d" % (len(issues), tables))
print("mojibake=%d" % len(mojibake))
for n, i, line in mojibake[:20]:
    print("  #%d L%d %s" % (n, i, line))
print("empty-banner-code=%d" % len(empty_banner))
for n, i, line in empty_banner[:20]:
    print("  #%d L%d %s" % (n, i, line))
print("table-problems=%d" % len(table_problems))
for x in table_problems[:20]:
    print("  ", x)
