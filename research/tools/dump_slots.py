"""Resolve runtime script-native function pointers and dump the registry region.

Read-only. Run elevated. Usage: dump_slots.py <label>
Output: slots_<label>.txt
"""
import datetime
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memscan as m
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))

TEXT_VA, TEXT_END = 0x140001000, 0x142A852BC
DATA_VA, DATA_END = 0x143539000, 0x149650FC8
REGION_RVA, REGION_SIZE = 0x415AA30, 0x10000
COUNTER_VA = 0x141352126 + 0x6EED4E2
LIST_VA = 0x14135212D + 0x6EED4D3


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "run"
    h, pid = m.open_game()
    base = nr_scan.module_base(h)
    if base is None:
        raise SystemExit("module base not found")

    labels = nr_scan.build_targets()
    region = m.read(h, base + REGION_RVA, REGION_SIZE)
    if region is None:
        raise SystemExit("region read failed")

    qwords = struct.unpack("<%dQ" % (len(region)//8), region[:len(region)//8*8])

    with open(os.path.join(HERE, "slots_%s.txt" % label), "w", encoding="utf-8") as f:
        f.write("=== slots %s %s ===\n" % (label, datetime.datetime.now()))
        f.write("base=%#x region=%#x+%#x\n\n" % (base, base+REGION_RVA, REGION_SIZE))

        counter = m.read(h, base + (COUNTER_VA - 0x140000000), 4)
        listptr = m.read(h, base + (LIST_VA - 0x140000000), 8)
        f.write("registry counter=%s list=%#x\n\n" % (
            struct.unpack("<I", counter)[0] if counter else "?",
            struct.unpack("<Q", listptr)[0] if listptr else 0))

        f.write("=== named hashes with neighboring .text pointers ===\n")
        for i, v in enumerate(qwords):
            name = labels.get(v)
            if not name:
                continue
            off = i*8
            near = []
            for j in range(max(0, i-4), min(len(qwords), i+5)):
                p = qwords[j]
                if TEXT_VA <= p < TEXT_END:
                    near.append("%+d:%#x" % ((j-i)*8, p))
            f.write("+0x%06X %016X %-42s %s\n" % (off, v, name, " ".join(near)))

        f.write("\n=== all .text pointers in region ===\n")
        for i, p in enumerate(qwords):
            if TEXT_VA <= p < TEXT_END:
                f.write("+0x%06X -> %#010x rva=%#x\n" % (i*8, p, p-0x140000000))

        f.write("\n=== raw around +0x00..+0x100 and +0xC000 ===\n")
        for start in (0, 0xC000, 0xC180):
            f.write("-- +0x%X --\n" % start)
            for off in range(start, start+0x100, 8):
                f.write("+0x%06X %016X\n" % (off, qwords[off//8]))

        f.write("\n=== thunk slot resolutions ===\n")
        for line in open(os.path.join(HERE, "thunk_map.txt"), encoding="utf-8"):
            q = line.split()
            if len(q) < 3:
                continue
            slot_va = int(q[2], 16)
            name = q[3] if len(q) > 3 else ""
            raw = m.read(h, base + (slot_va - 0x140000000), 8)
            if raw is None:
                continue
            ptr = struct.unpack("<Q", raw)[0]
            if TEXT_VA <= ptr < TEXT_END:
                where = "TEXT rva=%#x" % (ptr - 0x140000000)
            elif DATA_VA <= ptr < DATA_END:
                where = "DATA rva=%#x" % (ptr - 0x140000000)
            elif ptr:
                where = "?"
            else:
                where = "null"
            f.write("slot=%#010x ptr=%016X %-22s %s\n" % (slot_va, ptr, where, name))

    m.k32.CloseHandle(h)
    print("done -> slots_%s.txt" % label)


if __name__ == "__main__":
    main()
