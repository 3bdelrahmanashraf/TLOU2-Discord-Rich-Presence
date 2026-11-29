import capstone

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()
TEXT_RAW, TEXT_VA = 0x600, 0x140001000
TARGET = 0x14415AA30

def fo(va):
    return va - TEXT_VA + TEXT_RAW

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True

# scan score emitter for lea rip whose target is the global
start, end = 0x14039f4bb, 0x14039f635
code = d[fo(start):fo(end)+0x20]
for ins in md.disasm(code, start):
    if ins.mnemonic.startswith("lea") and "rip" in ins.op_str:
        # compute target
        disp = int(ins.op_str.split("+")[1].rstrip("]"), 16)
        tgt = ins.address + ins.size + disp
        if tgt == TARGET or abs(tgt - TARGET) < 0x100:
            print("FOUND %#x: %s %s -> %#x" % (ins.address, ins.mnemonic, ins.op_str, tgt))

# print a window around each 0x415aa30 reference
import re
pat = b"\x48\x8d\x0d"  # lea rcx,[rip+d]
# find via capstone listing instead
lines = list(md.disasm(code, start))
for i, ins in enumerate(lines):
    if "rip" in ins.op_str:
        try:
            disp = int(ins.op_str.split("+")[1].rstrip("]"), 16)
        except (IndexError, ValueError):
            continue
        if ins.address + ins.size + disp == TARGET:
            print("\n=== window around %#x ===" % ins.address)
            for j in range(max(0, i-12), min(len(lines), i+16)):
                x = lines[j]
                print("  %#010x  %-26s %s %s%s" % (x.address, x.bytes.hex(), x.mnemonic, x.op_str, "  <<<" if x.address == ins.address else ""))
