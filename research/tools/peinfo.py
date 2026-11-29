import pefile
pe = pefile.PE(r"G:\The Last of Us - Part II Remastered\tlou-ii.exe")
print("imagebase", hex(pe.OPTIONAL_HEADER.ImageBase))
for s in pe.sections:
    print("%-12s VA %#012x  VSize %#010x  Raw %#010x  RSize %#010x  end %#012x" %
          (s.Name.decode().rstrip("\0"), pe.OPTIONAL_HEADER.ImageBase + s.VirtualAddress,
           s.Misc_VirtualSize, s.PointerToRawData, s.SizeOfRawData,
           pe.OPTIONAL_HEADER.ImageBase + s.VirtualAddress + s.Misc_VirtualSize))
for va in (0x144167788, 0x144166e80, 0x141352100):
    print(hex(va), "contains:", [s.Name.decode().rstrip("\0") for s in pe.sections
          if pe.OPTIONAL_HEADER.ImageBase + s.VirtualAddress <= va < pe.OPTIONAL_HEADER.ImageBase + s.VirtualAddress + s.Misc_VirtualSize])
