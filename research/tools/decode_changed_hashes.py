"""Read-only: decode hashes that change between Assault and Hunted encounters."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    out = {}
    with open(os.path.join(HERE, "region_%s.txt" % name), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if len(line) > 8 and line[0] == "+" and line[7] == " ":
                parts = line[8:].split()
                if parts:
                    out[line[1:7]] = int(parts[0], 16)
    return out


a = load("abby_encounter_live")
b = load("abby_hunted_live")
targets = set()
where = {}
for off in set(a) | set(b):
    av, bv = a.get(off, 0), b.get(off, 0)
    if av != bv:
        for v in (av, bv):
            if v > 0xFFFFFFFF:  # likely hash, not counters
                targets.add(v)
                where.setdefault(v, []).append(off)

print("changed hash-like values=%d" % len(targets))

sources = []
for fn in ("akane_strings.txt", "global_abby.txt", "global_ellie.txt", "nr_ellie.txt"):
    p = os.path.join(HERE, fn)
    if os.path.exists(p):
        sources.append(p)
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
            if h in targets:
                hits.setdefault(h, (s, os.path.basename(path)))

for h, (s, src) in sorted(hits.items(), key=lambda x: str(x[1][0])):
    print("  %016X  %-60r  offsets=%s  [%s]" % (
        h, s, ",".join("+%s" % o for o in where[h][:8]), src))
print("strings_tried=%d decoded=%d" % (len(seen), len(hits)))
