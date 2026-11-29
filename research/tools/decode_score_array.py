"""Read-only: decode the 0x40-stride score array across three score screens."""
import os
import struct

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


def f32(v):
    return struct.unpack("<f", struct.pack("<I", v & 0xFFFFFFFF))[0]


names = ("abby_score_screen", "abby_hunted_score", "abby_hunted3_score")
print("=== score array, 0x40 stride from 0x6ED8 ===")
for i in range(8):
    off = 0x6ED8 + i * 0x40
    key = "%06X" % off
    row = []
    for n in names:
        v = load(n).get(key, 0)
        row.append("%s=%g/%g" % (n.replace("abby_", "").replace("_score", ""), f32(v >> 32), f32(v)))
    print("  +%s  %s" % (key, "  ".join(row)))

print("\n=== all f32 pairs in hunted3 matching 368 / 607 ===")
s = load("abby_hunted3_score")
for off, v in sorted(s.items()):
    lo, hi = f32(v), f32(v >> 32)
    tags = []
    for label, t in (("total368", 368.0), ("enc607", 607.0), ("mult1.65", 1.65),
                     ("diff1.5", 1.5), ("map0.2", 0.2), ("mods-0.05", -0.05)):
        if abs(lo - t) < 0.01:
            tags.append("lo=%s" % label)
        if abs(hi - t) < 0.01:
            tags.append("hi=%s" % label)
    if tags:
        print("  +%s %016X  %s" % (off, v, ",".join(tags)))

print("\n=== integer components in hunted3 (0 -> nonzero vs prior screen) ===")
prior = load("abby_hunted_score")
for off, v in sorted(s.items()):
    lo, hi = v & 0xFFFFFFFF, v >> 32
    plo, phi = prior.get(off, 0) & 0xFFFFFFFF, prior.get(off, 0) >> 32
    for label, t in (("kills13", 13), ("damage117", 117), ("headshots5", 5),
                     ("melee?", 0)):
        if lo == t and plo != t:
            print("  +%s %s lo  prior=%d now=%d  %016X" % (off, label, plo, lo, v))
        if hi == t and phi != t:
            print("  +%s %s hi  prior=%d now=%d  %016X" % (off, label, phi, hi, v))
