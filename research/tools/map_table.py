import struct

p = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"
d = open(p, "rb").read()

# minimal PE section parse
pe_off = struct.unpack_from("<I", d, 0x3c)[0]
assert d[pe_off:pe_off+4] == b"PE\0\0"
coff = pe_off + 4
numsec = struct.unpack_from("<H", d, coff + 2)[0]
optsz = struct.unpack_from("<H", d, coff + 16)[0]
opt = coff + 20
imagebase = struct.unpack_from("<Q", d, opt + 24)[0]
sections = []
so = opt + optsz
for i in range(numsec):
    s = so + i*40
    name = d[s:s+8].rstrip(b"\0").decode("ascii", "replace")
    vsize, va, rawsize, rawptr = struct.unpack_from("<IIII", d, s+8)
    sections.append((name, va, vsize, rawptr, rawsize))
print("imagebase", hex(imagebase))
for s in sections:
    print("  %-10s VA %#010x raw %#010x size %#x" % (s[0], imagebase+s[1], s[3], s[4]))

def foff_to_va(off):
    for name, va, vsize, rawptr, rawsize in sections:
        if rawptr <= off < rawptr + rawsize:
            return imagebase + va + (off - rawptr)
    return None

start = 0x185f80
end = 0x186d20
print("\n=== qword table %#x-%#x ===" % (start, end))
for off in range(start, end, 8):
    v = struct.unpack_from("<Q", d, off)[0]
    va = foff_to_va(off)
    print("%#08x  VA %s  %016X" % (off, hex(va) if va else "-", v))
