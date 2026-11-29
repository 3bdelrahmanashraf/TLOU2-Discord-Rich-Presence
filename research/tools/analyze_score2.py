"""Read-only: decode packed floats around +0x6ED8 and hunt multiplier."""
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


NAMES = ("abby_encounter_live", "abby_wave1_3kills", "abby_6kills_wave2",
         "abby_complete_paused", "abby_score_screen")
print("=== qwords around 0x6ED8: low_float / high_float ===")
for off in range(0x6EC0, 0x6F00, 8):
    key = "%06X" % off
    vals = []
    for n in NAMES:
        v = load(n).get(key)
        vals.append("%s:%g/%g" % (n.split("_")[-1], f32(v), f32(v >> 32)) if v is not None else "-")
    print("  +%s  %s" % (key, "  ".join(vals)))

score = load("abby_score_screen")
print("\n=== all score-screen qwords whose low or high f32 is a target ===")
targets = {"2.5": 2.5, "7": 7.0, "9": 9.0, "426": 426.0, "1065": 1065.0}
for off, v in sorted(score.items()):
    lo, hi = f32(v), f32(v >> 32)
    tags = []
    for name, t in targets.items():
        if lo == lo and abs(lo - t) < 1e-4:
            tags.append("lo=%s" % name)
        if hi == hi and abs(hi - t) < 1e-4:
            tags.append("hi=%s" % name)
    if tags:
        print("  +%s  %016X  %s" % (off, v, ",".join(tags)))
