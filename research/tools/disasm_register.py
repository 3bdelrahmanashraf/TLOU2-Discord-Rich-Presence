import capstone

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()
TEXT_RAW = 0x600
TEXT_VA = 0x140001000

def fo(va):
    return va - TEXT_VA + TEXT_RAW

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True

va = 0x141352100
print("=== register fn %#x ===" % va)
for ins in md.disasm(d[fo(va):fo(va)+0x300], va):
    print("  %#010x  %-30s %s %s" % (ins.address, ins.bytes.hex(), ins.mnemonic, ins.op_str))
    if ins.mnemonic == "ret":
        break
