"""Decode 8-byte values in the score-global hexdump of an nr_*.txt report."""
import re
import sys

import nr_scan

labels = nr_scan.build_targets()
rev = {}
for h, lab in labels.items():
    rev.setdefault(h, lab)

path = sys.argv[1]
lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
in_dump = False
for line in lines:
    if line.strip().startswith("--- SCORE GLOBAL"):
        in_dump = True
        continue
    if in_dump and line.strip().startswith("Non-zero float"):
        break
    if not in_dump:
        continue
    m = re.match(r"\s*([0-9A-F]{8})\s+((?:[0-9A-F]{2} ){7}[0-9A-F]{2})", line)
    if not m:
        continue
    off = int(m.group(1), 16)
    raw = bytes.fromhex(m.group(2).replace(" ", ""))
    for i in range(0, 8, 8):
        v = int.from_bytes(raw[i:i+8], "little")
        lab = rev.get(v)
        if lab:
            print("+0x%04X  %016X  %s" % (off + i, v, lab))
