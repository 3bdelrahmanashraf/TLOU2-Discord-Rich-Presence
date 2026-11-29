"""Read-only: hunt for a real cumulative kill slot after 3 and 6 kills."""
import os
import struct
import sys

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


snap = {
    "live": load("abby_encounter_live"),
    "k3": load("abby_wave1_3kills"),
    "k6": load("abby_6kills_wave2"),
}

for off in ("0004A8", "0004B0"):
    print("double %s: " % off + "  ".join(
        "%s=%g" % (k, struct.unpack("<d", struct.pack("<Q", snap[k][off]))[0])
        for k in snap if off in snap[k]
    ))

print("\nslots where low dword == 6 at k6 but not k3:")
for off in sorted(snap["k6"]):
    lo6 = snap["k6"][off] & 0xFFFFFFFF
    lo3 = snap["k3"].get(off, 0) & 0xFFFFFFFF
    if lo6 == 6 and lo3 != 6:
        print("  +%s  live=%#x k3=%#x k6=%#x" % (
            off, snap["live"].get(off, 0), snap["k3"].get(off, 0), snap["k6"][off]
        ))

print("\nslots where exact qword == 6 at k6:")
for off in sorted(snap["k6"]):
    if snap["k6"][off] == 6:
        print("  +%s  live=%#x k3=%#x" % (
            off, snap["live"].get(off, 0), snap["k3"].get(off, 0)
        ))

print("\nall changed slots with packed dwords (hi,lo):")
for off in sorted(snap["k6"]):
    vals = [s.get(off) for s in (snap["live"], snap["k3"], snap["k6"])]
    if None in vals or len(set(vals)) == 1:
        continue
    a, b, c = vals
    la, lb, lc = a & 0xFFFFFFFF, b & 0xFFFFFFFF, c & 0xFFFFFFFF
    ha, hb, hc = a >> 32, b >> 32, c >> 32
    if all(x < 1000 for x in (la, lb, lc, ha, hb, hc)):
        print("  +%s live=(%d,%d) k3=(%d,%d) k6=(%d,%d)" % (
            off, ha, la, hb, lb, hc, lc
        ))
