"""Read-only: find any slot whose hash follows the user-reported active mode."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))

MODES = {}
for n in ("t2r-assault", "t2r-hunted", "t2r-capture", "t2r-holdout", "t2r-boss",
          "t2r-survival", "t2r-siege", "assault", "hunted", "capture",
          "holdout", "boss", "survival", "siege"):
    MODES["%016X" % nr_scan.fnv1a(n.encode())] = n


def load(name):
    out = {}
    with open(os.path.join(HERE, "region_%s.txt" % name), encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if len(line) > 8 and line[0] == "+" and line[7] == " ":
                parts = line[8:].split()
                if parts:
                    out[line[1:7]] = parts[0]
    return out


snaps = {
    "assault": load("abby_encounter_live"),
    "assault_end": load("abby_score_screen"),
    "hunted1": load("abby_hunted_live"),
    "hunted1_end": load("abby_hunted_score"),
    "hunted2": load("abby_hunted2_live"),
    "hunted2_end": load("abby_hunted3_score"),
}

all_offsets = sorted(set().union(*[set(s) for s in snaps.values()]))
print("=== slots holding a mode hash in ANY snapshot ===")
hits = {}
for off in all_offsets:
    vals = {}
    for label, s in snaps.items():
        v = s.get(off)
        if v and v in MODES:
            vals[label] = MODES[v]
    if vals:
        hits[off] = vals
for off, vals in sorted(hits.items()):
    seq = " ".join("%s=%s" % (k, v) for k, v in vals.items())
    print("  +%s  %s" % (off, seq))

print("\n=== slots whose value CHANGES between assault and hunted live ===")
a, b = snaps["assault"], snaps["hunted1"]
changed = [(off, a.get(off, "-"), b.get(off, "-")) for off in all_offsets
           if a.get(off) != b.get(off)]
print("count=%d" % len(changed))
for off, va, vb in changed[:120]:
    ta = MODES.get(va, "")
    tb = MODES.get(vb, "")
    if ta or tb:
        print("  +%s  assault=%s(%s)  hunted=%s(%s)" % (off, va, ta, vb, tb))
