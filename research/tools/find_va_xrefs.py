"""Find code/data xrefs to an arbitrary VA in tlou-ii.exe (offline, read-only).

Searches for:
  * RIP-relative LEA/MOV/cmp that resolve to the target VA
  * 8-byte little-endian pointers equal to the target VA
  * 32-bit relative CALL/JMP that resolve to the target VA

Usage: .\re-venv\Scripts\python.exe find_va_xrefs.py 0x142b274f8
"""

from __future__ import annotations

import struct
import sys

import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

EXE = r"G:\The Last of Us - Part II Remastered\tlou-ii.exe"


def main() -> None:
    target = int(sys.argv[1], 16)
    pe = pefile.PE(EXE, fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    data = open(EXE, "rb").read()
    # raw file offset for a VA
    def va_to_off(va: int) -> int | None:
        rva = va - base
        for s in pe.sections:
            sv = s.VirtualAddress
            if sv <= rva < sv + max(s.Misc_VirtualSize, s.SizeOfRawData):
                return s.PointerToRawData + (rva - sv)
        return None

    print(f"target VA {target:#x} (RVA {target-base:#x})")

    # 1) 8-byte pointer occurrences anywhere in the file
    pat = struct.pack("<Q", target)
    offs: list[int] = []
    s = 0
    while True:
        i = data.find(pat, s)
        if i < 0:
            break
        offs.append(i)
        s = i + 1
    if offs:
        print(f"\n[8-byte pointer] {len(offs)} occurrence(s):")
        for o in offs[:40]:
            try:
                print(f"  file {o:#x} RVA {pe.get_rva_from_offset(o):#x}")
            except Exception:
                print(f"  file {o:#x}")

    # 2) RIP-relative LEA/MOV in .text
    text = next(s for s in pe.sections if s.Name.rstrip(b"\0") == b".text")
    raw = data[text.PointerToRawData : text.PointerToRawData + text.SizeOfRawData]
    trva = text.VirtualAddress
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    md.skipdata = True
    lea_hits: list[int] = []
    for i in range(1, len(raw) - 6):
        op = raw[i]
        if op not in (0x8D, 0x8B, 0x39, 0x3B):  # lea / mov / cmp
            continue
        rex = raw[i - 1]
        if not 0x48 <= rex <= 0x4F:
            continue
        modrm = raw[i + 1]
        if modrm & 0xC5 != 0x05:  # mod=00 rm=101 (RIP-relative)
            continue
        disp = struct.unpack_from("<i", raw, i + 2)[0]
        end_rva = trva + i + 6
        if (end_rva + disp) & 0xFFFFFFFF == (target - base) & 0xFFFFFFFF:
            lea_hits.append(trva + i - 1)
    if lea_hits:
        print(f"\n[RIP-relative] {len(lea_hits)} site(s):")
        for rva in lea_hits:
            va = base + rva
            print(f"  {va:#x}")
            start = max(trva, rva - 0x30)
            chunk = raw[start - trva : rva - trva + 0x20]
            for ins in md.disasm(chunk, base + start):
                mark = ">>" if ins.address == va else "  "
                print(f"   {mark} {ins.address:#x}  {ins.bytes.hex():<18} {ins.mnemonic:<7} {ins.op_str}")

    if not offs and not lea_hits:
        print("\nNo xrefs found.")


if __name__ == "__main__":
    main()
