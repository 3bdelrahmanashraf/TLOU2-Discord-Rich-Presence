"""Read-only: print +0xF230/+0xF238 raw pairs across every region dump."""
import glob
import os
import re

HERE = r"G:\The Last of Us - Part II Remastered\discord-rpc\tlou2-diag"
LINE = re.compile(r"^\+([0-9A-F]{6}) ([0-9A-F]{16})")
KEYS = (0x40, 0xB238, 0xF230, 0xF238)

rows = []
for path in sorted(glob.glob(os.path.join(HERE, "region_*.txt"))):
    vals = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = LINE.match(line.rstrip())
        if m:
            vals[int(m.group(1), 16)] = m.group(2)
    rows.append((os.path.basename(path), vals))

print("dumps=%d" % len(rows))
for name, vals in rows:
    print("%-52s B238=%s op=%s F230=%s F238=%s" % (
        name,
        vals.get(0xB238, "--"),
        vals.get(0x40, "--"),
        vals.get(0xF230, "--"),
        vals.get(0xF238, "--"),
    ))
