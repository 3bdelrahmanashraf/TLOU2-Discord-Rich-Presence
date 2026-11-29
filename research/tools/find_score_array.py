"""Read-only: find all qwords encoding a plausible score pair (total, total*multiplier)."""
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


for name in ("abby_score_screen", "abby_hunted_score"):
    s = load(name)
    print("=== %s ===" % name)
    hits = []
    for off, v in sorted(s.items()):
        lo, hi = f32(v), f32(v >> 32)
        if lo >= 1 and hi >= 1 and lo <= 100000 and hi <= 100000:
            ratio = lo / hi
            if 1.0 <= ratio <= 5.0 and abs(ratio - round(ratio, 2)) < 1e-3:
                hits.append((off, v, hi, lo, ratio))
    for off, v, hi, lo, ratio in hits:
        print("  +%s %016X  total=%g encounter_total=%g  mult=%.2f" % (off, v, hi, lo, ratio))
    print("  hits=%d\n" % len(hits))
