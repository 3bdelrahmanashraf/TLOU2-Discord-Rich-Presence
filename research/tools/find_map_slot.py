"""Read-only: find a slot that identifies the current encounter map.

Ground truth from the user (run order):
  1 Jackson      Assault
  2 Hospital     Hunted
  3 Logging Camp Hunted
  4 Streets      Capture
  5 Shipping yard Assault
  6 Theater      Boss
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))

GROUPS = {
    "jackson": ("abby_encounter_live", "abby_encounter_ready", "abby_wave1_3kills",
                "abby_6kills_wave2", "abby_complete_paused", "abby_score_screen"),
    "hospital": ("abby_hunted_live", "abby_hunted_score"),
    "logging_camp": ("abby_hunted2_live", "abby_hunted3_score"),
    "streets": ("abby_capture_live", "abby_capture_score"),
    "shipping_yard": ("abby_assault2_live", "abby_assault2_wave1_6kills", "abby_assault2_score"),
    "theater": ("abby_boss_theater_live",),
}


def load(name):
    out = {}
    p = os.path.join(HERE, "region_%s.txt" % name)
    if not os.path.exists(p):
        return out
    for x in open(p, encoding="utf-8", errors="replace"):
        if len(x) > 8 and x[0] == "+" and x[7] == " ":
            q = x[8:].split()
            if q:
                out[x[1:7]] = int(q[0], 16)
    return out


snaps = {g: [load(n) for n in names] for g, names in GROUPS.items()}
offsets = sorted(set().union(*[set(s) for gs in snaps.values() for s in gs]))

print("=== slots CONSTANT within every map group, DISTINCT across all 6 maps ===")
found = []
for off in offsets:
    vals = []
    ok = True
    for g, ss in snaps.items():
        vv = [s.get(off) for s in ss]
        if None in vv or len(set(vv)) != 1:
            ok = False
            break
        vals.append(vv[0])
    if ok and len(set(vals)) == 6:
        found.append((off, vals))
for off, vals in found:
    print("  +%s  %s" % (off, "  ".join("%s=%016X" % (g, v)
                                       for g, v in zip(GROUPS, vals))))

print("\n=== slots using live snapshots only, DISTINCT across all 6 maps ===")
live = {g: load(GROUPS[g][0]) for g in GROUPS}
live_found = []
for off in offsets:
    vals = [s.get(off) for s in live.values()]
    if None in vals or len(set(vals)) != 6:
        continue
    # ignore tiny progress counters whose values are just 0..5
    if all(v < 256 for v in vals):
        continue
    live_found.append((off, vals))
for off, vals in live_found:
    print("  +%s  %s" % (off, "  ".join("%s=%016X" % (g, v)
                                       for g, v in zip(GROUPS, vals))))

print("\n=== decode distinct hash values against game strings ===")
targets = {}
for off, vals in live_found:
    for v in vals:
        if v > 0xFFFFFFFF:
            targets.setdefault(v, []).append(off)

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

for h, offs in sorted(targets.items()):
    print("  %016X  offsets=%s -> %s" % (h, ",".join("+%s" % o for o in offs[:6]),
                                         hits.get(h, "UNDECODED")))
print("strings_tried=%d decoded=%d" % (len(seen), len(hits)))
