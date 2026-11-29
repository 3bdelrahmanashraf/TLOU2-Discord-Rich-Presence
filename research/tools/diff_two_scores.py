"""Read-only: diff Assault score vs Hunted score for two-state validation."""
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


a = load("abby_score_screen")   # Assault: melee7 total9 score426 enc1065 mult2.50
b = load("abby_hunted_score")   # Hunted:  melee2 total7 score311 enc528  mult1.70 diff1.50 map+0.20

print("=== slots changing Assault->Hunted matching Hunted melee=2 / Assault melee=7 ===")
for off in sorted(b):
    la, lb = a.get(off, 0) & 0xFFFFFFFF, b[off] & 0xFFFFFFFF
    ha, hb = a.get(off, 0) >> 32, b[off] >> 32
    if (la, lb) == (7, 2) or (ha, hb) == (7, 2):
        print("  +%s  A=%016X H=%016X" % (off, a.get(off, 0), b[off]))

print("\n=== slots changing Assault->Hunted matching total kills 9 -> 7 ===")
for off in sorted(b):
    la, lb = a.get(off, 0) & 0xFFFFFFFF, b[off] & 0xFFFFFFFF
    ha, hb = a.get(off, 0) >> 32, b[off] >> 32
    if (la, lb) == (9, 7) or (ha, hb) == (9, 7):
        print("  +%s  A=%016X H=%016X" % (off, a.get(off, 0), b[off]))

print("\n=== Hunted-only f32 1.5 (difficulty) or 0.2 (map bonus) or 1.70 (mult) ===")
for off in sorted(b):
    fa, fb = f32(a.get(off, 0)), f32(b[off])
    for name, t in (("diff1.5", 1.5), ("map0.2", 0.2), ("mult1.7", 1.7)):
        if abs(fb - t) < 0.01 and abs(fa - t) >= 0.01:
            print("  +%s %s  A=%g H=%g  raw=%016X" % (off, name, fa, fb, b[off]))

print("\n=== Hunted-only integer 92 (damage) / 100 (completion) / 20 (no-ally) ===")
for off in sorted(b):
    la, lb = a.get(off, 0) & 0xFFFFFFFF, b[off] & 0xFFFFFFFF
    ha, hb = a.get(off, 0) >> 32, b[off] >> 32
    for name, t in (("damage92", 92), ("complete100", 100), ("noally20", 20)):
        if lb == t and la != t:
            print("  +%s %s lo  A=%d H=%d  %016X->%016X" % (off, name, la, lb, a.get(off, 0), b[off]))
        if hb == t and ha != t:
            print("  +%s %s hi  A=%d H=%d  %016X->%016X" % (off, name, ha, hb, a.get(off, 0), b[off]))

print("\n=== counts of f32 311 / 528 anywhere in Hunted dump (incl. every dword) ===")
for target in (311.0, 528.0, 1.7, 2.5, 0.2):
    hits = []
    for off, v in b.items():
        for word in (v & 0xFFFFFFFF, v >> 32):
            if abs(f32(word) - target) < 0.01:
                hits.append(off)
    print("  %g: %d hits %s" % (target, len(hits), hits[:12]))

print("\n=== key slot table across all snapshots ===")
names = ("abby_encounter_live", "abby_wave1_3kills", "abby_6kills_wave2",
         "abby_complete_paused", "abby_score_screen", "abby_hunted_live", "abby_hunted_score")
for off in ("0001C8", "0003698", "001E68", "001EA8", "0052A0", "0056E8", "006ED8", "007C68"):
    key = off.upper().lstrip("0") if False else "%06X" % int(off, 16)
    vals = []
    for n in names:
        v = load(n).get(key)
        vals.append("%s=%s" % (n.replace("abby_", ""), "%016X" % v if v is not None else "-"))
    print("  +%s  %s" % (key, " ".join(vals)))
