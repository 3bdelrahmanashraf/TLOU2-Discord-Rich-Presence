import capstone

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()
TEXT_RAW = 0x600
TEXT_VA = 0x140001000

def fo(va):
    return va - TEXT_VA + TEXT_RAW

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True

for va, label in [
    (0x144167788, "rogue-get-player-character"),
    (0x144167648, "rogue-get-player-character-look"),
    (0x144166d18, "rogue-get-overall-mode"),
    (0x144166c70, "rogue-get-run-active"),
    (0x144166e80, "rogue-get-all-score-data"),
    (0x1441670c8, "rogue-get-most-recent-character"),
    (0x144166d70, "rogue-get-run-structure"),
    (0x1441675f0, "rogue-player-in-encounter?"),
]:
    print("\n=== %s %#x ===" % (label, va))
    code = d[fo(va):fo(va)+0xa0]
    for ins in md.disasm(code, va):
        print("  %#010x  %-26s %s %s" % (ins.address, ins.bytes.hex(), ins.mnemonic, ins.op_str))
        if ins.mnemonic == "ret":
            break
