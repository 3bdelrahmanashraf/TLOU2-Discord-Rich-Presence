"""Read-only: decode the per-map hash at +0xB238 for all six maps."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))

MAPS = {
    "jackson": 0xEBF58F494A7501A6,
    "hospital": 0xB54C5D3E3853F133,
    "logging_camp": 0xECC71E9F8DA61CF0,
    "streets": 0x29EF30DB2D305A17,
    "shipping_yard": 0x3DEE6CB26FC774FF,
    "theater": 0x728547A3A517790D,
}
TARGETS = {v: k for k, v in MAPS.items()}

# 1. Try the user's exact names with common casing / separator / prefix variants.
names = [
    "jackson", "hospital", "logging camp", "logging-camp", "logging_camp",
    "streets", "street", "shipping yard", "shipping-yard", "shipping_yard",
    "theater", "theatre",
]
variants = set()
for n in names:
    for v in (n, n.lower(), n.upper(), n.title(), n.replace(" ", ""),
              n.replace(" ", "-"), n.replace(" ", "_")):
        variants.add(v)
        for p in ("", "t2r-", "t2r_", "t2", "nr-", "map-", "level-", "encounter-", "tlou2-"):
            variants.add(p + v)
            for s in ("", "-hub", "-map", "-level", "-encounter", "-area", "-run", "-t2r"):
                variants.add(p + v + s)
for s in sorted(variants):
    h = nr_scan.fnv1a(s.encode())
    if h in TARGETS:
        print("VARIANT %-24s -> %s" % (s, TARGETS[h]))

# 2. Brute-force the game's own strings.
sources = [os.path.join(HERE, f) for f in
           ("akane_strings.txt", "global_abby.txt", "global_ellie.txt", "nr_ellie.txt",
            "region_abby_boss_theater_live.txt", "nr_ellie_start.txt")]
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

print("\n=== decoded from game strings ===")
for h, label in TARGETS.items():
    print("%016X %-16s -> %s" % (h, label, hits.get(h, "UNDECODED")))
print("strings_tried=%d decoded=%d" % (len(seen), len(hits)))
