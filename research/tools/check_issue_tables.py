"""Read-only structural audit of markdown tables in all GitHub issue bodies."""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\tmp"
PATH = os.path.join(HERE, "all_issues.json")

SEP = re.compile(r"^:?-{3,}:?$")


def cells(line):
    s = line.strip()
    if not s.startswith("|"):
        return None
    # protect escaped pipes
    s = s.replace(r"\|", "\x00")
    parts = s.split("|")
    # leading and trailing pipes produce empty edge cells
    if parts and parts[0].strip() == "":
        parts = parts[1:]
    if parts and parts[-1].strip() == "":
        parts = parts[:-1]
    return [p.replace("\x00", r"\|").strip() for p in parts]


def is_sep(row):
    return all(SEP.match(c) for c in row) and len(row) > 0


issues = json.load(open(PATH, encoding="utf-8-sig"))
problems = []
table_count = 0

for issue in issues:
    body = issue.get("body") or ""
    lines = body.replace("\r\n", "\n").split("\n")
    blocks = []
    cur = []
    for i, line in enumerate(lines, 1):
        row = cells(line)
        if row is not None:
            cur.append((i, row))
        else:
            if cur:
                blocks.append(cur)
                cur = []
    if cur:
        blocks.append(cur)

    for block in blocks:
        table_count += 1
        header_no, header = block[0]
        errs = []
        if len(block) < 2 or not is_sep(block[1][1]):
            errs.append(f"line {block[0][0]}: table has no valid separator row")
            sep_idx = None
        else:
            sep_idx = 1
        counts = [len(row) for _, row in block]
        if len(set(counts)) > 1:
            detail = ", ".join(
                f"L{no}:{len(row)}" for no, row in block if len(row) != len(header)
            )
            errs.append(
                f"column count mismatch (header={len(header)} cols at L{header_no}; {detail})"
            )
        if sep_idx is not None:
            sep = block[sep_idx][1]
            if len(sep) != len(header):
                errs.append(
                    f"separator has {len(sep)} cols but header has {len(header)}"
                )
            # Alignment colons are optional; not an error.
        if errs:
            problems.append(
                {
                    "number": issue["number"],
                    "title": issue["title"],
                    "first_line": header_no,
                    "header": header,
                    "errors": errs,
                    "block": block,
                }
            )

print(f"issues={len(issues)} tables={table_count} problems={len(problems)}")
for p in problems:
    print(f"\n### #{p['number']} {p['title']}  (table starts L{p['first_line']})")
    print("HEADER:", p["header"])
    for e in p["errors"]:
        print("  -", e)
    for no, row in p["block"][:12]:
        print(f"    L{no} [{len(row)}] {row}")
