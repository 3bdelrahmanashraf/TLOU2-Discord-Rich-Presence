"""Read-only: decode boss-specific hash values against game strings."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    out = {}
    for x in open(os.path.join(HERE, "region_%s.txt" % name), encoding="utf-8", errors="replace"):
        if len(x) > 8 and x[0] == "+" and x[7] == " ":
            q = x[8:].split()
            if q:
                out[x[1:7]] = q[0]
    return out


a = load("abby_assault2_score")
b = load("abby_boss_theater_live")

targets = {}
where = {}
for off in sorted(set(a) | set(b)):
    va, vb = a.get(off), b.get(off)
    if va == vb or vb is None:
        continue
    try:
        x, y = int(va, 16), int(vb, 16)
    except ValueError:
        continue
    if y > 0xFFFFFFFF and max(y & 0xFFFFFFFF, y >> 32) > 255:
        targets[y] = off
        where.setdefault(y, []).append(off)
        if x > 0xFFFFFFFF:
            targets[x] = off
            where.setdefault(x, []).append(off)

print("hash-like values=%d" % len(targets))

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
            if h in targets:
                hits.setdefault(h, (s, os.path.basename(path)))

for h, (s, src) in sorted(hits.items(), key=lambda kv: str(kv[1][0])):
    print("  %016X  %-60r offsets=%s [%s]" % (
        h, s, ",".join("+%s" % o for o in where[h][:8]), src))
print("strings_tried=%d decoded=%d" % (len(seen), len(hits)))
