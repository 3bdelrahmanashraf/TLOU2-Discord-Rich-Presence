"""Read-only: decode score slots 0x6ED8 and 0x6F18 across all snapshots."""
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


names = ("abby_encounter_live", "abby_wave1_3kills", "abby_6kills_wave2",
         "abby_complete_paused", "abby_score_screen", "abby_hunted_live", "abby_hunted_score")
for off in (0x6ED8, 0x6EE8, 0x6F08, 0x6F10, 0x6F18, 0x6F20, 0x6F28):
    key = "%06X" % off
    print("+%s" % key)
    for n in names:
        v = load(n).get(key)
        if v is None:
            print("  %-22s -" % n)
        else:
            print("  %-22s %016X  low=%g high=%g" % (n, v, f32(v), f32(v >> 32)))
