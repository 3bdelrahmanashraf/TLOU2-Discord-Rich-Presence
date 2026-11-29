"""Read-only: decode the three +0x1540 hashes against game strings."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))
TARGETS = {
    0x4BADAE4504FDE494: "assault +0x1540",
    0x33EFFA17D5E4C196: "hunted +0x1540",
    0x8AFC05E9A3173B08: "capture +0x1540",
}

sources = [os.path.join(HERE, f) for f in
           ("akane_strings.txt", "global_abby.txt", "global_ellie.txt", "nr_ellie.txt")]
sources.append(r"G:\The Last of Us - Part II Remastered\build\pc\main\paks.txt")
seen = set()
hits = {}
for path in sources:
    try:
        data = open(path, "rb").read()
    except OSError:
        continue
    for mm in re.finditer(rb"[A-Za-z0-9_./\\ -]{3,120}", data):
        raw = mm.group().strip()
        for s in (raw, raw.lower(), raw.upper()):
            if s in seen:
                continue
            seen.add(s)
            h = nr_scan.fnv1a(s)
            if h in TARGETS:
                hits.setdefault(h, (s, os.path.basename(path)))

for h, label in TARGETS.items():
    print("%016X %-20s -> %s" % (h, label, hits.get(h, "UNDECODED")))
print("tried=%d" % len(seen))

# also try mode-name variants
modes = ["assault", "hunted", "capture", "holdout", "boss", "survival", "siege"]
for m in modes:
    for prefix in ("", "t2r-", "t2-", "rogue-", "mode-", "encounter-"):
        for suffix in ("", "-mode", "-encounter", "-run", "-ui"):
            s = (prefix + m + suffix).encode()
            if nr_scan.fnv1a(s) in TARGETS:
                print("  variant %r" % s)
