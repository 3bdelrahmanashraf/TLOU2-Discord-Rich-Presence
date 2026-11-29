"""Read-only diff: Abby assault encounter start vs hunted encounter start."""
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


a = load("abby_encounter_live")
b = load("abby_hunted_live")
changes = [(k, a.get(k, 0), b.get(k, 0)) for k in sorted(set(a) | set(b))
           if a.get(k) != b.get(k)]
print("changed=%d" % len(changes))
for off, x, y in changes[:100]:
    d = struct.unpack("<d", struct.pack("<Q", y))[0]
    print("+%s %016X -> %016X  lo=%d hi=%d dbl=%g" % (
        off, x, y, y & 0xFFFFFFFF, y >> 32, d if d == d and abs(d) < 1e12 else 0
    ))
