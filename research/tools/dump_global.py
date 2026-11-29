"""Fast targeted dump of the score-global region with FNV StringId labels.

Reads module_base + 0x415aa30 for 0x10000 bytes, finds all 8-byte values that
match our target hashes, and prints them with offsets. Much faster than a full
scan. Read-only, run elevated.

Usage: dump_global.py <label>
Output: global_<label>.txt
"""
import datetime
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memscan as m
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))
RVA = 0x415AA30
SIZE = 0x10000


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "scan"
    h, pid = m.open_game()
    base = nr_scan.module_base(h)
    if base is None:
        raise SystemExit("module base not found")
    va = base + RVA
    labels = nr_scan.build_targets()
    arr = np.array(sorted(labels), dtype="<u8")

    data = m.read(h, va, SIZE)
    if data is None:
        raise SystemExit("read failed at %#x" % va)
    qwords = np.frombuffer(data[:len(data)//8*8], dtype="<u8")
    lo = np.searchsorted(arr, qwords, side="left")
    hi = np.searchsorted(arr, qwords, side="right")
    idx = np.nonzero(lo < hi)[0]

    out = os.path.join(HERE, "global_%s.txt" % label)
    with open(out, "w", encoding="utf-8", errors="replace") as f:
        f.write("=== global dump %s %s ===\n" % (label, datetime.datetime.now()))
        f.write("base=%#x va=%#x size=%#x\n" % (base, va, SIZE))
        f.write("hits=%d\n\n" % len(idx))
        for i in idx:
            v = int(qwords[i])
            f.write("+0x%06X  %016X  %s\n" % (int(i)*8, v, labels.get(v, "?")))
        f.write("\n--- raw first 0x600 ---\n")
        for off in range(0, min(SIZE, 0x600), 16):
            b = data[off:off+16]
            f.write("%08X  %-47s  %s\n" % (off, " ".join("%02X" % x for x in b),
                    "".join(chr(x) if 32 <= x < 127 else "." for x in b)))
    m.k32.CloseHandle(h)
    print("done -> %s (%d hits)" % (out, len(idx)))


if __name__ == "__main__":
    main()
