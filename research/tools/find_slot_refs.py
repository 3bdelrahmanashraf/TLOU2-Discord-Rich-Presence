import re
import struct

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()
TEXT_RAW, TEXT_VA = 0x600, 0x140001000

slots = {}
for line in open("thunk_map.txt", encoding="utf-8"):
    q = line.split()
    if len(q) >= 3:
        slots[int(q[2], 16)] = q[3] if len(q) > 3 else ""

# 1) absolute 64-bit pointers stored anywhere in the file
for target in (0x144166e80, 0x144167788, 0x144166d18):
    pat = struct.pack("<Q", target)
    hits = [m.start() for m in re.finditer(re.escape(pat), d)]
    print("abs ptr %#x -> file offsets %s" % (target, [hex(x) for x in hits[:10]]))

# 2) scan .text for lea reg,[rip+d] whose target falls in the slot band
lo, hi = 0x144166000, 0x144168000
text = d[TEXT_RAW:TEXT_RAW+0x2A84400]
found = {}
# lea r64,[rip+d] opcodes: 48/49 8D modrm(05,0d,15,1d,25,2d,35,3d)
for m in re.finditer(rb"[\x48\x49]\x8d[\x05\x0d\x15\x1d\x25\x2d\x35\x3d](....)", text):
    disp = struct.unpack("<i", m.group(1))[0]
    insn_va = TEXT_VA + m.start()
    target = insn_va + 7 + disp
    if lo <= target < hi:
        found.setdefault(target & ~7, []).append((insn_va, m.group(0)[:3].hex()))

exact = 0
for slot in sorted(slots):
    for bucket, refs in found.items():
        if bucket <= slot < bucket + 8:
            exact += 1
            print("slot %#x %-38s refs %s" % (slot, slots[slot], [hex(x[0]) for x in refs[:6]]))
            break
print("slots with refs:", exact, "of", len(slots))
