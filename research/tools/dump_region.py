"""Full raw dump of the No Return script/score region with runtime-aware labels.

Read-only. Run elevated. Usage: dump_region.py <label>
Output: region_<label>.txt
"""
import datetime
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memscan as m
import nr_scan

HERE = os.path.dirname(os.path.abspath(__file__))
REGION_RVA, REGION_SIZE = 0x415AA30, 0x10000


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "run"
    h, pid = m.open_game()
    base = nr_scan.module_base(h)
    if base is None:
        raise SystemExit("module base not found")
    labels = nr_scan.build_targets()
    data = m.read(h, base + REGION_RVA, REGION_SIZE)
    if data is None:
        raise SystemExit("read failed")
    qw = struct.unpack("<%dQ" % (len(data)//8), data[:len(data)//8*8])

    def rva(v):
        if base <= v < base + 0x15000000:
            return "rva=%#x" % (v - base)
        return ""

    out = os.path.join(HERE, "region_%s.txt" % label)
    with open(out, "w", encoding="utf-8") as f:
        f.write("=== region %s %s ===\n" % (label, datetime.datetime.now()))
        f.write("base=%#x region=%#x size=%#x\n\n" % (base, base+REGION_RVA, REGION_SIZE))

        f.write("=== every qword (offset, value, label, rva-if-pointer) ===\n")
        for i, v in enumerate(qw):
            name = labels.get(v, "")
            f.write("+%06X %016X %-45s %s\n" % (i*8, v, name, rva(v)))

        f.write("\n=== named hashes with +/-0x40 neighbours ===\n")
        for i, v in enumerate(qw):
            name = labels.get(v)
            if not name:
                continue
            f.write("\n[%s] +%06X\n" % (name, i*8))
            for j in range(max(0, i-8), min(len(qw), i+9)):
                f.write("  %+5d: %016X %-42s %s\n" % ((j-i)*8, qw[j], labels.get(qw[j], ""), rva(qw[j])))

    m.k32.CloseHandle(h)
    print("done -> region_%s.txt" % label)


if __name__ == "__main__":
    main()
