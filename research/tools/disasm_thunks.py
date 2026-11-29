import capstone
import struct

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()

IMAGEBASE = 0x140000000
TEXT_RAW = 0x600
TEXT_VA = 0x140001000

def va_to_foff(va):
    return va - TEXT_VA + TEXT_RAW

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True

# disassemble a few thunks around the rogue hash cluster
starts = [0x1401869f0, 0x140186a50, 0x140186aa0, 0x140186af0, 0x140186b40]
for st in starts:
    code = d[va_to_foff(st):va_to_foff(st)+0x60]
    print("\n=== thunk at %#x ===" % st)
    for ins in md.disasm(code, st):
        print("  %#010x  %-28s %s %s" % (ins.address, ins.bytes.hex(), ins.mnemonic, ins.op_str))
        if ins.mnemonic == "ret":
            break
