"""Scan game memory for FNV-1a 64-bit Naughty-Dog StringIds.

Derived from Akane 1.7: it resolves game symbols with FNV-1a (offset
0xCBF29CE484222325, prime 0x100000001B3). If the live current operator /
encounter is stored as a StringId, its hash will appear as an 8-byte value.
Read-only. Run elevated.
"""
import ctypes
import datetime
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memscan as m

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fnv_out.txt")
LOG = os.path.join(HERE, "fnv_progress.txt")

OFF = 0xCBF29CE484222325
PRIME = 0x100000001B3
MASK = (1 << 64) - 1


def fnv1a(s):
    h = OFF
    for b in s.encode("utf-8"):
        h = ((h ^ b) * PRIME) & MASK
    return h


OPERATORS = [
    "abby", "ellie", "joel", "dina", "tommy", "lev", "mel", "owen", "yara",
    "jesse", "manny", "maria", "marlene", "jerry", "isaac", "jordan", "leah",
    "nick", "seth", "gustavo", "ellie-14", "ellie-16", "abby-young",
]
OPERATOR_DISPLAY = [
    "Ellie", "Abby", "Joel", "Tommy", "Dina", "Lev", "Manny", "Mel", "Jesse",
    "Yara", "Marlene", "Bill",
]
LEVELS = [
    "t2r-rogue-encounters-const", "t2r-survival", "t2r-hub-character",
    "t2r-hub-proto", "t2r-theater-hub", "t2r-aquarium-hub", "t2r-bosses",
    "t2r-assault", "t2r-defense", "t2r-siege", "t2r-score-screen",
    "t2r-resort-survival", "t2r-tv-station-survival", "t2r-hardware-survival",
    "t2r-capitol-hill-survival", "t2r-supermarket-survival",
    "t2r-police-office-survival", "t2r-police-basement-survival",
    "t2r-brewery-survival", "t2r-motel-survival", "t2r-gondola-survival",
    "t2r-ski-restaurant-survival", "t2r-subway-survival",
    "t2r-joe-school-survival", "t2r-infected-corridor-survival",
    "t2r-resort-assault", "t2r-tv-station-assault", "t2r-hardware-assault",
    "t2r-forest-assault", "t2r-capitol-hill-assault", "t2r-brewery-assault",
    "t2r-street-patrol-assault", "t2r-med-rooftop-assault",
    "t2r-overpass-defense", "t2r-capitol-hill-defense",
    "t2r-train-station-defense", "t2r-hospital-defense",
    "t2r-street-patrol-defense", "t2r-resort-siege", "t2r-capitol-hill-siege",
    "t2r-tv-station-siege", "t2r-street-patrol-siege", "t2r-med-rooftop-siege",
    "SEC:No Return", "generic",
]
AREAS = [
    "Brewery", "Forest", "Gas Station", "Gondola Station", "Hardware Store",
    "Hospital", "Houses", "Jackson", "Logging Camp", "Motel Lobby", "Nest",
    "Office 1F", "Office 2F", "Overlook", "Overpass", "Resort", "Restaurant",
    "School", "Shipping Yard", "State Street", "Subway Station", "Supermarket",
    "Streets", "TV Station",
]

WRITABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}


def progress(s):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")


def main():
    open(LOG, "w").close()
    h, pid = m.open_game()
    progress("PID=%d attached" % pid)

    labels = {}
    for s in OPERATORS:
        labels[fnv1a(s)] = "OP:" + s
    for s in OPERATOR_DISPLAY:
        labels.setdefault(fnv1a(s), "OPDISP:" + s)
    for s in LEVELS:
        labels[fnv1a(s)] = "LVL:" + s
    for s in AREAS:
        labels[fnv1a(s)] = "AREA:" + s

    target_arr = np.array(sorted(labels), dtype="<u8")
    progress("targets: %d StringIds" % len(target_arr))

    regions = [(b, sz) for b, sz, prot in m.readable_regions(h)
               if prot in WRITABLE and sz <= 512 * 1024 * 1024]
    total = sum(sz for _, sz in regions)
    progress("scanning %d writable regions, %.1f MB" % (len(regions), total / 1048576))

    hits = {k: [] for k in labels.values()}
    done = 0
    for base, size in regions:
        pos = base
        while pos < base + size:
            chunk = min(8 * 1024 * 1024, base + size - pos)
            data = m.read(h, pos, chunk)
            if data:
                n = len(data)
                for align in range(8):
                    count = (n - align) // 8
                    if count <= 0:
                        continue
                    arr = np.frombuffer(data, dtype="<u8", count=count, offset=align)
                    idx = np.nonzero(np.isin(arr, target_arr))[0]
                    for i in idx:
                        v = int(arr[i])
                        label = labels.get(v, "?")
                        if len(hits[label]) < 100:
                            hits[label].append(pos + align + int(i) * 8)
            pos += chunk
        done += size
        if done % (256 * 1024 * 1024) < size:
            progress("  %.0f / %.0f MB" % (done / 1048576, total / 1048576))

    with open(OUT, "w", encoding="utf-8", errors="replace") as f:
        def w(s=""):
            f.write(str(s) + "\n")
        w("=== FNV StringId discovery %s ===" % datetime.datetime.now())
        w("PID=%d  regions=%d  %.1f MB" % (pid, len(regions), total / 1048576))
        w("\n--- HITS ---")
        any_hit = False
        for label in sorted(hits, key=lambda k: (k.split(":")[0], k)):
            addrs = hits[label]
            if addrs:
                any_hit = True
                w("  %-34s %s" % (label, " ".join("%016X" % a for a in addrs[:12])))
        if not any_hit:
            w("  (none)")
        w("\n--- CONTEXT (first 3 hits per OP/LVL label) ---")
        for label in sorted(hits):
            if not (label.startswith("OP:") or label.startswith("LVL:")):
                continue
            for a in hits[label][:3]:
                w("\n### %s @ %016X" % (label, a))
                lo = a - 48
                data = m.read(h, lo, 112)
                if data is None:
                    w("  read failed")
                    continue
                for off in range(0, len(data), 16):
                    b = data[off:off + 16]
                    hx = " ".join("%02X" % x for x in b)
                    asc = "".join(chr(x) if 32 <= x < 127 else "." for x in b)
                    mark = " <<<" if lo + off <= a < lo + off + 16 else ""
                    w("%016X  %-47s  %s%s" % (lo + off, hx, asc, mark))
        w("\n=== DONE ===")

    progress("DONE - wrote %s" % OUT)
    m.k32.CloseHandle(h)
    print("done")


if __name__ == "__main__":
    main()
