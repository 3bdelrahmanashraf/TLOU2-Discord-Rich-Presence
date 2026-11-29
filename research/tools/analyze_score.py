"""Read-only: correlate score-screen dump with user-reported displayed values."""
import os
import struct
import sys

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


score = load("abby_score_screen")
paused = load("abby_complete_paused")
TARGETS = [7, 9, 426, 1065, 2.5]

print("=== matches by interpretation ===")
for off, v in sorted(score.items()):
    lo, hi = v & 0xFFFFFFFF, v >> 32
    d = struct.unpack("<d", struct.pack("<Q", v))[0]
    f = struct.unpack("<f", struct.pack("<I", lo))[0]
    tags = []
    if d == d and abs(d) < 1e12:
        for t in TARGETS:
            if abs(d - t) < 1e-6:
                tags.append("double=%g" % t)
    if f == f and abs(f) < 1e9:
        for t in TARGETS:
            if abs(f - t) < 1e-4:
                tags.append("float=%g" % t)
    for t in (7, 9, 426, 1065):
        if lo == t:
            tags.append("lo=%d" % t)
        if hi == t:
            tags.append("hi=%d" % t)
    if tags:
        print("  +%s  %016X  %s  paused=%016X" % (
            off, v, ",".join(tags), paused.get(off, 0)
        ))

print("\n=== changed paused -> score screen (first 60) ===")
changes = []
for off in sorted(set(score) | set(paused)):
    if score.get(off) != paused.get(off):
        changes.append((off, paused.get(off, 0), score.get(off, 0)))
print("count=%d" % len(changes))
for off, a, b in changes[:60]:
    d = struct.unpack("<d", struct.pack("<Q", b))[0]
    print("  +%s  %016X -> %016X  lo=%d hi=%d dbl=%g" % (
        off, a, b, b & 0xFFFFFFFF, b >> 32, d if d == d and abs(d) < 1e12 else 0
    ))

print("\n=== known score-ish slots across all snapshots ===")
for name in ("abby_encounter_live", "abby_wave1_3kills", "abby_6kills_wave2",
             "abby_complete_paused", "abby_score_screen"):
    s = load(name)
    vals = []
    for off in ("0004A8", "0004B0", "00F230", "00F238", "00F240"):
        v = s.get(off, 0)
        vals.append("%s=%g" % (off, struct.unpack("<d", struct.pack("<Q", v))[0])
                    if off in ("0004A8", "0004B0") else "%s=%#x" % (off, v))
    print("  %-22s %s" % (name, " ".join(vals)))
