"""Dump every markdown table from every issue body to a UTF-8 report."""
import json
import os
import re
import sys

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag\tmp"
SRC = os.path.join(HERE, "all_issues.json")
OUT = os.path.join(HERE, "all_tables_report.txt")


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


issues = json.load(open(SRC, encoding="utf-8-sig"))
with open(OUT, "w", encoding="utf-8") as f:
    for issue in issues:
        body = (issue.get("body") or "").replace("\r\n", "\n")
        lines = body.split("\n")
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
        if not blocks:
            continue
        f.write(f"\n{'='*100}\n#{issue['number']} {issue['title']}\n{'='*100}\n")
        for bi, block in enumerate(blocks, 1):
            f.write(f"\n--- table {bi} (L{block[0][0]}-{block[-1][0]}) ---\n")
            for no, row in block:
                f.write(f"L{no}: " + " | ".join(row) + "\n")
print("wrote", OUT)
