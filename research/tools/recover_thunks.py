import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nr_scan

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()
TEXT_RAW = 0x600
TEXT_VA = 0x140001000

labels = nr_scan.build_targets()  # hash -> name

# Pattern: sub rsp,28; lea rax,[rip+X]; movabs r8,H; lea rdx,[rsp+30];
#         mov [rsp+30],rax; lea rcx,[rip+Y]; call rel32; add rsp,28; ret
pat = re.compile(
    rb"\x48\x83\xec\x28"
    rb"\x48\x8d\x05(?P<ptr>....)"      # lea rax,[rip+d]
    rb"\x49\xb8(?P<hash>........)"     # movabs r8, imm64
    rb"\x48\x8d\x54\x24\x30"
    rb"\x48\x89\x44\x24\x30"
    rb"\x48\x8d\x0d(....)"             # lea rcx,[rip+d]
    rb"\xe8(....)"                     # call rel32
    rb"\x48\x83\xc4\x28\xc3"
)

region = d[0x180000:0x190000]
rows = []
for m in pat.finditer(region):
    foff = 0x180000 + m.start()
    va = TEXT_VA + foff - TEXT_RAW
    ptr_disp = struct.unpack("<i", m.group("ptr"))[0]
    insn_end_va = va + 4 + 7  # after sub(4) + lea(7)
    impl = insn_end_va + ptr_disp
    h = struct.unpack("<Q", m.group("hash"))[0]
    rows.append((va, h, impl))

print("thunks found:", len(rows))
interesting = ("rogue", "track-rogue", "character", "skin", "score", "mode", "encounter", "location", "kills")
for va, h, impl in rows:
    name = labels.get(h, "")
    if not name and h in (0x550CDEBFE56C8265,):
        name = "abby-holster?"
    if name and any(k in name.lower() for k in interesting):
        print("%#010x  hash=%016X  impl=%#010x  %s" % (va, h, impl, name))

with open("thunk_map.txt", "w", encoding="utf-8") as f:
    for va, h, impl in sorted(rows):
        f.write("%#010x %016X %#010x %s\n" % (va, h, impl, labels.get(h, "")))
print("-> thunk_map.txt")
