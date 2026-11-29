"""Read-only analysis of captured region dumps: decode changed slots and find mode hashes."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    out = {}
    with open(os.path.join(HERE, "region_%s.txt" % name), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if len(line) > 8 and line[0] == "+" and line[7] == " ":
                off = line[1:7]
                rest = line[8:].strip()
                out[off] = rest.split()[0] if rest else "0"
    return out


def describe(off, value):
    v = int(value, 16)
    lo, hi = v & 0xFFFFFFFF, v >> 32
    d = struct.unpack("<d", struct.pack("<Q", v))[0]
    f = struct.unpack("<f", struct.pack("<I", lo))[0]
    return "lo=%d hi=%d double=%.4g float_lo=%.4g" % (lo, hi, d, f)


a = load("abby_encounter_live")
b = load("abby_wave1_3kills")
print("=== live -> wave1 (3 kills) decoded ===")
for off in sorted(set(a) | set(b)):
    if a.get(off) != b.get(off):
        print("+%s  %s -> %s  |  %s" % (off, a.get(off), b.get(off), describe(off, b.get(off, "0"))))

names = [
    "t2r-hunted", "t2r-assault", "t2r-capture", "t2r-holdout", "t2r-boss",
    "t2r-survival", "t2r-siege", "hunted", "assault", "capture", "holdout",
    "boss", "survival", "siege",
]
hashes = {"%016X" % nr_scan.fnv1a(n.encode()): n for n in names}

print("\n=== mode hash locations ===")
for label in ("abby_encounter_live", "abby_wave1_3kills", "abby_encounter_ready", "region_abby_start"):
    fname = label if label.startswith("region_") else "region_" + label
    path = os.path.join(HERE, fname)
    if not os.path.exists(path):
        path = os.path.join(HERE, "region_%s.txt" % label)
    if not os.path.exists(path):
        continue
    found = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.startswith("+"):
                continue
            parts = line.split()
            if len(parts) >= 2 and parts[1] in hashes:
                found.append("+%s=%s" % (parts[0][1:], hashes[parts[1]]))
    print("%-24s %s" % (label, " ".join(found)))
