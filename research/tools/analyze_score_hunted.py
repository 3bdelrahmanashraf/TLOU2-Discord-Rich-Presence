"""Read-only: validate score slots against Hunted score screen (2nd sample)."""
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


a = load("abby_score_screen")       # Assault: 426 / 1065, melee 7
b = load("abby_hunted_score")       # Hunted:  311 / 528,  melee 2, kills 7

print("=== +0x6ED8 validation (high f32=total, low f32=encounter total) ===")
for name, s in (("assault", a), ("hunted", b)):
    v = s.get("006ED8", 0)
    print("  %-8s raw=%016X  high=%g  low=%g" % (name, v, f32(v >> 32), f32(v)))

print("\n=== +0x3698 validation (low dword = melee kills) ===")
for name, s in (("assault", a), ("hunted", b)):
    v = s.get("003698", 0)
    print("  %-8s raw=%016X  low=%d  high=%d" % (name, v, v & 0xFFFFFFFF, v >> 32))

print("\n=== all qwords on Hunted score matching ANY reported value ===")
targets = {
    7: "kills(7)", 70: "kill_score(70)", 92: "damage(92)", 54: "damage_score(54)",
    52.63: "accuracy(52.63)", 52: "accuracy_score(52)", 100: "completion(100)",
    20: "no_ally(20)", 2: "melee(2)", 10: "melee_score(10)",
    1: "headshot(1)", 5: "headshot_score(5)", 311: "total(311)",
    528: "enc_total(528)", 1.70: "multiplier(1.70)", 1.50: "difficulty(1.50)",
    0.20: "map_bonus(0.20)",
}
for off, v in sorted(b.items()):
    lo, hi = f32(v), f32(v >> 32)
    tags = []
    for t, label in targets.items():
        if isinstance(t, float):
            if abs(lo - t) < 0.01:
                tags.append("lof=%s" % label)
            if abs(hi - t) < 0.01:
                tags.append("hif=%s" % label)
        else:
            if (v & 0xFFFFFFFF) == t:
                tags.append("lo=%s" % label)
            if (v >> 32) == t:
                tags.append("hi=%s" % label)
    if tags:
        print("  +%s %016X  %s" % (off, v, ",".join(tags)))

print("\n=== slots where hunted low dword == 7 (total kills) and assault low == 9 ===")
# Assault reported 9 total kills; Hunted reports 7.
for off in sorted(b):
    lb = b[off] & 0xFFFFFFFF
    la = a.get(off, 0) & 0xFFFFFFFF
    if lb == 7 and la == 9:
        print("  +%s  assault=%016X hunted=%016X" % (off, a.get(off, 0), b[off]))

print("\n=== score-region neighbours (0x6EC0-0x6F00) both screens ===")
for off in range(0x6EC0, 0x6F00, 8):
    key = "%06X" % off
    av, bv = a.get(key, 0), b.get(key, 0)
    print("  +%s  assault=%016X(%g/%g)  hunted=%016X(%g/%g)" % (
        key, av, f32(av), f32(av >> 32), bv, f32(bv), f32(bv >> 32)
    ))
