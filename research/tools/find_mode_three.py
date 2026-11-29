"""Read-only: find slots stable per mode but differing across Assault/Hunted/Capture."""
import os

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


ASSAULT = [load(n) for n in ("abby_encounter_live", "abby_wave1_3kills", "abby_6kills_wave2")]
HUNTED = [load(n) for n in ("abby_hunted_live", "abby_hunted2_live")]
CAPTURE = [load("abby_capture_live")]
groups = [ASSAULT, HUNTED, CAPTURE]
names = ["assault", "hunted", "capture"]
offsets = sorted(set().union(*[set(s) for g in groups for s in g]))

print("=== slots constant within each mode group, differing across all 3 ===")
found = 0
for off in offsets:
    vals = []
    ok = True
    for g in groups:
        vv = [s.get(off) for s in g]
        if None in vv or len(set(vv)) != 1:
            ok = False
            break
        vals.append(vv[0])
    if ok and len(set(vals)) == 3:
        found += 1
        print("  +%s  %s" % (off, "  ".join("%s=%016X" % (n, v) for n, v in zip(names, vals))))
print("count=%d" % found)
